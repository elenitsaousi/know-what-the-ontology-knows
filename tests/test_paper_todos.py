"""src.paper_todos and src.definition_judging (existing outputs only; no model call)."""

import csv
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from src import definition_judging as judging
from src.paper_todos import PILOT, PREVIOUS, failure_kind, recheck_pilot, traces, wilson
from src.evaluate import read_jsonl


EXCERPT = ("IRI: https://saref.etsi.org/saref4wear/ElectricalProperty\nLabel: Electrical property\nKind: class\n"
           "Definition: Class to group those electrical properties related to wearables.\n"
           "Direct superclasses: https://saref.etsi.org/saref4wear/WearableProperty (Wearable property)")
RECORD = {"iri": "https://saref.etsi.org/saref4wear/ElectricalProperty", "excerpt": EXCERPT}


class TodoTests(unittest.TestCase):
    def test_wilson_interval(self):
        low, high = wilson(160, 414)
        self.assertAlmostEqual(low, 0.341, places=3)
        self.assertAlmostEqual(high, 0.434, places=3)
        self.assertEqual(wilson(0, 0), (None, None))

    def test_failure_kinds(self):
        self.assertEqual(failure_kind("request failed: timed out"), "timeout")
        self.assertEqual(failure_kind("invalid JSON: Expecting value"), "invalid JSON")
        self.assertEqual(failure_kind("request failed: HTTP Error 500"), "other")

    def test_tracing_an_answer_to_a_retrieved_record(self):
        own = "Electrical safety property"
        self.assertIn("names its label", traces("Electrical property", set(), RECORD, own))
        self.assertIn("cites its IRI", traces("x", {RECORD["iri"]}, RECORD, own))
        self.assertIn("names one of its direct superclasses", traces("Wearable property", set(), RECORD, own))
        self.assertIn("overlaps its definition",
                      traces("Class to group electrical properties related to wearables", set(), RECORD, own))
        self.assertEqual(traces("Health device", set(), RECORD, own), [])
        # the question's own label is not a trace
        self.assertEqual(traces("Electrical safety property", set(), RECORD, own), [])

    def test_pilot_recheck_reproduces_the_current_file(self):
        if not PREVIOUS.is_file():
            self.skipTest("pilot run not present")
        self.assertEqual(recheck_pilot(False), read_jsonl(PILOT / "outputs.claim_check.jsonl"))
        fixed = recheck_pilot(True)
        current = read_jsonl(PILOT / "outputs.claim_check.jsonl")
        self.assertEqual(sum(a != b for a, b in zip(fixed, current)), 50)
        self.assertTrue(all(a["verification"]["label"] == b["verification"]["label"] for a, b in zip(fixed, current)))


class JudgingTests(unittest.TestCase):
    def test_kappa(self):
        self.assertEqual(judging.kappa([(1, 1), (0, 0)]), 1.0)
        self.assertAlmostEqual(judging.kappa([(1, 1)] * 8 + [(0, 0), (1, 0)]), 0.6154, places=3)

    def test_report_on_a_filled_sample(self):
        population = [{"id": f"t|m|q{i}", "ontology": o, "question": "?", "gold definition": "g", "answer": "a",
                       "string_match_correct": c, "answered": answered}
                      for i, (o, c, answered) in enumerate([("SAREF", 1, True)] * 6 + [("SAREF", 0, True)] * 3
                                                            + [("SAREF", 0, False)] + [("FIBO", 1, True)] * 4
                                                            + [("FIBO", 0, True)] * 2 + [("IOF", 1, True)] * 4
                                                            + [("IOF", 0, True)] * 2)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "filled.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=judging.COLUMNS)
                writer.writeheader()
                for row in population:
                    if row["answered"]:  # human agrees except for one SAREF string-match-correct answer
                        human = row["string_match_correct"] if row["id"] != "t|m|q0" else 0
                        writer.writerow({k: row.get(k, "") for k in judging.COLUMNS} | {"human_correct": human})
            with mock.patch.object(judging, "CSV", path), mock.patch.object(judging, "population", lambda: population):
                text = judging.report(log=lambda line: None)
        self.assertIn("| correct | 13 | 1 |", text)
        self.assertIn("| SAREF | 10 | 0.600 | 0.500 |", text)  # 6/10 by string; 5 human-correct of 6, abstention incorrect

    def test_report_refuses_an_unfilled_sample(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.csv"
            with path.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=judging.COLUMNS)
                writer.writeheader()
                writer.writerow({"id": "x", "string_match_correct": 1, "human_correct": ""})
            with mock.patch.object(judging, "CSV", path), self.assertRaises(ValueError):
                judging.report(log=lambda line: None)


if __name__ == "__main__":
    unittest.main()
