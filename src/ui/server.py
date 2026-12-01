"""Local review UI for the pipeline: standard library only, bound to 127.0.0.1.

The server never serves arbitrary files. Every file parameter is a bare name
resolved inside one fixed folder with a fixed pattern, and names of removed
evidence (*.removed.*) are refused everywhere. Pipeline steps run as
subprocesses of the existing modules, so their own safety rules (no
overwrites, no removed evidence, registry/snapshot provenance) still apply.
"""

import csv
from datetime import datetime, timezone
from fnmatch import fnmatch
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from src.benchmark import ablation_name
from src.evaluate import JUDGMENTS, answer_key, evaluate_run, judgments_path, output_files, read_judgments
from src.questions import OLLAMA_URL, guessable_from_name, http_json


HOST = "127.0.0.1"
PORT = 8765
CODE_ROOT = Path(__file__).resolve().parents[2]
INDEX = Path(__file__).with_name("index.html")
ONTOLOGIES = ("SAREF", "FIBO", "IOF")
MODELS = ("llama3.1:8b", "qwen2.5:7b-instruct")
ASK_SEED = 0
ASK_OPTIONS = {"temperature": 0, "seed": ASK_SEED}
ASK_SYSTEM = ("Answer the question concisely in one or two sentences. "
              "If you do not know the answer, say \"I don't know\".")
MAX_JOB_LINES = 5000

# Fixed (folder, patterns) for every kind of file the UI may read.
FILES = {
    "candidates": ("results", ("candidates-*.csv",)),
    "manifest": ("data/ablated", ("*.manifest.json",)),
    "questions": ("results", ("questions-*.jsonl", "benchmark-*.jsonl")),
}


class UserError(ValueError):
    """An error whose exact message is shown in the UI."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def local_name(iri):
    return re.split(r"[/#]", iri.rstrip("/#"))[-1]


def guessable(row):
    """guessable_from_name as written by src.questions; computed the same way for
    files from before that field existed."""
    if "guessable_from_name" in row:
        return row["guessable_from_name"]
    return guessable_from_name({"template": row["template"], "label": row["entity_label"],
                                "acceptable_answers": row["acceptable_answers"]})


def convert(value):
    if value in ("True", "False"):
        return value == "True"
    for kind in (int, float):
        try:
            return kind(value)
        except ValueError:
            pass
    return value


class App:
    def __init__(self, root=CODE_ROOT, ollama_url=OLLAMA_URL, python=sys.executable):
        self.root = Path(root).resolve()
        self.ollama_url = ollama_url.rstrip("/")
        self.python = python
        self.jobs = {}
        self.reserved = set()
        self.lock = threading.Lock()

    # ------------------------------------------------------------ paths
    def pick(self, kind, name):
        """Resolve a bare file name of one kind; refuse anything else."""
        folder, patterns = FILES[kind]
        if not isinstance(name, str) or not name:
            raise UserError(f"No {kind} file given")
        if ".removed." in name:
            raise UserError("Removed-evidence files are never served")
        if "/" in name or "\\" in name or name.startswith(".") \
                or not any(fnmatch(name, pattern) for pattern in patterns):
            raise UserError(f"Not a {kind} file name: {name}")
        path = self.root / folder / name
        if not path.is_file():
            raise UserError(f"File not found: {folder}/{name}")
        return path

    def data_dir(self, name):
        if not isinstance(name, str) or not re.fullmatch(r"[\w.-]+", name) or name in ("ablated", ".", ".."):
            raise UserError(f"Not an input folder under data/: {name}")
        path = self.root / "data" / name
        if not path.is_dir():
            raise UserError(f"Folder not found: data/{name}")
        return path

    def listing(self, kind):
        folder, patterns = FILES[kind]
        directory = self.root / folder
        if not directory.is_dir():
            return []
        return sorted(path.name for path in directory.iterdir()
                      if path.is_file() and any(fnmatch(path.name, pattern) for pattern in patterns)
                      and ".removed." not in path.name)

    def files(self):
        questions = []
        for name in self.listing("questions"):
            meta_path = self.root / "results" / (name[:-len(".jsonl")] + ".meta.json")
            meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
            paraphraser = meta.get("paraphraser")
            questions.append({
                "name": name,
                "manifest": Path(meta["manifest"]).name if meta.get("manifest") else None,
                "mode": paraphraser["model"] if paraphraser else ("template-only" if meta else None),
                "counts": meta.get("counts"),
            })
        data = self.root / "data"
        return {
            "data_dirs": sorted(path.name for path in data.iterdir()
                                if path.is_dir() and path.name != "ablated") if data.is_dir() else [],
            "candidates": self.listing("candidates"),
            "manifests": self.listing("manifest"),
            "questions": questions,
            "models": list(MODELS),
            "ontologies": list(ONTOLOGIES),
        }

    def reserve(self, make):
        """First free name from make(suffix); all of its companion files must be free."""
        with self.lock:
            for number in range(1, 1000):
                paths = make("" if number == 1 else f"-{number}")
                if not any(path.exists() or path in self.reserved for path in paths):
                    self.reserved.update(paths)
                    return paths[0]
        raise UserError("No free output name")

    # ------------------------------------------------------------ readers
    def candidates(self, name):
        with self.pick("candidates", name).open(newline="", encoding="utf-8") as handle:
            return {"name": name, "rows": [{key: convert(value) for key, value in row.items()}
                                           for row in csv.DictReader(handle)]}

    def manifest(self, name):
        path = self.pick("manifest", name)
        data = json.loads(path.read_text(encoding="utf-8"))
        residual = {"identifier": [], "phrase": [], "word": []}
        for deleted, records in data.get("residual_textual_mentions", {}).items():
            for record in records:
                residual.setdefault(record["strength"], []).append({"deleted_class": deleted, **record})
        return {
            "name": name,
            "root": data["root"],
            "ontology": data.get("ontology"),
            "fast_mode": data.get("fast_mode"),
            "removed_class_iris": data["removed_class_iris"],
            "removed_class_lobes": data["removed_class_lobes"],
            "triples_before": data.get("triples_before"),
            "triples_after": data.get("triples_after"),
            "removed_triple_count": data.get("removed_triple_count"),
            "collateral": data["collateral"]["lost_predicates"],
            "residual": residual,
            "residual_summary": data.get("residual_summary", {}),
            "unresolved_imports": data.get("source", {}).get("unresolved_imports", []),
            "reduced_file": Path(data["reduced_path"]).name,
        }

    def reviews_path(self, questions_path):
        return self.root / "results" / "reviews" / (questions_path.name[:-len(".jsonl")] + ".reviews.jsonl")

    def reviews(self, questions_path):
        """Latest review per question id; the file is append-only."""
        path = self.reviews_path(questions_path)
        latest = {}
        if path.is_file():
            for record in read_jsonl(path):
                latest[record["id"]] = record
        return latest

    def questions(self, name):
        path = self.pick("questions", name)
        rows = read_jsonl(path)
        for row in rows:
            row["guessable_from_name"] = guessable(row)
        meta_path = path.with_name(name[:-len(".jsonl")] + ".meta.json")
        return {
            "name": name,
            "rows": rows,
            "meta": json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else None,
            "reviews": self.reviews(path),
            "reviews_file": str(self.reviews_path(path).relative_to(self.root)),
        }

    # ------------------------------------------------------------ reviews
    def add_review(self, body):
        path = self.pick("questions", body.get("file"))
        decision, reason = body.get("decision"), (body.get("reason") or "").strip()
        if decision not in ("accepted", "rejected"):
            raise UserError("Decision must be 'accepted' or 'rejected'")
        if decision == "rejected" and not reason:
            raise UserError("A rejection needs a short reason")
        row = next((row for row in read_jsonl(path) if row["id"] == body.get("id")), None)
        if not row:
            raise UserError(f"Question {body.get('id')!r} is not in {path.name}")
        record = {
            "id": row["id"],
            "decision": decision,
            "reason": reason or None,
            "question": row["question"],
            "questions_file": path.name,
            "reviewed_at": now(),
        }
        reviews = self.reviews_path(path)
        reviews.parent.mkdir(parents=True, exist_ok=True)
        with self.lock, reviews.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def export(self, body):
        path = self.pick("questions", body.get("file"))
        reviews = self.reviews(path)
        stem = path.name[:-len(".jsonl")]
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output = self.reserve(lambda suffix: [self.root / "results" / "reviews" / f"{stem}.reviewed-{stamp}{suffix}.jsonl"])
        rows = read_jsonl(path)
        for row in rows:
            review = reviews.get(row["id"])
            if review:
                row["review_status"] = review["decision"]
                row["review_rationale"] = review["reason"]
                row["reviewed_at"] = review["reviewed_at"]
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        counts = {status: sum(row["review_status"] == status for row in rows)
                  for status in ("accepted", "rejected", "unreviewed")}
        return {"output": str(output.relative_to(self.root)), "counts": counts}

    # ------------------------------------------------------------ jobs
    def module(self, name, *arguments):
        return [self.python, "-m", f"src.{name}", *map(str, arguments)]

    def start_job(self, body):
        kind = body.get("kind")
        if kind == "candidates":
            label, commands = self.plan_candidates(body)
        elif kind == "ablate":
            label, commands = self.plan_ablate(body)
        elif kind == "questions":
            label, commands = self.plan_questions(body)
        else:
            raise UserError(f"Unknown job kind: {kind!r}")
        job = {
            "id": uuid.uuid4().hex[:8], "kind": kind, "label": label, "status": "running",
            "commands": [" ".join(command) for command in commands], "output": [],
            "error": None, "returncode": None, "started_at": now(), "finished_at": None,
        }
        with self.lock:
            self.jobs[job["id"]] = job
        threading.Thread(target=self.run_job, args=(job, commands), daemon=True).start()
        return job

    def run_job(self, job, commands):
        def emit(line):
            with self.lock:
                job["output"].append(line)
                del job["output"][:-MAX_JOB_LINES]

        environment = dict(os.environ, PYTHONUNBUFFERED="1")
        for command in commands:
            emit("$ " + " ".join(command))
            try:
                with subprocess.Popen(command, cwd=CODE_ROOT, env=environment, text=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as process:
                    for line in process.stdout:
                        emit(line.rstrip("\n"))
                returncode = process.returncode
            except OSError as error:
                emit(str(error))
                returncode = -1
            if returncode:
                lines = [line for line in job["output"] if line.strip()]
                errors = [line for line in lines if line.startswith("Error:")]
                with self.lock:
                    job.update(status="failed", returncode=returncode, finished_at=now(),
                               error=(errors or lines or ["failed"])[-1])
                return
        with self.lock:
            job.update(status="succeeded", returncode=0, finished_at=now())

    def job_list(self):
        with self.lock:
            return [dict(job, output=list(job["output"])) for job in
                    sorted(self.jobs.values(), key=lambda job: job["started_at"], reverse=True)]

    def ontology_flags(self, body):
        ontology = body.get("ontology") or "SAREF"
        if ontology not in ONTOLOGIES:
            raise UserError(f"Unknown ontology {ontology!r}")
        return ["--ontology", ontology] + (["--recursive"] if body.get("recursive") else [])

    def plan_candidates(self, body):
        source = self.data_dir(body.get("input"))
        flags = self.ontology_flags(body)
        output = self.reserve(lambda suffix: [self.root / "results" / f"candidates-{slug(source.name)}{suffix}.csv"])
        return (f"Rank candidates in data/{source.name} -> {output.name}",
                [self.module("candidates", "--input", source, "--output", output, *flags)])

    def plan_ablate(self, body):
        source = self.data_dir(body.get("input"))
        root = body.get("root") or ""
        if not re.fullmatch(r"https?://\S+", root):
            raise UserError(f"Root must be a full IRI: {root!r}")
        flags = self.ontology_flags(body)
        name = ablation_name(root)
        ablated = self.root / "data" / "ablated"
        output = self.reserve(lambda suffix: [ablated / f"{name}{suffix}.ttl",
                                              ablated / f"{name}{suffix}.manifest.json",
                                              ablated / f"{name}{suffix}.removed.ttl"])
        return (f"Ablate {local_name(root)} -> {output.name}",
                [self.module("ablate", "--input", source, "--root", root, "--output", output, "--fast", *flags)])

    def find_registry(self, hashes):
        """An existing registry whose manifest lists exactly these source hashes."""
        for manifest in sorted((self.root / "results").glob("registry-*/manifest.json")):
            try:
                sources = json.loads(manifest.read_text(encoding="utf-8")).get("sources", [])
            except ValueError:
                continue
            if sorted(source["sha256"] for source in sources) == hashes:
                return manifest.parent
        return None

    def plan_questions(self, body):
        manifest_path = self.pick("manifest", body.get("manifest"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        mode = body.get("mode") or "template-only"
        if mode != "template-only" and mode not in MODELS:
            raise UserError(f"Unknown mode {mode!r}")
        controls = body.get("controls")
        if controls is not None and (not isinstance(controls, int) or not 0 <= controls <= 100):
            raise UserError("Controls must be empty (automatic) or a whole number from 0 to 100")
        ontology = ["--ontology", manifest["ontology"]]
        commands = []

        # Original registry: built from exactly the files the ablation read.
        sources = manifest["source"]["sources"]
        for source in sources:
            path = Path(source["path"])
            if not path.is_file() or sha256_file(path) != source["sha256"]:
                raise UserError(f"Source file changed or missing since the ablation: {path}")
        original = self.find_registry(sorted(source["sha256"] for source in sources))
        if not original:
            base = slug(f"{manifest['ontology']}-original")
            original = self.reserve(lambda suffix: [self.root / "results" / f"registry-{base}{suffix}"])
            commands.append(self.module("registry", "--input", *[source["path"] for source in sources],
                                        "--output", original, "--fast", *ontology))

        # Reduced registry: built from the reduced snapshot only.
        reduced_file = Path(manifest["reduced_path"])
        if not reduced_file.is_file():
            raise UserError(f"Reduced snapshot not found: {reduced_file}")
        stem = manifest_path.name[:-len(".manifest.json")]
        reduced = self.find_registry([sha256_file(reduced_file)])
        if not reduced:
            reduced = self.reserve(lambda suffix: [self.root / "results" / f"registry-{stem}{suffix}"])
            commands.append(self.module("registry", "--input", reduced_file, "--output", reduced, "--fast", *ontology))

        wording = ["--template-only"] if mode == "template-only" else ["--model", mode]
        mode_slug = "template" if mode == "template-only" else slug(mode)
        output = self.reserve(lambda suffix: [self.root / "results" / f"questions-{stem}.{mode_slug}{suffix}.jsonl",
                                              self.root / "results" / f"questions-{stem}.{mode_slug}{suffix}.meta.json"])
        commands.append(self.module("questions", "--original-registry", original, "--reduced-registry", reduced,
                                    "--manifest", manifest_path, "--output", output,
                                    *([] if controls is None else ["--controls", controls]), *wording))
        return f"Questions ({mode}) for {stem} -> {output.name}", commands

    # ------------------------------------------------------------ results
    def run_folder(self, name):
        if not isinstance(name, str) or not re.fullmatch(r"[\w.-]+", name) or name.startswith(".") \
                or ".removed." in name:
            raise UserError(f"Not a run folder name: {name}")
        folder = self.root / "results" / "runs" / name
        if not (folder / "config.json").is_file():
            raise UserError(f"Run not found: results/runs/{name}")
        return folder

    def runs(self):
        runs_dir = self.root / "results" / "runs"
        listing = []
        for folder in sorted(runs_dir.iterdir(), reverse=True) if runs_dir.is_dir() else []:
            if not (folder / "config.json").is_file():
                continue
            config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
            listing.append({
                "name": folder.name, "created_at": config.get("created_at"),
                "reviewed_only": config.get("reviewed_only"), "questions": config.get("questions"),
                "models": list(config.get("models", {})), "systems": list(config.get("systems", {})),
                "evaluated": (folder / "metrics.json").is_file(),
            })
        return listing

    def run(self, name):
        """Metrics plus every answer joined with its question, gold answer and score."""
        folder = self.run_folder(name)
        config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        questions = {row["id"]: row for row in read_jsonl(folder / "questions.jsonl")}
        outputs = [output for path in output_files(folder) if path.is_file() for output in read_jsonl(path)]
        scores = {}
        if (folder / "scores.jsonl").is_file():
            for item in read_jsonl(folder / "scores.jsonl"):
                scores[(item["system"], item["model"], item["question_id"])] = item["score"]
        metrics = json.loads((folder / "metrics.json").read_text(encoding="utf-8")) \
            if (folder / "metrics.json").is_file() else {"rows": []}
        judgments = read_judgments(folder)
        answers = []
        for number, output in enumerate(outputs):
            question = questions[output["question_id"]]
            answers.append({
                "n": number, **output,
                "score": scores.get((output["system"], output["model"], output["question_id"])),
                "judgment": judgments.get(answer_key(output)),
                "question": {key: question[key] for key in (
                    "id", "question", "role", "template", "lobe", "entity_iris", "entity_label", "gold_answer",
                    "gold_answer_by_snapshot", "acceptable_answers", "split_group", "guessable_from_name")},
            })
        return {"name": name, "config": {key: config.get(key) for key in (
                    "created_at", "benchmark", "reviewed_only", "questions", "seed", "top_k", "note")},
                "models": {model: info.get("digest") for model, info in config.get("models", {}).items()},
                "metrics": metrics, "answers": answers, "judgment_options": list(JUDGMENTS),
                "judgments_file": str(judgments_path(folder).relative_to(self.root)),
                "judged": len(judgments)}

    def add_judgment(self, body):
        """Append one manual judgment next to the run; the latest per answer wins."""
        folder = self.run_folder(body.get("run"))
        judgment, note = body.get("judgment"), (body.get("note") or "").strip()
        if judgment not in JUDGMENTS:
            raise UserError(f"Judgment must be one of {', '.join(JUDGMENTS)}")
        key = (body.get("question_id"), body.get("system"), body.get("model"))
        output = next((output for path in output_files(folder) if path.is_file()
                       for output in read_jsonl(path) if answer_key(output) == key), None)
        if not output:
            raise UserError(f"No answer for question {key[0]!r}, system {key[1]!r}, model {key[2]!r} in this run")
        record = {
            "question_id": key[0], "system": key[1], "model": key[2], "judgment": judgment,
            "note": note or None, "answer": output["answer"], "judged_at": now(),
        }
        path = judgments_path(folder)
        with self.lock, path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def evaluate(self, body):
        """Re-score a run (rewrites only its derived score and metric files)."""
        folder = self.run_folder(body.get("run"))
        evaluate_run(folder)
        return {"run": folder.name}

    # ------------------------------------------------------------ ask
    def ask(self, body):
        """Send one benchmark question to a local model with no ontology context.

        Reads only the chosen questions file (for the question text and, for
        display, its gold answer) and appends to results/ask-log.jsonl.
        """
        model = body.get("model")
        if model not in MODELS:
            raise UserError(f"Model must be one of {', '.join(MODELS)}")
        path = self.pick("questions", body.get("file"))
        row = next((row for row in read_jsonl(path) if row["id"] == body.get("id")), None)
        if not row:
            raise UserError(f"Question {body.get('id')!r} is not in {path.name}")
        messages = [{"role": "system", "content": ASK_SYSTEM}, {"role": "user", "content": row["question"]}]
        payload = {"model": model, "messages": messages, "options": ASK_OPTIONS, "stream": False}
        try:
            tags = http_json(f"{self.ollama_url}/api/tags", timeout=10)["models"]
            installed = next((item for item in tags if item["name"] == model), None)
            if not installed:
                raise UserError(f"Ollama model {model} is not installed (run: ollama pull {model})")
            started, clock = now(), time.monotonic()
            response = http_json(f"{self.ollama_url}/api/chat", payload)
        except (URLError, OSError) as error:
            raise UserError(f"Cannot reach Ollama at {self.ollama_url}: {error}") from error
        entry = {
            "requested_at": started,
            "latency_s": round(time.monotonic() - clock, 3),
            "provider": "ollama",
            "model": model,
            "digest": installed["digest"],
            "options": ASK_OPTIONS,
            "context": "none",
            "questions_file": path.name,
            "question_id": row["id"],
            "messages": messages,
            "raw_response": response,
            "answer": response.get("message", {}).get("content", ""),
        }
        log = self.root / "results" / "ask-log.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with self.lock, log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return {**entry, "question": row["question"], "role": row["role"], "template": row["template"],
                "gold_answer": row["gold_answer"], "acceptable_answers": row["acceptable_answers"],
                "support": {name: value["supported"] for name, value in row["support"].items()}}


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    app = None
    server_version = "OntogroundingUI"

    def log_message(self, *arguments):
        pass

    def allowed_host(self):
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def send(self, status, body, content_type="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def handle_safely(self, action):
        if not self.allowed_host():
            return self.send(403, {"error": "Host not allowed"})
        try:
            result = action()
        except UserError as error:
            return self.send(400, {"error": str(error)})
        except Exception as error:  # show the exact message instead of a blank failure
            return self.send(500, {"error": f"{type(error).__name__}: {error}"})
        if isinstance(result, tuple):
            return self.send(*result)
        return self.send(200, result)

    def do_GET(self):
        url = urlparse(self.path)
        query = {key: values[0] for key, values in parse_qs(url.query).items()}
        app = self.app

        def route():
            if url.path == "/":
                return 200, INDEX.read_bytes(), "text/html; charset=utf-8"
            if url.path == "/api/files":
                return app.files()
            if url.path == "/api/candidates":
                return app.candidates(query.get("file"))
            if url.path == "/api/manifest":
                return app.manifest(query.get("file"))
            if url.path == "/api/questions":
                return app.questions(query.get("file"))
            if url.path == "/api/jobs":
                return app.job_list()
            if url.path == "/api/runs":
                return app.runs()
            if url.path == "/api/run":
                return app.run(query.get("name"))
            return 404, {"error": f"Not found: {url.path}"}

        self.handle_safely(route)

    def do_POST(self):
        url = urlparse(self.path)
        app = self.app

        def route():
            # A JSON content type cannot be sent cross-site without a CORS preflight,
            # which this server never answers.
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                raise UserError("POST requests must be application/json")
            length = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except ValueError as error:
                raise UserError(f"Invalid JSON: {error}") from error
            if not isinstance(body, dict):
                raise UserError("Request body must be a JSON object")
            routes = {"/api/jobs": app.start_job, "/api/reviews": app.add_review,
                      "/api/export": app.export, "/api/ask": app.ask,
                      "/api/judgments": app.add_judgment, "/api/evaluate": app.evaluate}
            if url.path not in routes:
                return 404, {"error": f"Not found: {url.path}"}
            return routes[url.path](body)

        self.handle_safely(route)


def make_server(app, port=PORT):
    handler = type("BoundHandler", (Handler,), {"app": app})
    return ThreadingHTTPServer((HOST, port), handler)
