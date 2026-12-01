import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest import mock
from urllib.error import HTTPError
import urllib.request

from src.ui.server import App, make_server


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ;
        rdfs:comment "A sensor that measures the rain fall."@en ;
        rdfs:subClassOf saref:Sensor .
    s4agri:Soil a owl:Class ; rdfs:label "Soil"@en ;
        rdfs:comment "Upper layer of the earth in which plants grow."@en .
    s4agri:WeightSensor a owl:Class ; rdfs:label "Weight sensor"@en ;
        rdfs:subClassOf saref:Sensor .
'''
PLUVIOMETER = "https://saref.etsi.org/saref4agri/Pluviometer"


class FakeOllama(BaseHTTPRequestHandler):
    requests = []

    def log_message(self, *arguments):
        pass

    def reply(self, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply({"models": [{"name": "qwen2.5:7b-instruct", "digest": "d" * 64}]})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakeOllama.requests.append(payload)
        self.reply({"message": {"role": "assistant", "content": "I don't know."}, "eval_count": 4})


def serve(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}"


class UITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        cls.root = Path(cls.directory.name)
        (cls.root / "data" / "mini").mkdir(parents=True)
        (cls.root / "data" / "mini" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        cls.ollama = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        cls.app = App(cls.root, ollama_url=serve(cls.ollama))
        cls.server = make_server(cls.app, port=0)
        cls.base = serve(cls.server)
        # The real pipeline, run through the UI's job endpoint.
        cls.wait(cls.call("/api/jobs", {"kind": "ablate", "input": "mini", "root": PLUVIOMETER})[1])
        cls.manifest = "agri-without-pluviometer.manifest.json"
        cls.wait(cls.call("/api/jobs", {"kind": "questions", "manifest": cls.manifest,
                                        "mode": "template-only", "controls": 5})[1])
        cls.questions_file = "questions-agri-without-pluviometer.template.jsonl"

    @classmethod
    def tearDownClass(cls):
        for server in (cls.server, cls.ollama):
            server.shutdown()
            server.server_close()
        cls.directory.cleanup()

    @classmethod
    def call(cls, path, body=None, headers=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(cls.base + path, data=data,
                                         headers={"Content-Type": "application/json", **(headers or {})})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.status, json.loads(response.read())
        except HTTPError as error:
            with error:
                return error.code, json.loads(error.read())

    @classmethod
    def wait(cls, job):
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            current = next(item for item in cls.call("/api/jobs")[1] if item["id"] == job["id"])
            if current["status"] != "running":
                return current
            time.sleep(0.1)
        raise AssertionError("job did not finish")

    def questions(self):
        status, data = self.call("/api/questions?file=" + self.questions_file)
        self.assertEqual(status, 200, data)
        return data

    # ------------------------------------------------------------ pipeline
    def test_pipeline_jobs_produce_questions(self):
        data = self.questions()
        targets = [row for row in data["rows"] if row["role"] == "unsupported_target"]
        self.assertEqual({row["entity_iris"][0] for row in targets}, {PLUVIOMETER})
        self.assertTrue(all(row["support"]["original"]["supported"] and not row["support"]["reduced"]["supported"]
                            for row in targets))
        weight = next(row for row in data["rows"]
                      if row["entity_label"] == "Weight sensor" and row["template"] == "direct_superclass")
        self.assertTrue(weight["guessable_from_name"])
        files = self.call("/api/files")[1]
        self.assertEqual(files["manifests"], [self.manifest])
        self.assertEqual(files["questions"][0]["manifest"], self.manifest)

    def test_job_error_shows_exact_message_and_names_never_overwrite(self):
        job = self.wait(self.call("/api/jobs", {"kind": "ablate", "input": "mini",
                                                "root": "https://saref.etsi.org/saref4agri/Missing"})[1])
        self.assertEqual(job["status"], "failed")
        self.assertEqual(job["error"], "Error: Root must be an explicitly declared named class: "
                                       "https://saref.etsi.org/saref4agri/Missing")
        _, commands = self.app.plan_ablate({"input": "mini", "root": PLUVIOMETER})
        self.assertIn("agri-without-pluviometer-2.ttl", commands[0][commands[0].index("--output") + 1])

    def test_snapshot_endpoint(self):
        status, data = self.call("/api/manifest?file=" + self.manifest)
        self.assertEqual(status, 200)
        self.assertEqual(data["removed_class_iris"], [PLUVIOMETER])
        self.assertEqual(set(data["residual"]), {"identifier", "phrase", "word"})

    # ------------------------------------------------------------ reviews
    def test_reviews_persist_append_only_and_survive_regeneration(self):
        question = self.questions()["rows"][0]["id"]
        self.assertEqual(self.call("/api/reviews", {"file": self.questions_file, "id": question, "decision": "accepted"})[0], 200)
        status, record = self.call("/api/reviews", {"file": self.questions_file, "id": question,
                                                    "decision": "rejected", "reason": "ambiguous wording"})
        self.assertEqual(status, 200)
        self.assertTrue(record["reviewed_at"])
        reviews_file = self.root / "results" / "reviews" / "questions-agri-without-pluviometer.template.reviews.jsonl"
        self.assertEqual(len(reviews_file.read_text(encoding="utf-8").splitlines()), 2)
        self.assertEqual(self.questions()["reviews"][question]["decision"], "rejected")

        # Regenerating the questions file never touches the reviews.
        path = self.root / "results" / self.questions_file
        content = path.read_text(encoding="utf-8")
        path.unlink()
        path.write_text(content, encoding="utf-8")
        self.assertEqual(self.questions()["reviews"][question]["reason"], "ambiguous wording")

        status, first = self.call("/api/export", {"file": self.questions_file})
        self.assertEqual(status, 200, first)
        second = self.call("/api/export", {"file": self.questions_file})[1]
        self.assertNotEqual(first["output"], second["output"])
        merged = [json.loads(line) for line in (self.root / first["output"]).read_text(encoding="utf-8").splitlines()]
        row = next(row for row in merged if row["id"] == question)
        self.assertEqual((row["review_status"], row["review_rationale"]), ("rejected", "ambiguous wording"))
        self.assertEqual(first["counts"]["rejected"], 1)
        self.assertEqual(path.read_text(encoding="utf-8"), content)  # the original stays untouched

    def test_review_validation(self):
        question = self.questions()["rows"][0]["id"]
        status, data = self.call("/api/reviews", {"file": self.questions_file, "id": question, "decision": "rejected"})
        self.assertEqual((status, data["error"]), (400, "A rejection needs a short reason"))
        status, data = self.call("/api/reviews", {"file": self.questions_file, "id": "q-nope", "decision": "accepted"})
        self.assertEqual(status, 400)
        self.assertIn("'q-nope' is not in", data["error"])

    # ------------------------------------------------------------ ask
    def test_ask_sends_only_the_question_and_never_reads_removed_or_original_evidence(self):
        row = next(row for row in self.questions()["rows"] if row["role"] == "unsupported_target")
        opened = []
        real = {name: getattr(Path, name) for name in ("open", "read_text", "read_bytes")}

        def recorder(name):
            def wrapper(path, *arguments, **keywords):
                opened.append(str(path))
                return real[name](path, *arguments, **keywords)
            return wrapper

        FakeOllama.requests.clear()
        with mock.patch.multiple(Path, **{name: recorder(name) for name in real}):
            status, answer = self.call("/api/ask", {"file": self.questions_file, "id": row["id"], "model": "qwen2.5:7b-instruct"})
        self.assertEqual(status, 200, answer)
        self.assertEqual(answer["gold_answer"], row["gold_answer"])
        self.assertTrue(opened)
        original_registry = Path(row["support"]["original"]["registry"]).name
        for path in opened:
            self.assertNotIn(".removed.", path)
            self.assertNotIn("data/ablated", Path(path).as_posix())
            self.assertNotIn(original_registry, path)
            self.assertNotIn("registry-", path)

        payload = FakeOllama.requests[-1]
        sent = json.dumps(payload["messages"])
        self.assertEqual(payload["messages"][-1]["content"], row["question"])
        self.assertNotIn(row["gold_answer"], sent)
        self.assertNotIn("http", sent)
        self.assertEqual(payload["options"], {"temperature": 0, "seed": 0})

        log = [json.loads(line) for line in (self.root / "results" / "ask-log.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual((log[-1]["model"], log[-1]["digest"], log[-1]["question_id"]),
                         ("qwen2.5:7b-instruct", "d" * 64, row["id"]))
        self.assertEqual(log[-1]["raw_response"]["message"]["content"], "I don't know.")

    def test_removed_evidence_and_other_files_are_refused(self):
        removed = "agri-without-pluviometer.removed.ttl"
        for path, body in [
            ("/api/ask", {"file": removed, "id": "x", "model": "qwen2.5:7b-instruct"}),
            ("/api/ask", {"file": "../data/ablated/" + removed, "id": "x", "model": "qwen2.5:7b-instruct"}),
            ("/api/ask", {"file": "registry-saref-original/CORE.json", "id": "x", "model": "qwen2.5:7b-instruct"}),
            ("/api/ask", {"file": self.questions_file, "id": "x", "model": "gpt-4"}),
        ]:
            status, data = self.call(path, body)
            self.assertEqual(status, 400, (body, data))
        status, data = self.call("/api/manifest?file=" + removed)
        self.assertEqual((status, data["error"]), (400, "Removed-evidence files are never served"))
        self.assertEqual(self.call("/api/questions?file=..%2F..%2Fetc%2Fpasswd")[0], 400)
        self.assertNotIn(removed, json.dumps(self.call("/api/files")[1]))

    def test_results_endpoints_join_answers_with_gold(self):
        rows = self.questions()["rows"]
        folder = self.root / "results" / "runs" / "20260101-000000-test"
        folder.mkdir(parents=True)
        (folder / "config.json").write_text(json.dumps({"created_at": "t", "reviewed_only": True, "questions": 1,
                                                        "models": {"m": {"digest": "d" * 64}}, "systems": {"s": {}}}))
        (folder / "questions.jsonl").write_text(json.dumps(rows[0]) + "\n")
        output = {"question_id": rows[0]["id"], "system": "s", "model": "m", "answer": "Sensor", "abstained": False,
                  "cited_iris": [], "claimed_supported": False, "retrieved_context": None, "messages": []}
        (folder / "outputs.jsonl").write_text(json.dumps(output) + "\n")
        (folder / "scores.jsonl").write_text(json.dumps({"system": "s", "model": "m", "question_id": rows[0]["id"],
                                                         "score": {"correct": True}}) + "\n")
        (folder / "metrics.json").write_text(json.dumps({"rows": [{"metric": "accuracy"}]}))
        status, runs = self.call("/api/runs")
        self.assertEqual((status, runs[0]["name"], runs[0]["evaluated"]), (200, folder.name, True))
        status, run = self.call("/api/run?name=" + folder.name)
        self.assertEqual(status, 200, run)
        answer = run["answers"][0]
        self.assertEqual((answer["answer"], answer["score"]["correct"]), ("Sensor", True))
        self.assertEqual(answer["question"]["gold_answer_by_snapshot"], rows[0]["gold_answer_by_snapshot"])
        for name in ("..", "../reviews", "x.removed.ttl", "missing-run"):
            self.assertEqual(self.call("/api/run?name=" + name)[0], 400, name)

        judgment = {"run": folder.name, "question_id": rows[0]["id"], "system": "s", "model": "m"}
        status, data = self.call("/api/judgments", {**judgment, "judgment": "maybe"})
        self.assertEqual(status, 400)
        self.assertIn("Judgment must be one of", data["error"])
        self.assertEqual(self.call("/api/judgments", {**judgment, "model": "other", "judgment": "wrong"})[0], 400)
        self.assertEqual(self.call("/api/judgments", {**judgment, "judgment": "wrong"})[0], 200)
        status, record = self.call("/api/judgments", {**judgment, "judgment": "correct", "note": "matches gold"})
        self.assertEqual((status, record["note"]), (200, "matches gold"))
        path = folder.parent / f"{folder.name}.judgments.jsonl"
        self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 2)
        run = self.call("/api/run?name=" + folder.name)[1]
        self.assertEqual((run["judged"], run["answers"][0]["judgment"]["judgment"]), (1, "correct"))
        status, data = self.call("/api/evaluate", {"run": folder.name})
        self.assertEqual(status, 200, data)
        metrics = json.loads((folder / "metrics.json").read_text(encoding="utf-8"))
        judged = [row for row in metrics["rows"] if row["metric"] == "judged_accuracy" and row["role"] == "all"
                  and row["template"] == "all"]
        self.assertEqual((judged[0]["numerator"], judged[0]["denominator"]), (1, 1))
        self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 2)  # evaluation never edits judgments

    def test_host_and_content_type_checks(self):
        self.assertEqual(self.call("/api/files", headers={"Host": "evil.example"})[0], 403)
        status, data = self.call("/api/reviews", {"file": self.questions_file}, headers={"Content-Type": "text/plain"})
        self.assertEqual((status, data["error"]), (400, "POST requests must be application/json"))


if __name__ == "__main__":
    unittest.main()
