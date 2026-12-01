import csv
from pathlib import Path
import tempfile
import unittest

from src.analysis_v2 import DECISION_COLUMN, cohen_kappa, h4, sample_review


def item(qid, answer, binary, graded):
    return {"question_id": qid, "original_answer": answer, "binary": binary, "graded": {"label": graded}}


class H4Tests(unittest.TestCase):
    def setUp(self):
        self.questions = {f"p{i}": {"template": "entailment", "gold_answer": "yes", "split_group": f"X{i}"} for i in range(20)}
        self.questions.update({f"n{i}": {"template": "entailment", "gold_answer": "no", "split_group": f"X{i}"} for i in range(20)})

    def test_holds_when_graded_keeps_entailed_yes_and_rejects_wrong_yes(self):
        labelled = [item(f"p{i}", "Yes.", "NONE", "ENTAILED") for i in range(20)]
        labelled += [item(f"n{i}", "Yes.", "NONE", "UNSUPPORTED") for i in range(20)]
        result = h4(labelled, self.questions)
        self.assertTrue(result["all"]["holds"])
        self.assertEqual(result["all"]["positives_rejection"]["claim_check"], 1.0)
        self.assertEqual(result["all"]["positives_rejection"]["graded"], 0.0)

    def test_does_not_hold_when_graded_accepts_more_wrong_yes(self):
        labelled = [item(f"p{i}", "Yes.", "NONE", "ENTAILED") for i in range(20)]
        labelled += [item(f"n{i}", "Yes.", "NONE", "ENTAILED") for i in range(20)]
        self.assertFalse(h4(labelled, self.questions)["all"]["holds"])

    def test_flagged_subsets(self):
        labelled = [item(f"p{i}", "Yes.", "NONE", "ENTAILED") for i in range(20)]
        result = h4(labelled, self.questions, flagged={"p0"})
        self.assertEqual((result["flagged"]["yes_answers"], result["unflagged"]["yes_answers"]), (1, 19))


class SampleReviewTests(unittest.TestCase):
    def test_kappa(self):
        self.assertEqual(cohen_kappa({"a": "accepted", "b": "rejected"}, {"a": "accepted", "b": "rejected"}), 1.0)
        first = {str(i): "accepted" for i in range(8)} | {"8": "rejected", "9": "rejected"}
        second = {str(i): "accepted" for i in range(8)} | {"8": "rejected", "9": "accepted"}
        self.assertAlmostEqual(cohen_kappa(first, second), 0.6154, places=3)

    def test_exclusions_are_items_rejected_by_either(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = []
            for name, decisions in (("a.csv", ["accepted", "rejected", "accepted"]),
                                    ("b.csv", ["accepted", "accepted", "rejected"])):
                path = Path(directory) / name
                with path.open("w", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=["id", DECISION_COLUMN])
                    writer.writeheader()
                    writer.writerows({"id": f"q{i}", DECISION_COLUMN: d} for i, d in enumerate(decisions))
                paths.append(path)
            result = sample_review(*paths)
        self.assertEqual(result["post_hoc_exclusions"], ["q1", "q2"])
        self.assertEqual(result["items"], 3)


if __name__ == "__main__":
    unittest.main()


class ReportCellTests(unittest.TestCase):
    def test_no_wrong_yes_on_negatives_is_reported_as_not_testable(self):
        from src.report_v2 import h4_cell
        result = {"holds": False,
                  "positives_rejection": {"difference": 0.2, "ci_low": 0.1, "ci_high": 0.3},
                  "negatives_false_acceptance": {"difference": None, "ci_low": None, "ci_high": None}}
        n = {"pos": 10, "pos_rejected_cc": 3, "pos_rejected_graded": 1, "neg": 0,
             "neg_accepted_cc": 0, "neg_accepted_graded": 0}
        cell = h4_cell(result, n)
        self.assertIn("not testable on negatives", cell)
        self.assertIn("strict reading (tagged code): does not hold; vacuous reading: holds", cell)
