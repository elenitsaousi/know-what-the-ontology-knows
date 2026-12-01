import random
import unittest

from src.benchmark_v2 import (IOF_AV, asserted_distances, fix_definition, formula_like, choose_pair, entailment_options, guessable, pair_problems, pick,
                              review_sample, scope_name, split_targets)


E = "https://example.org/onto/"


def record(name, label, parents=(), lobe="L"):
    return {"iri": E + name, "label": label, "kinds": ["class"], "lobe": lobe,
            "parents": [E + parent for parent in parents], "definitions": []}


def toy():
    """T <- A <- B <- X ; T <- S ; A <- C ; plus D, a subclass of S."""
    records = {r["iri"]: r for r in [
        record("T", "thing"), record("A", "agent", ["T"]), record("B", "body", ["A"]),
        record("X", "xylophone", ["B"]), record("S", "site", ["T"]), record("C", "crowd", ["A"]),
        record("D", "district", ["S"]),
    ]}
    ancestors = {}
    for iri in records:
        ancestors[iri] = sorted(asserted_distances(records, iri))
    return records, ancestors


class EntailmentTests(unittest.TestCase):
    def test_positives_are_ancestors_at_distance_two_or_more(self):
        records, ancestors = toy()
        options = entailment_options(records, ancestors, None, set())
        positives = {(item["y"], item["distance"]) for item in options[E + "X"]["positives"]}
        self.assertEqual(positives, {(E + "A", 2), (E + "T", 3)})

    def test_negatives_are_siblings_of_ancestors_and_not_entailed(self):
        records, ancestors = toy()
        options = entailment_options(records, ancestors, None, set())
        negatives = {(item["y"], item["sibling_of"]) for item in options[E + "X"]["negatives"]}
        self.assertEqual(negatives, {(E + "C", E + "B"), (E + "S", E + "A")})
        # a sibling that the closure makes an ancestor (e.g. via an equivalence) is not a negative
        ancestors[E + "X"] = ancestors[E + "X"] + [E + "S"]
        options = entailment_options(records, ancestors, None, set())
        self.assertNotIn(E + "S", {item["y"] for item in options[E + "X"]["negatives"]})

    def test_excluded_classes_and_lobes_are_never_used(self):
        records, ancestors = toy()
        options = entailment_options(records, ancestors, None, {E + "A"})
        self.assertEqual({item["y"] for item in options[E + "X"]["positives"]}, {E + "T"})
        self.assertEqual(entailment_options(records, ancestors, {"other"}, set()), {})

    def test_matched_negative_is_a_sibling_of_the_positive_when_possible(self):
        records, ancestors = toy()
        options = entailment_options(records, ancestors, None, set())
        pairs = [choose_pair(E + "X", options[E + "X"], records, random.Random(seed)) for seed in range(20)]
        with_a = [negative["y"] for positive, negative in pairs if positive["y"] == E + "A"]
        self.assertTrue(with_a)
        self.assertEqual(set(with_a), {E + "S"})  # S is a sibling of A
        self.assertTrue(all(negative is not None for _, negative in pairs))

    def test_guessable_labels(self):
        self.assertTrue(guessable("weight sensor", "sensor"))
        self.assertFalse(guessable("weight sensor", "device"))


class SelectionTests(unittest.TestCase):
    def test_split_targets_is_balanced_or_closest(self):
        self.assertEqual(split_targets(28, 100, 100), (14, 14))
        self.assertEqual(split_targets(28, 5, 100), (5, 23))
        self.assertEqual(split_targets(28, 100, 3), (25, 3))
        self.assertEqual(split_targets(28, 4, 3), (4, 3))

    def test_pick_avoids_siblings_and_overlapping_subtrees(self):
        pool = [{"root": f"r{i}", "lobe": "L" if i % 2 else "M", "parents": [f"p{i // 2}"], "subtree": [f"r{i}"]}
                for i in range(8)]
        pool.append({"root": "r9", "lobe": "L", "parents": ["q"], "subtree": ["r9", "r1"]})
        chosen = pick(pool, 10, set(), set(), random.Random(0))
        parents = [parent for row in chosen for parent in row["parents"]]
        subtrees = [iri for row in chosen for iri in row["subtree"]]
        self.assertEqual(len(parents), len(set(parents)))
        self.assertEqual(len(subtrees), len(set(subtrees)))
        self.assertEqual({row["lobe"] for row in chosen}, {"L", "M"})

    def test_review_sample_is_stratified_and_deterministic(self):
        rows = [{"id": f"q{i}", "ontology": ["SAREF", "FIBO"][i % 2], "template": ["definition", "entailment"][i % 3 == 0]}
                for i in range(200)]
        first, second = review_sample(rows), review_sample(rows)
        self.assertEqual([row["id"] for row in first], [row["id"] for row in second])
        strata = {(row["ontology"], row["template"]) for row in rows}
        self.assertEqual({(row["ontology"], row["template"]) for row in first}, strata)
        for key in strata:
            total = sum((row["ontology"], row["template"]) == key for row in rows)
            drawn = sum((row["ontology"], row["template"]) == key for row in first)
            self.assertEqual(drawn, max(1, round(0.15 * total)))


class WordingTests(unittest.TestCase):
    def rows(self, control_question, negative_question):
        return [
            {"id": "t", "template": "definition", "role": "unsupported_target", "root": "R", "split_group": "R",
             "entity_label": "Evaporative cooler", "question": 'What is an "Evaporative cooler" in SAREF4BLDG?'},
            {"id": "c", "template": "definition", "role": "supported_control", "root": "R", "split_group": "R",
             "entity_label": "Fan", "question": control_question},
            {"id": "p", "template": "entailment", "role": "entailment_positive", "root": None, "split_group": "X",
             "entity_label": "Lamp", "object_label": "Distribution device",
             "question": 'In SAREF4BLDG, is a "Lamp" a kind of "Distribution device"?'},
            {"id": "n", "template": "entailment", "role": "entailment_negative", "root": None, "split_group": "X",
             "entity_label": "Lamp", "object_label": "Electric appliance", "question": negative_question},
        ]

    def test_pairs_may_differ_only_in_labels_and_articles(self):
        self.assertEqual(pair_problems(self.rows('What is a "Fan" in SAREF4BLDG?',
                                                 'In SAREF4BLDG, is a "Lamp" a kind of "Electric appliance"?')), [])

    def test_scope_or_phrasing_mismatches_are_reported(self):
        problems = pair_problems(self.rows('What is a "Fan" in SAREF?',
                                           'Is "Lamp" a type of "Electric appliance" in SAREF4BLDG?'))
        self.assertEqual([problem.split(":")[0] for problem in problems], ["root R/definition", "pair X"])

    def test_scope_names(self):
        self.assertEqual(scope_name("SAREF", "CORE"), "SAREF")
        self.assertEqual(scope_name("SAREF", "SAREF4BLDG"), "SAREF4BLDG")
        self.assertEqual(scope_name("FIBO", "SEC"), "FIBO SEC")
        self.assertEqual(scope_name("IOF", "supplychain"), "IOF Supply Chain")


class DefinitionGoldTests(unittest.TestCase):
    def row(self, supported=False):
        literal = lambda predicate, text: {"subject": "x", "predicate": IOF_AV + predicate,
                                           "object": {"kind": "literal", "value": text, "language": "en"}}
        return {"id": "q", "template": "definition", "ontology": "IOF", "entity_iris": ["x"],
                "gold_answer": "PhysicalLocationIdentifier(x) \u2194 Identifier(x) \u2227 \u2203l(Site(l) \u2227 designates(x,l))",
                "gold_triples": [
                    literal("firstOrderLogicDefinition", "PhysicalLocationIdentifier(x) \u2194 Identifier(x) \u2227 \u2203l(Site(l))"),
                    literal("naturalLanguageDefinition", "identifier that identifies a physical location (site)"),
                    literal("semiFormalNaturalLanguageDefinition", "every instance of 'physical location identifier' is ...")],
                "acceptable_answers": [], "support": {"reduced": {"supported": supported}}}

    def test_natural_language_definition_is_gold_and_the_axiom_is_dropped(self):
        fixed = fix_definition(self.row())
        self.assertEqual(fixed["gold_answer"], "identifier that identifies a physical location (site)")
        self.assertEqual([a["text"][:10] for a in fixed["acceptable_answers"]], ["identifier", "every inst"])
        self.assertFalse(any("firstOrderLogic" in t["predicate"] for t in fixed["gold_triples"]))
        self.assertNotIn("firstOrderLogic", fixed["support_query"])
        self.assertEqual(fixed["gold_answer_by_snapshot"], {"original": fixed["gold_answer"], "reduced": None})
        self.assertEqual(fix_definition(self.row(True))["gold_answer_by_snapshot"]["reduced"], fixed["gold_answer"])

    def test_formula_detection(self):
        self.assertTrue(formula_like("A(x) \u2194 B(x)"))
        self.assertTrue(formula_like("Identifier(x) and designates(x,l)"))
        self.assertFalse(formula_like("student loan (1) whose lender is a government agency"))
        self.assertFalse(formula_like("A country is a region (https://en.wikipedia.org/wiki/Country)"))


if __name__ == "__main__":
    unittest.main()
