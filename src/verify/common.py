"""Shared rules for verifiers.

A verifier wraps one existing answer and returns a new output record in the
shared schema, under its own system name, with:

* FULL     every check passed; the answer is kept and claimed as supported;
* PARTIAL  some checks passed; the answer is kept but no longer claimed as supported;
* NONE     nothing passed; the answer becomes an abstention (empty answer, no citations);
* ABSTAINED the original answer already was an abstention (flag set, or the text
  says the information is absent); it is passed through unchanged, because
  there is nothing to verify ("not in the ontology" for an existence question
  is the correct "no" and must not be emptied).

The original answer, abstention and support claim are always kept.
"""

from src.systems.common import says_absent


LABELS = ("FULL", "PARTIAL", "NONE", "ABSTAINED")


def is_abstention(output):
    return bool(output.get("abstained_flag", output["abstained"])) or says_absent(output["answer"])


def label_from(passed, total):
    if not total or not passed:
        return "NONE"
    return "FULL" if passed == total else "PARTIAL"


def verified_output(original, system, label, verification):
    record = dict(original)
    record.update({
        "system": system,
        "source_system": original["system"],
        "original_answer": original["answer"],
        "original_abstained": original["abstained"],
        "original_abstained_flag": original.get("abstained_flag", original["abstained"]),
        "original_abstained_text": original.get("abstained_text", False),
        "original_claimed_supported": original["claimed_supported"],
        "original_cited_iris": original["cited_iris"],
        "verification": {"label": label, **verification},
    })
    if label == "NONE":
        record.update(answer="", abstained=True, abstained_flag=True, abstained_text=False, claimed_supported=False,
                      cited_iris=[])
    elif label in ("FULL", "PARTIAL"):
        record["claimed_supported"] = label == "FULL"
    return record
