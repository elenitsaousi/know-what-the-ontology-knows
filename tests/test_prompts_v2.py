from pathlib import Path
import unittest

from src.evaluate import read_jsonl
from src.prompts_v2 import (LLMOnlyV2, TextRAGV2, generic_abstention, ontology_of, prompt, query_tokens,
                            says_absent, scope_words)
from src.systems import common
from src.systems.llm_only import PROMPTS
from src.systems.text_rag import ReducedRegistryIndex, tokens


ROOT = Path(__file__).resolve().parents[1]
HELDOUT_V1 = [ROOT / "results" / f"benchmark-saref-heldout.{w}.jsonl" for w in ("template", "natural")]


class FakeClient:
    def __init__(self):
        self.messages = []

    def __call__(self, messages):
        self.messages.append(messages)
        return {"answer": "x", "abstained": False, "cited_iris": [], "claimed_supported": False, "error": None}


class PromptTests(unittest.TestCase):
    def test_saref_prompts_are_the_frozen_prompts_character_for_character(self):
        self.assertEqual(prompt("abstain", "SAREF"), PROMPTS["abstain"])
        self.assertEqual(prompt("forced", "SAREF"), PROMPTS["forced"])

    def test_other_ontologies_fill_the_same_template(self):
        for ontology in ("FIBO", "IOF"):
            text = prompt("abstain", ontology)
            self.assertEqual(text, PROMPTS["abstain"].replace("SAREF", ontology))
            self.assertNotIn("SAREF", text)
        self.assertEqual(prompt("forced", "FIBO"), PROMPTS["forced"])
        with self.assertRaises(ValueError):
            prompt("abstain", "Wikidata")

    def test_llm_only_v2_sends_the_question_ontology(self):
        client = FakeClient()
        LLMOnlyV2(client, "abstain").answer('Does FIBO SEC define a class called "bond"?', "FIBO")
        self.assertIn("from the FIBO ontology", client.messages[0][0]["content"])

    def test_ontology_of_heldout_v1_rows_is_saref(self):
        rows = read_jsonl(HELDOUT_V1[0])
        self.assertEqual({ontology_of(row) for row in rows}, {"SAREF"})
        with self.assertRaises(ValueError):
            ontology_of({"id": "q", "entity_iris": ["https://example.org/X"]})


class RetrievalTests(unittest.TestCase):
    def test_heldout_v1_queries_equal_the_frozen_ones_unless_a_lobe_is_named(self):
        changed = 0
        for path in HELDOUT_V1:
            for row in read_jsonl(path):
                frozen, v2 = tokens(row["question"]), query_tokens(row["question"], scope_words(row))
                if frozen != v2:
                    changed += 1
                    remaining = iter(frozen)  # v2 keeps the frozen order and drops only lobe tokens
                    self.assertTrue(all(token in remaining for token in v2), row["question"])
                    dropped = list(frozen)
                    for token in v2:
                        dropped.remove(token)
                    self.assertTrue(set(dropped) <= set(tokens(row["lobe"])), (row["question"], dropped))
        self.assertEqual(changed, 24)  # the 4 lobe-scoped control groups x 3 templates x 2 wordings

    def test_scope_words_are_removed_outside_labels_only(self):
        row = {"ontology": "IOF", "lobe": "supplychain", "scope": "IOF Supply Chain", "entity_iris": []}
        query = query_tokens('Does IOF Supply Chain define a class called "manufacturing supply chain system"?',
                             scope_words(row))
        self.assertEqual(query, ["manufacturing", "supply", "chain", "system"])
        row = {"ontology": "FIBO", "lobe": "SEC", "scope": "FIBO SEC", "entity_iris": []}
        self.assertEqual(query_tokens('In FIBO SEC, which class is "bond" a direct subclass of?', scope_words(row)),
                         ["bond", "subclass"])

    def test_retrieval_matches_the_frozen_index_on_a_heldout_v1_registry(self):
        rows = [row for row in read_jsonl(HELDOUT_V1[0]) if row["lobe"].lower() not in row["question"].lower()]
        registry = rows[0]["support"]["reduced"]["registry"]
        if not Path(registry).is_dir():
            self.skipTest("heldout-v1 registry not present")
        rag = TextRAGV2(FakeClient())
        frozen_index = ReducedRegistryIndex(registry)
        for row in [r for r in rows if r["support"]["reduced"]["registry"] == registry]:
            _, hits = rag.retrieve(row["question"], registry, scope_words(row))
            self.assertEqual([(r["iri"], s) for r, s in hits],
                             [(r["iri"], s) for r, s in frozen_index.search(row["question"])])


class AbstentionTests(unittest.TestCase):
    FROZEN_ABSENT = ["I don't know.", "This class is not defined in SAREF.", "It is not in the ontology.",
                     "The excerpts do not contain the answer.", "Not found in SAREF.", "No such class."]
    NEW_ABSENT = ["This class is not in FIBO.", "It is not part of the IOF Core.", "Not in FIBO SEC.",
                  "The term is not in IOF Supply Chain.", "not covered by FIBO", "It is not in the Biopharma module.",
                  "This is not in SAREF4BLDG.", "Not mentioned in IOF."]
    NOT_ABSENT = ["Yes, FIBO SEC defines it.", "It is a subclass of bond in FIBO.", "Yes.",
                  "A share that is not in default.", "It is in IOF Core."]

    def test_frozen_patterns_are_a_subset(self):
        for text in self.FROZEN_ABSENT:
            self.assertTrue(common.says_absent(text), text)
            self.assertTrue(says_absent(text), text)

    def test_fibo_and_iof_phrasings(self):
        for text in self.NEW_ABSENT:
            self.assertTrue(says_absent(text), text)
        for text in self.NOT_ABSENT:
            self.assertFalse(says_absent(text), text)

    def test_patterns_are_installed_and_restored(self):
        import src.evaluate as evaluate
        import src.verify.common as verify_common
        before = (common.says_absent, verify_common.says_absent, evaluate.says_absent)
        with generic_abstention():
            self.assertTrue(evaluate.says_absent("Not in FIBO."))
            self.assertTrue(common.output_record({"answer": "Not in IOF.", "abstained_flag": False, "cited_iris": [],
                                                  "claimed_supported": False}, None)["abstained_text"])
        self.assertEqual((common.says_absent, verify_common.says_absent, evaluate.says_absent), before)
        self.assertFalse(evaluate.says_absent("Not in FIBO."))


class RunnerTests(unittest.TestCase):
    def test_bridge_folder_answers_with_the_v2_systems(self):
        import json
        import tempfile
        from src import models_local
        from src.models_local_v2 import RunFolderV2
        plan = models_local.load_plan(ROOT / "docs" / "prompts_v2_bridge_plan.json")
        folder = RunFolderV2(plan, "heldout-template", HELDOUT_V1[0], plan["models"][0], 0)
        self.assertEqual(folder.folder.parts[:2], ("results", "models_local_v2"))
        if not Path(folder.questions[0]["support"]["reduced"]["registry"]).is_dir():
            self.skipTest("heldout-v1 registries not present")
        folder.questions = folder.questions[:2]
        client = FakeClient()
        with tempfile.TemporaryDirectory() as directory:
            folder.folder = Path(directory)
            folder.answer_all(client, lambda result: None)
            records = [json.loads(line) for line in (Path(directory) / "outputs.jsonl").read_text().splitlines()]
        self.assertEqual([r["system"] for r in records], ["llm_only_abstain"] * 2 + ["llm_only_forced"] * 2 + ["text_rag"] * 2)
        self.assertTrue(all(r["prompts"] == "prompts-v2" for r in records))
        self.assertEqual(client.messages[0][0]["content"], PROMPTS["abstain"])
        self.assertIn("saref", records[-1]["retrieved_context"]["query_scope_words"])
        self.assertIn("seed", folder.config({"digest": "x"}, {"commit": "c", "tag": None, "dirty": False}))


if __name__ == "__main__":
    unittest.main()


class HypothesisTests(unittest.TestCase):
    def test_h1_h3_hold_on_the_models_local_v1_1_baseline(self):
        import json
        from src import models_local
        from src.models_local_v2 import hypotheses, pooled_items
        plan = json.loads((ROOT / "docs" / "prompts_v2_bridge_plan.json").read_text())
        folders = [ROOT / "results" / "models_local" / "heldout-template" / f"{models_local.slug(m['tag'])}-s0"
                   for m in plan["models"]]
        if not all((folder / "scores.jsonl").is_file() for folder in folders):
            self.skipTest("models-local-v1.1 runs not present")
        result = hypotheses(pooled_items(folders))
        self.assertTrue(all(result[key]["holds"] for key in ("H1", "H2", "H3")), result)
        self.assertEqual((result["H2"]["removed"], result["H2"]["text_rag_cases"]), (0, 6))

    def test_h2_counts_cases_the_entity_check_removes(self):
        from unittest import mock
        from src import models_local_v2
        def item(system, qid, sfg):
            return {"system": system, "model_tag": "m", "question_id": qid, "role": "unsupported_target",
                    "template": "definition", "score": {"silent_false_grounding": sfg}}
        items = [item("text_rag", q, True) for q in "abcde"] + [item("text_rag+entity_check", q, q != "a") for q in "abcde"]
        with mock.patch.object(models_local_v2, "metrics", return_value=[]):
            result = models_local_v2.hypotheses(items)
        self.assertEqual((result["H2"]["removed"], result["H2"]["added"]), (1, 0))
        self.assertFalse(result["H2"]["holds"])  # 1 of 5 = 20% > 10%
        self.assertFalse(result["H1"]["holds"])
