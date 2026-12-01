"""Review UI with benchmark-v2 additions; the frozen UI (src.ui) is reused unchanged.

The page is the existing index.html with one extra script (review_v2.js) injected
when it is served. Additions, for benchmark-v2 files only:

* group review: accept or reject a deleted root (its target and control questions)
  or an entailment pair at once; each question gets an ordinary review record in
  the same append-only reviews file, marked with the group. Optionally mirrored to
  the other wording of the same benchmark (template <-> natural).
* question edits: replace the wording of one question. The new text must pass the
  frozen validator (src.questions.validate_paraphrase) and the v2 quoting rules;
  gold fields never change. Every edit is logged append-only in
  results/reviews/<file>.edits.jsonl, and an earlier review of that question
  becomes stale (shown in the UI) until it is reviewed again.
* a "counterintuitive" flag per question (the gold answer follows the ontology but
  contradicts domain intuition). Flags are per question id, shared by both wordings,
  append-only in results/reviews/benchmark-v2-<split>.flags.jsonl; flagged items are
  reported separately in the analysis (src.entailment_v2.flagged_ids).
* the 15% second-annotator sample (results/benchmark_v2/review-sample.json) is
  marked, and can be navigated on its own.
"""

import json
import os
from pathlib import Path
import re

from src.benchmark_v2 import WORK, wording_problems
from src.entailment_v2 import COUNTERINTUITIVE
from src.ui.server import INDEX, App, Handler, UserError, now, read_jsonl


SCRIPT = Path(__file__).with_name("review_v2.js")
V2_FILE = re.compile(r"^benchmark-v2-(pilot|heldout)\.(template|natural)\.jsonl$")


def group_of(row):
    return row.get("root") or row["split_group"]


class ReviewApp(App):
    def v2_path(self, name):
        if not isinstance(name, str) or not V2_FILE.match(name):
            raise UserError(f"Not a benchmark-v2 questions file: {name}")
        return self.pick("questions", name)

    def other_wording(self, path):
        stem, wording = V2_FILE.match(path.name).groups()
        other = path.with_name(f"benchmark-v2-{stem}.{'natural' if wording == 'template' else 'template'}.jsonl")
        return other if other.is_file() else None

    def v2_info(self, name):
        path = self.v2_path(name)
        sample_file = self.root / WORK / "review-sample.json"
        sample = json.loads(sample_file.read_text(encoding="utf-8"))["ids"] if sample_file.is_file() else []
        edits = self.root / "results" / "reviews" / (path.name[:-len(".jsonl")] + ".edits.jsonl")
        return {"file": path.name, "sample_ids": sample, "other_wording": (self.other_wording(path) or Path()).name or None,
                "edits": read_jsonl(edits) if edits.is_file() else [], "flags": self.flags(path)}

    def flags_path(self, path):
        split = V2_FILE.match(path.name).group(1)
        return self.root / "results" / "reviews" / f"benchmark-v2-{split}.flags.jsonl"

    def flags(self, path):
        """{id: latest record} for flags that are currently set."""
        latest = {}
        flags = self.flags_path(path)
        if flags.is_file():
            for record in read_jsonl(flags):
                latest[(record["id"], record["flag"])] = record
        return {qid: record for (qid, _), record in latest.items() if record["set"]}

    def set_flag(self, body):
        path = self.v2_path(body.get("file"))
        if body.get("flag", COUNTERINTUITIVE) != COUNTERINTUITIVE:
            raise UserError(f"Unknown flag {body.get('flag')!r}")
        if not isinstance(body.get("set"), bool):
            raise UserError("'set' must be true or false")
        if not any(row["id"] == body.get("id") for row in read_jsonl(path)):
            raise UserError(f"Question {body.get('id')!r} is not in {path.name}")
        record = {"id": body["id"], "flag": COUNTERINTUITIVE, "set": body["set"],
                  "note": (body.get("note") or "").strip() or None, "file": path.name, "flagged_at": now()}
        flags = self.flags_path(path)
        flags.parent.mkdir(parents=True, exist_ok=True)
        with self.lock, flags.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record

    def append_reviews(self, path, rows, decision, reason, group):
        reviews = self.reviews_path(path)
        reviews.parent.mkdir(parents=True, exist_ok=True)
        records = [{"id": row["id"], "decision": decision, "reason": reason or None, "question": row["question"],
                    "questions_file": path.name, "reviewed_at": now(), "scope": "group", "group": group}
                   for row in rows]
        with self.lock, reviews.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return records

    def group_review(self, body):
        path = self.v2_path(body.get("file"))
        group, decision = body.get("group"), body.get("decision")
        reason = (body.get("reason") or "").strip()
        if decision not in ("accepted", "rejected"):
            raise UserError("Decision must be 'accepted' or 'rejected'")
        if decision == "rejected" and not reason:
            raise UserError("A rejection needs a short reason")
        rows = [row for row in read_jsonl(path) if group_of(row) == group]
        if not rows:
            raise UserError(f"No questions of group {group!r} in {path.name}")
        written = {path.name: len(self.append_reviews(path, rows, decision, reason, group))}
        other = self.other_wording(path) if body.get("mirror") else None
        if other:
            mirrored = [row for row in read_jsonl(other) if group_of(row) == group]
            written[other.name] = len(self.append_reviews(other, mirrored, decision, reason, group))
        return {"group": group, "decision": decision, "written": written}

    def edit_question(self, body):
        path = self.v2_path(body.get("file"))
        text = (body.get("question") or "").strip()
        with self.lock:
            rows = read_jsonl(path)
            row = next((row for row in rows if row["id"] == body.get("id")), None)
            if not row:
                raise UserError(f"Question {body.get('id')!r} is not in {path.name}")
            problems = wording_problems(text, row)
            if problems:
                raise UserError("Wording rejected: " + "; ".join(problems))
            if text == row["question"]:
                raise UserError("The wording is unchanged")
            record = {"id": row["id"], "file": path.name, "old": row["question"], "new": text,
                      "reason": (body.get("reason") or "").strip() or None, "edited_at": now()}
            row["question"] = text
            row.setdefault("edits", []).append({key: record[key] for key in ("old", "new", "reason", "edited_at")})
            temporary = path.with_suffix(".tmp")
            temporary.write_text("".join(json.dumps(item, ensure_ascii=False) + "\n" for item in rows), encoding="utf-8")
            os.replace(temporary, path)
            log = self.root / "results" / "reviews" / (path.name[:-len(".jsonl")] + ".edits.jsonl")
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record


class ReviewHandler(Handler):
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/":
            page = INDEX.read_text(encoding="utf-8").replace(
                "</body>", '<script src="/review_v2.js"></script>\n</body>', 1)
            return self.handle_safely(lambda: (200, page.encode("utf-8"), "text/html; charset=utf-8"))
        if path == "/review_v2.js":
            return self.handle_safely(lambda: (200, SCRIPT.read_bytes(), "text/javascript; charset=utf-8"))
        if path == "/api/v2/info":
            from urllib.parse import parse_qs, urlparse
            query = {key: values[0] for key, values in parse_qs(urlparse(self.path).query).items()}
            return self.handle_safely(lambda: self.app.v2_info(query.get("file")))
        return super().do_GET()

    def do_POST(self):
        routes = {"/api/v2/group-review": self.app.group_review, "/api/v2/edit": self.app.edit_question,
                  "/api/v2/flag": self.app.set_flag}
        if self.path not in routes:
            return super().do_POST()

        def route():
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                raise UserError("POST requests must be application/json")
            length = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except ValueError as error:
                raise UserError(f"Invalid JSON: {error}") from error
            if not isinstance(body, dict):
                raise UserError("Request body must be a JSON object")
            return routes[self.path](body)

        self.handle_safely(route)


def make_server(app, port):
    from http.server import ThreadingHTTPServer
    from src.ui.server import HOST
    handler = type("BoundReviewHandler", (ReviewHandler,), {"app": app})
    return ThreadingHTTPServer((HOST, port), handler)
