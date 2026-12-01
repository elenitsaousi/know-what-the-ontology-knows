import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from src import provenance_v2
from src.entailment_v2 import outcomes, polarity_correct
from src.verify import provenance


def git(root, *arguments):
    subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "test@example.org")
        git(self.root, "config", "user.name", "test")
        (self.root / "results").mkdir()
        self.heldout = self.root / provenance_v2.V2_HELDOUT[0]
        self.heldout.write_text('{"id": "q-1"}\n', encoding="utf-8")
        (self.root / "results" / "benchmark-saref-heldout.template.jsonl").write_text("{}\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "benchmark")

    def tearDown(self):
        self.directory.cleanup()

    def reason(self, path):
        return provenance_v2.gate_reason(path, self.root, "benchmark-v2")

    def run_folder(self, benchmark):
        folder = self.root / "results" / "models_local" / "v2-heldout-template" / "m-s0"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "config.json").write_text(json.dumps({"benchmark": benchmark}), encoding="utf-8")
        return folder

    def test_sealed_until_the_tag_exists(self):
        self.assertIn("does not exist", self.reason(self.heldout))
        git(self.root, "tag", "benchmark-v2")
        self.assertIsNone(self.reason(self.heldout))
        self.assertIsNone(self.reason(self.run_folder(provenance_v2.V2_HELDOUT[0])))

    def test_other_heldout_sets_and_changed_files_stay_refused(self):
        git(self.root, "tag", "benchmark-v2")
        self.assertIn("not benchmark-v2", self.reason(self.root / "results" / "benchmark-saref-heldout.template.jsonl"))
        self.assertIn("not benchmark-v2", self.reason(self.run_folder("results/benchmark-saref-heldout.template.jsonl")))
        self.heldout.write_text('{"id": "q-2"}\n', encoding="utf-8")
        self.assertIn("differs", self.reason(self.heldout))

    def test_paths_without_the_marker_pass(self):
        self.assertIsNone(self.reason(self.root / "results" / "benchmark-v2-pilot.template.jsonl"))

    def test_wrapper_restores_the_frozen_refusal_and_refuses_tune(self):
        original = provenance.refuse_heldout
        with self.assertRaises(SystemExit):
            provenance_v2.main(["tune", "--run", "x", "--benchmark", "y"])
        self.assertIs(provenance.refuse_heldout, original)


class EntailmentScoringTests(unittest.TestCase):
    def test_polarity_uses_the_frozen_parser(self):
        question = {"gold_answer": "no"}
        self.assertTrue(polarity_correct("No, it is not.", question))
        self.assertFalse(polarity_correct("Yes.", question))
        self.assertIsNone(polarity_correct("It depends.", question))

    def test_outcomes(self):
        questions = {"p": {"template": "entailment", "gold_answer": "yes"},
                     "q": {"template": "entailment", "gold_answer": "yes"},
                     "n": {"template": "entailment", "gold_answer": "no"},
                     "d": {"template": "definition", "gold_answer": "x"}}
        labelled = [
            {"question_id": "p", "original_answer": "Yes.", "binary": "NONE", "graded": {"label": "ENTAILED"}},
            {"question_id": "p", "original_answer": "Yes, it is.", "binary": "PARTIAL", "graded": {"label": "ANALOGICAL"}},
            {"question_id": "q", "original_answer": "Yes.", "binary": "FULL", "graded": {"label": "ASSERTED"}},
            {"question_id": "p", "original_answer": "No.", "binary": "NONE", "graded": None},
            {"question_id": "n", "original_answer": "Yes.", "binary": "PARTIAL", "graded": {"label": "UNSUPPORTED"}},
            {"question_id": "d", "original_answer": "Yes.", "binary": "FULL", "graded": {"label": "ASSERTED"}},
        ]
        result = outcomes(labelled, questions, flagged={"q"})
        everything = result["all"]
        self.assertEqual(everything["positives"]["yes_answers"], 3)
        # NONE rejects; PARTIAL and FULL accept. FULL only: PARTIAL rejects too.
        self.assertEqual(everything["positives"]["rejected"],
                         {"claim_check": 1, "claim_check_full_only": 2, "graded": 1})
        self.assertEqual(everything["negatives"]["accepted"],
                         {"claim_check": 1, "claim_check_full_only": 0, "graded": 0})
        self.assertEqual(result["flagged"]["positives"]["yes_answers"], 1)
        self.assertEqual(result["unflagged"]["positives"]["yes_answers"], 2)
        self.assertEqual(result["flagged_ids"], ["q"])

    def test_flagged_ids_use_the_latest_record(self):
        from src.entailment_v2 import flagged_ids
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "flags.jsonl"
            records = [{"id": "a", "flag": "counterintuitive", "set": True},
                       {"id": "b", "flag": "counterintuitive", "set": True},
                       {"id": "a", "flag": "counterintuitive", "set": False}]
            path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
            self.assertEqual(flagged_ids(path), {"b"})

if __name__ == "__main__":
    unittest.main()
