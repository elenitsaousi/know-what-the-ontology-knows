import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.request

from src.ui.server import UserError, read_jsonl
from src.ui_v2.server import ReviewApp, make_server


def row(qid, template, role, root=None, question=None, **extra):
    base = {
        "id": qid, "template": template, "role": role, "root": root, "split_group": root or qid,
        "lobe": "SAREF4WATR", "ontology": "SAREF", "entity_label": "Manhole",
        "question": question or {"class_existence": 'Does SAREF define a class called "Manhole"?',
                                 "definition": 'How does SAREF define "Manhole"?',
                                 "direct_superclass": 'In SAREF, which class is "Manhole" a direct subclass of?'}[template],
        "acceptable_answers": [{"text": "yes"}] if template == "class_existence" else [{"text": "Transport asset"}],
        "gold_answer": "Transport asset",
    }
    base["question_template"] = base["question"]
    return {**base, **extra}


class ReviewAppTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        (self.root / "results").mkdir()
        rows = [row("q1", "class_existence", "unsupported_target", "R"),
                row("q2", "direct_superclass", "unsupported_target", "R"),
                row("q3", "class_existence", "supported_control", "R"),
                row("q4", "class_existence", "unsupported_target", "S")]
        for wording in ("template", "natural"):
            path = self.root / "results" / f"benchmark-v2-heldout.{wording}.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        self.app = ReviewApp(root=self.root)

    def tearDown(self):
        self.directory.cleanup()

    def reviews(self, wording):
        path = self.root / "results" / "reviews" / f"benchmark-v2-heldout.{wording}.reviews.jsonl"
        return read_jsonl(path) if path.is_file() else []

    def test_group_review_covers_the_root_and_mirrors(self):
        out = self.app.group_review({"file": "benchmark-v2-heldout.template.jsonl", "group": "R",
                                     "decision": "accepted", "mirror": True})
        self.assertEqual(out["written"], {"benchmark-v2-heldout.template.jsonl": 3,
                                          "benchmark-v2-heldout.natural.jsonl": 3})
        self.assertEqual({r["id"] for r in self.reviews("template")}, {"q1", "q2", "q3"})
        self.assertTrue(all(r["scope"] == "group" for r in self.reviews("natural")))

    def test_group_reject_needs_a_reason_and_v2_files_only(self):
        with self.assertRaises(UserError):
            self.app.group_review({"file": "benchmark-v2-heldout.template.jsonl", "group": "R", "decision": "rejected"})
        with self.assertRaises(UserError):
            self.app.group_review({"file": "benchmark-saref-heldout.template.jsonl", "group": "R", "decision": "accepted"})

    def test_edit_is_validated_logged_and_keeps_gold(self):
        file = "benchmark-v2-heldout.template.jsonl"
        with self.assertRaisesRegex(UserError, "quoted"):
            self.app.edit_question({"file": file, "id": "q2", "question": "In SAREF, what is the parent class of Manhole?"})
        with self.assertRaisesRegex(UserError, "reveals the answer"):
            self.app.edit_question({"file": file, "id": "q2",
                                    "question": 'In SAREF, is "Manhole" a subclass of transport asset?'})
        self.app.edit_question({"file": file, "id": "q2", "question": 'In SAREF, what is the parent class of "Manhole"?'})
        edited = {r["id"]: r for r in read_jsonl(self.root / "results" / file)}["q2"]
        self.assertEqual(edited["question"], 'In SAREF, what is the parent class of "Manhole"?')
        self.assertEqual(edited["gold_answer"], "Transport asset")
        self.assertEqual(edited["question_template"], 'In SAREF, which class is "Manhole" a direct subclass of?')
        log = read_jsonl(self.root / "results" / "reviews" / "benchmark-v2-heldout.template.edits.jsonl")
        self.assertEqual(log[0]["old"], 'In SAREF, which class is "Manhole" a direct subclass of?')

    def test_counterintuitive_flag_is_shared_by_both_wordings(self):
        self.app.set_flag({"file": "benchmark-v2-heldout.template.jsonl", "id": "q1", "set": True, "note": "odd"})
        info = self.app.v2_info("benchmark-v2-heldout.natural.jsonl")
        self.assertEqual(info["flags"]["q1"]["note"], "odd")
        self.app.set_flag({"file": "benchmark-v2-heldout.natural.jsonl", "id": "q1", "set": False})
        self.assertEqual(self.app.v2_info("benchmark-v2-heldout.template.jsonl")["flags"], {})
        with self.assertRaises(UserError):
            self.app.set_flag({"file": "benchmark-v2-heldout.template.jsonl", "id": "q1", "set": True, "flag": "other"})
        with self.assertRaises(UserError):
            self.app.set_flag({"file": "benchmark-v2-heldout.template.jsonl", "id": "nope", "set": True})

    def test_served_page_injects_the_v2_script(self):
        server = make_server(self.app, 0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            page = urllib.request.urlopen(f"http://127.0.0.1:{port}/").read().decode()
            self.assertIn('<script src="/review_v2.js"></script>', page)
            script = urllib.request.urlopen(f"http://127.0.0.1:{port}/review_v2.js").read().decode()
            self.assertIn("group-review", script)
            info = json.loads(urllib.request.urlopen(
                f"http://127.0.0.1:{port}/api/v2/info?file=benchmark-v2-heldout.template.jsonl").read())
            self.assertEqual(info["other_wording"], "benchmark-v2-heldout.natural.jsonl")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
