"""Claim-level verifier: extract (subject, predicate, object) claims from an
answer with the model that wrote it, then check each claim deterministically
against the asserted facts of the reduced registry.

1. Extraction: the same model gets the question text, the answer and the
   retrieved context (nothing else) and returns claims through a JSON-schema
   format at temperature 0 with a fixed seed; the call is logged in full.
2. Resolution: subject and object strings become IRIs of the reduced registry:
   a full IRI that exists, a prefixed name expanded with the snapshot's
   prefixes, an exact label, then a case-insensitive normalized label or local
   name. Anything unresolvable is unsupported.
3. Support, on asserted facts only:
   * subClassOf  the exact triple (subject rdfs:subClassOf object) is asserted; the
                 object may be an external class (e.g. geo:Feature), so a full or
                 prefixed IRI, or a label / local name of one of the subject's
                 asserted parents, is accepted as the object;
   * definition  the subject has an English definition literal that the claimed
                 definition (or the answer) equals, or is contained in with at
                 least three words, after normalization;
   * isClass     the subject is declared as a class;
   * other       not checkable, so unsupported.
   Key rule: the claim's subject must be the entity the question asks about
   (its quoted label, resolved in the reduced registry). A claim supported only
   by another entity, such as a sibling, is unsupported. For a deleted class
   the entity does not resolve, so no claim about it can be supported.
4. FULL if all claims are supported, PARTIAL if some, NONE if none or no claims
   (NONE becomes an abstention; the original answer is kept).

Isolation: as text RAG, it reads only the reduced registry it is given (and
the reduced snapshot's prefix lines); never the original registry, ablation
manifests, removed evidence or gold answers.
"""

from collections import defaultdict
import json
import re

from src.evaluate import expand, normalize, snapshot_prefixes
from src.systems.text_rag import ReducedRegistryIndex, local_name
from src.verify.common import is_abstention, label_from, verified_output


PREDICATES = ("subClassOf", "definition", "isClass", "other")
CLAIM_SCHEMA = {
    "type": "object",
    "properties": {"claims": {"type": "array", "items": {
        "type": "object",
        "properties": {"subject": {"type": "string"}, "predicate": {"type": "string", "enum": list(PREDICATES)},
                       "object": {"type": "string"}},
        "required": ["subject", "predicate", "object"],
    }}},
    "required": ["claims"],
}
EXTRACTION_PROMPT = (
    "Turn the answer into the factual claims it makes about the ontology, as subject-predicate-object triples.\n"
    "Use full IRIs from the ontology excerpts for subjects and objects where possible; otherwise use the exact label.\n"
    "Predicates:\n"
    "- subClassOf: the subject class is a direct subclass of the object class;\n"
    "- definition: the object is the subject's definition text;\n"
    "- isClass: the subject is a class defined in the ontology (object: \"Class\");\n"
    "- other: any other statement.\n"
    "Only restate what the answer says. Do not add facts and do not judge whether the claims are true. "
    "If the answer makes no claim, return an empty list.\n"
    'Respond with JSON: {"claims": [{"subject": "...", "predicate": "...", "object": "..."}]}'
)
MIN_CONTAINED_WORDS = 3


def question_label(question):
    """The entity a template question asks about: its first quoted label."""
    found = re.findall(r'"([^"]+)"', question)
    return found[0] if found else None


class Snapshot:
    """Lookup tables over one reduced registry."""

    def __init__(self, registry, forbidden):
        index = ReducedRegistryIndex(registry, forbidden)
        self.registry = str(index.directory)
        self.records = index.by_iri
        self.prefixes = snapshot_prefixes(registry)
        self.exact = defaultdict(set)
        self.normalized = defaultdict(set)
        for iri, record in self.records.items():
            labels = {record.get("label") or ""} | {item["value"] for item in record["labels"]}
            for label in filter(None, labels):
                self.exact[label.strip()].add(iri)
                self.normalized[normalize(label)].add(iri)
            self.normalized[normalize(local_name(iri))].add(iri)

    def resolve(self, text, external=False):
        """(IRIs, how): exact IRI, prefixed name, exact label, normalized label or local name.
        With external=True a full or prefixed IRI is returned even if the registry has no
        record for it (external classes are not registry entities)."""
        text = (text or "").strip().strip("<>").strip()
        if not text:
            return [], "empty"
        if re.match(r"^https?://", text):
            if text in self.records:
                return [text], "iri"
            return ([text], "external iri") if external else ([], "unknown IRI")
        iri, expanded = expand(text, self.prefixes)
        if expanded:
            if iri in self.records:
                return [iri], "prefixed name"
            return ([iri], "external prefixed name") if external else ([], "unknown prefixed name")
        if self.exact.get(text):
            return sorted(self.exact[text]), "exact label"
        key = normalize(text)
        if key and self.normalized.get(key):
            return sorted(self.normalized[key]), "normalized label"
        return [], "unresolvable"

    def definitions(self, iri):
        return [item["value"] for item in self.records[iri]["definitions"] if item.get("language") in (None, "en")]


def definition_matches(text, definition):
    claim, gold = normalize(text), normalize(definition)
    return bool(claim) and (claim == gold or (claim in gold and len(claim.split()) >= MIN_CONTAINED_WORDS))


def check_claim(claim, snapshot, entity_iris, answer):
    """Support decision for one claim; never consults anything but the reduced snapshot."""
    subjects, subject_how = snapshot.resolve(claim["subject"])
    result = {**claim, "subject_iris": subjects, "subject_resolution": subject_how,
              "object_iris": [], "object_resolution": None, "supported": False}
    if not subjects:
        return {**result, "reason": f"subject {subject_how}"}
    if not entity_iris:
        return {**result, "reason": "the question's entity is not in the reduced snapshot"}
    about = sorted(set(subjects) & set(entity_iris))
    if not about:
        return {**result, "reason": "subject is not the entity the question asks about"}
    subject = about[0]
    record = snapshot.records[subject]
    predicate = claim["predicate"]
    if predicate == "subClassOf":
        objects, how = snapshot.resolve(claim["object"], external=True)
        if not objects:
            # An external parent has no registry record: match the claim against the
            # subject's asserted parents by label or local name.
            wanted = normalize(claim["object"])
            objects = [parent for parent in record["parents"] if wanted and wanted in (
                normalize(local_name(parent)), normalize((snapshot.records.get(parent) or {}).get("label") or ""))]
            how = "asserted parent label or local name" if objects else how
        result.update(object_iris=objects, object_resolution=how)
        asserted = sorted(set(objects) & set(record["parents"]))
        if asserted:
            return {**result, "supported": True, "witness": [subject, "rdfs:subClassOf", asserted[0]],
                    "reason": "asserted subClassOf triple"}
        return {**result, "reason": f"object {how}" if not objects else "no asserted subClassOf triple"}
    if predicate == "definition":
        for definition in snapshot.definitions(subject):
            if definition_matches(claim["object"], definition) or definition_matches(answer, definition):
                return {**result, "supported": True, "witness": [subject, "definition", definition],
                        "reason": "definition literal matches"}
        return {**result, "reason": "no matching definition literal"}
    if predicate == "isClass":
        if "class" in record["kinds"]:
            return {**result, "supported": True, "witness": [subject, "rdf:type", "Class"],
                    "reason": "declared as a class"}
        return {**result, "reason": "not declared as a class"}
    return {**result, "reason": "predicate not checkable"}


class ClaimCheck:
    name = "text_rag+claim_check"

    def __init__(self, client, forbidden=()):
        self.client, self.forbidden = client, tuple(forbidden)
        self.snapshots = {}
        self.info = {"system": self.name, "extraction_model": client.model if client else None,
                     "extraction_prompt": EXTRACTION_PROMPT, "schema": CLAIM_SCHEMA,
                     "labels": "FULL all claims supported, PARTIAL some, NONE none or no claims (-> abstention)"}

    def snapshot(self, registry):
        key = str(registry)
        if key not in self.snapshots:
            self.snapshots[key] = Snapshot(registry, self.forbidden)
        return self.snapshots[key]

    def extract(self, question, output):
        context = (output.get("retrieved_context") or {}).get("text") or "(none)"
        messages = [{"role": "system", "content": EXTRACTION_PROMPT},
                    {"role": "user", "content": f"Question: {question}\n\nAnswer: {output['answer']}\n\n"
                                                f"Ontology excerpts:\n{context}"}]
        call, content, error = self.client.request(messages, CLAIM_SCHEMA)
        claims = []
        if not error:
            try:
                data = json.loads(content)
                claims = [item for item in data.get("claims", []) if isinstance(item, dict)
                          and all(isinstance(item.get(key), str) for key in ("subject", "predicate", "object"))]
            except (TypeError, ValueError, AttributeError) as failure:
                error = f"invalid JSON: {failure}"
        return claims, {**call, "content": content, "error": error}

    def recheck(self, record, registry, question):
        """Re-apply the deterministic checks to the claims already extracted and logged in a
        claim-check record; no model call."""
        original = {key: value for key, value in record.items() if key not in (
            "system", "source_system", "verification") and not key.startswith("original_")}
        # Verified (not passed-through) answers had the abstention flag off by construction.
        original.update(system=record["source_system"], answer=record["original_answer"],
                        abstained=record["original_abstained"], claimed_supported=record["original_claimed_supported"],
                        abstained_flag=record.get("original_abstained_flag", False),
                        abstained_text=record.get("original_abstained_text", record["original_abstained"]),
                        cited_iris=record.get("original_cited_iris", record["cited_iris"]))
        if record["verification"]["label"] == "ABSTAINED":
            return verified_output(original, self.name, "ABSTAINED", record["verification"] | {"label": "ABSTAINED"})
        snapshot = self.snapshot(registry)
        label = question_label(question)
        entity_iris, entity_how = snapshot.resolve(label) if label else ([], "no quoted label in the question")
        claims = [{key: claim[key] for key in ("subject", "predicate", "object")}
                  for claim in record["verification"]["claims"]]
        checked = [check_claim(claim, snapshot, entity_iris, original["answer"]) for claim in claims]
        verdict = label_from(sum(claim["supported"] for claim in checked), len(checked))
        return verified_output(original, self.name, verdict, {
            "registry": snapshot.registry,
            "question_entity": {"label": label, "iris": entity_iris, "resolution": entity_how},
            "claims": checked,
            "reason": "no claims extracted" if not checked else
                      f"{sum(c['supported'] for c in checked)}/{len(checked)} claims supported",
            "extraction_call": record["verification"]["extraction_call"],
            "rechecked": True,
        })

    def verify(self, output, registry, question):
        """`question` is the question text; `registry` the reduced registry of its own snapshot."""
        if is_abstention(output):
            return verified_output(output, self.name, "ABSTAINED", {"reason": "original answer is an abstention"})
        if self.client.model != output["model"]:
            raise ValueError(f"Claims must be extracted by the answering model {output['model']}, not {self.client.model}")
        snapshot = self.snapshot(registry)
        label = question_label(question)
        entity_iris, entity_how = snapshot.resolve(label) if label else ([], "no quoted label in the question")
        claims, call = self.extract(question, output)
        checked = [check_claim(claim, snapshot, entity_iris, output["answer"]) for claim in claims]
        verdict = label_from(sum(claim["supported"] for claim in checked), len(checked))
        return verified_output(output, self.name, verdict, {
            "registry": snapshot.registry,
            "question_entity": {"label": label, "iris": entity_iris, "resolution": entity_how},
            "claims": checked,
            "reason": "no claims extracted" if not checked else
                      f"{sum(c['supported'] for c in checked)}/{len(checked)} claims supported",
            "extraction_call": call,
        })
