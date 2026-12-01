"""provenance-v2: the verdict on an answer is the grade of the asked claim only.

provenance-v1 (src.verify.provenance, unchanged) grades every extracted claim (ASSERTED, ENTAILED,
ANALOGICAL, UNSUPPORTED) and labels the answer by its WEAKEST claim about the question's entity, so
an extra, unrelated claim can sink a correct answer. provenance-v2 keeps the per-claim grades exactly
as provenance-v1 computes them (Provenance.label_claim) and changes only the aggregation:

1. The asked claim is a claim that
   - is about the question's subject class: provenance-v1's own `about_question_entity` (the claim's
     subject resolves, by verifier-v1 resolution, to the class named by the question's first quoted
     label; for a class absent from the snapshot, its normalized label equals that label);
   - has the predicate the question asks for: subClassOf (entailment and direct-superclass questions),
     definition (definition questions), isClass (class-existence questions);
   - for entailment questions only, has an object that resolves by verifier-v1 resolution
     (src.verify.claim_check.Snapshot.resolve: exact IRI, prefixed name, exact label, normalized label
     or local name; external IRIs allowed) to one of the IRIs the question's second quoted label
     resolves to. No other matching (no substrings, no synonyms, no edit distance).
2. Verdict: the grade of the asked claim. If several claims qualify, the weakest of them (each asked
   claim must hold). If none qualifies, UNSUPPORTED. Accepted = ASSERTED or ENTAILED.
3. Every other claim keeps its own grade and is reported separately; it never changes the verdict.

Negation: claims are subject-predicate-object triples without a polarity. A negated answer ("X is not a
kind of Y") yields no matching claim (predicate "other", an object such as "not Y" that does not
resolve to Y, or no claim at all), so its verdict is UNSUPPORTED.
"""

import re

from src.verify.claim_check import question_label
from src.verify.provenance import LABELS


VERSION = "provenance-v2"
ACCEPT = ("ASSERTED", "ENTAILED")
ASKED_PREDICATE = {"entailment": "subClassOf", "direct_superclass": "subClassOf", "definition": "definition",
                   "class_existence": "isClass"}


def quoted_labels(question):
    return re.findall(r'"([^"]+)"', question or "")


def asked_objects(snapshot, question, template):
    """IRIs the asked object may denote (entailment only: the second quoted label); None = any object."""
    if template != "entailment":
        return None
    labels = quoted_labels(question)
    if len(labels) < 2:
        return set()
    iris, _ = snapshot.resolve(labels[1], external=True)
    return set(iris)


def weakest(claims):
    return max(claims, key=lambda claim: (LABELS.index(claim["label"]), -claim["confidence"]))


def aggregate(graded_claims, template, wanted_objects, resolve):
    """Verdict from per-claim grades (provenance-v1 label_claim records). `resolve(text)` returns the IRIs
    an object text resolves to (verifier-v1 resolution)."""
    predicate = ASKED_PREDICATE[template]
    asked, other = [], []
    for claim in graded_claims:
        matches = (claim["about_question_entity"] and claim["predicate"] == predicate
                   and (wanted_objects is None or bool(set(resolve(claim["object"])) & wanted_objects)))
        (asked if matches else other).append(claim)
    if not asked:
        return {"version": VERSION, "label": "UNSUPPORTED", "confidence": 0.0, "accepted": False,
                "asked_claims": [], "other_claims": other,
                "reason": "no claim matches the asked claim"}
    verdict = weakest(asked)
    return {"version": VERSION, "label": verdict["label"], "confidence": verdict["confidence"],
            "accepted": verdict["label"] in ACCEPT, "asked_claims": asked, "other_claims": other,
            "reason": f"grade of the asked claim ({len(asked)} candidate(s); weakest counts)"}


def label_answer_v2(provenance, claims, question, template, answer=""):
    """provenance-v2 verdict for one answer: provenance-v1 per-claim grades, asked-claim aggregation."""
    snapshot = provenance.snapshot
    label = question_label(question)
    entity_iris, _ = snapshot.resolve(label) if label else ([], None)
    graded = [provenance.label_claim(claim, entity_iris, label, answer) for claim in claims]
    wanted = asked_objects(snapshot, question, template)
    return aggregate(graded, template, wanted, lambda text: snapshot.resolve(text, external=True)[0])


def from_v1(graded_answer, snapshot, question, template):
    """provenance-v2 verdict from an existing provenance-v1 answer record (its per-claim grades), with
    no regrading: used to re-score logged runs."""
    claims = (graded_answer or {}).get("claims") or []
    wanted = asked_objects(snapshot, question, template)
    return aggregate(claims, template, wanted, lambda text: snapshot.resolve(text, external=True)[0])
