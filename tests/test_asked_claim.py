"""provenance-v2 asked-claim aggregation (src.asked_claim)."""

import unittest

from src.asked_claim import aggregate, asked_objects, from_v1, label_answer_v2


X, Y, Z = "https://example.org/X", "https://example.org/Y", "https://example.org/Z"
NAMES = {"x": [X], "X": [X], "y": [Y], "Y": [Y], "y class": [Y], Y: [Y], "z": [Z], "Z": [Z]}


class FakeSnapshot:
    def resolve(self, text, external=False):
        text = (text or "").strip()
        if text in NAMES:
            return NAMES[text], "label"
        if text.startswith("https://") and external:
            return [text], "external iri"
        return [], "unresolvable"


def claim(predicate, obj, label, about=True, subject="x", confidence=1.0):
    return {"subject": subject, "predicate": predicate, "object": obj, "label": label, "confidence": confidence,
            "about_question_entity": about}


resolve = lambda text: FakeSnapshot().resolve(text, external=True)[0]
ENTAIL = 'In SAREF4BLDG, is "x" a kind of "y"?'


class AskedClaimTests(unittest.TestCase):
    def verdict(self, claims, template="entailment", question=ENTAIL):
        return aggregate(claims, template, asked_objects(FakeSnapshot(), question, template), resolve)

    def test_extra_unsupported_claims_do_not_change_the_verdict(self):
        result = self.verdict([claim("subClassOf", "y", "ENTAILED"), claim("other", "x is red", "UNSUPPORTED"),
                               claim("definition", "a thing", "UNSUPPORTED")])
        self.assertEqual((result["label"], result["accepted"]), ("ENTAILED", True))
        self.assertEqual(len(result["other_claims"]), 2)

    def test_no_asked_claim_is_unsupported(self):
        result = self.verdict([claim("subClassOf", "z", "ASSERTED"), claim("isClass", "Class", "ASSERTED")])
        self.assertEqual((result["label"], result["accepted"], result["asked_claims"]), ("UNSUPPORTED", False, []))
        self.assertEqual(self.verdict([])["label"], "UNSUPPORTED")

    def test_negated_asked_claim_never_matches(self):
        for negated in (claim("other", "not a kind of y", "UNSUPPORTED"), claim("subClassOf", "not y", "UNSUPPORTED")):
            result = self.verdict([negated])
            self.assertEqual((result["label"], result["asked_claims"]), ("UNSUPPORTED", []))

    def test_several_candidates_weakest_counts(self):
        result = self.verdict([claim("subClassOf", "y", "ENTAILED"), claim("subClassOf", Y, "ANALOGICAL", confidence=0.67)])
        self.assertEqual((result["label"], len(result["asked_claims"])), ("ANALOGICAL", 2))
        self.assertFalse(result["accepted"])

    def test_claims_about_another_subject_or_object_do_not_match(self):
        result = self.verdict([claim("subClassOf", "y", "ASSERTED", about=False, subject="z"),
                               claim("subClassOf", "y-ish", "ASSERTED")])  # no fuzzy matching
        self.assertEqual(result["label"], "UNSUPPORTED")

    def test_object_matching_uses_verifier_v1_resolution(self):
        self.assertEqual(self.verdict([claim("subClassOf", Y, "ENTAILED")])["label"], "ENTAILED")  # full IRI
        self.assertEqual(self.verdict([claim("subClassOf", "y class", "ENTAILED")])["label"], "ENTAILED")  # label

    def test_superclass_and_definition_questions_take_any_object(self):
        question = 'In SAREF4BLDG, which class is "x" a direct subclass of?'
        self.assertEqual(self.verdict([claim("subClassOf", "z", "ANALOGICAL", confidence=0.33),
                                       claim("other", "x is big", "UNSUPPORTED")],
                                      "direct_superclass", question)["label"], "ANALOGICAL")
        question = 'How does SAREF4BLDG define "x"?'
        self.assertEqual(self.verdict([claim("definition", "a device", "ASSERTED"), claim("subClassOf", "z", "UNSUPPORTED")],
                                      "definition", question)["label"], "ASSERTED")
        self.assertEqual(self.verdict([claim("isClass", "Class", "ENTAILED")], "class_existence",
                                      'Does SAREF4BLDG define a class called "x"?')["label"], "ENTAILED")

    def test_entailment_without_a_second_label_matches_nothing(self):
        self.assertEqual(asked_objects(FakeSnapshot(), 'Is "x" a kind of anything?', "entailment"), set())

    def test_label_answer_v2_uses_provenance_v1_per_claim_grades(self):
        class FakeProvenance:
            snapshot = FakeSnapshot()

            def label_claim(self, raw, entity_iris, entity_label, answer=""):
                grade = {"y": "ENTAILED"}.get(raw["object"], "UNSUPPORTED")
                return {**raw, "label": grade, "confidence": 1.0 if grade == "ENTAILED" else 0.0,
                        "about_question_entity": raw["subject"] == entity_label and entity_iris == [X]}
        claims = [{"subject": "x", "predicate": "subClassOf", "object": "y"},
                  {"subject": "x", "predicate": "other", "object": "something else"}]
        result = label_answer_v2(FakeProvenance(), claims, ENTAIL, "entailment")
        self.assertEqual((result["label"], len(result["other_claims"])), ("ENTAILED", 1))
        v1_record = {"claims": [FakeProvenance().label_claim(c, [X], "x") for c in claims]}
        self.assertEqual(from_v1(v1_record, FakeSnapshot(), ENTAIL, "entailment")["label"], "ENTAILED")


if __name__ == "__main__":
    unittest.main()
