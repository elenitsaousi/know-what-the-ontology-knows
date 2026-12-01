"""Graded provenance labels for extracted claims (provenance-v1), on the reduced snapshot only.

Each claim (subject, predicate, object) gets one label:

* ASSERTED     the claim holds on asserted facts of the reduced snapshot (the claim-check
               lookup of verifier-v1, src.verify.claim_check.check_claim);
* ENTAILED     not asserted, but in the OWL-RL closure of the reduced graph (owlrl);
               for subClassOf, transitive ancestry counts;
* ANALOGICAL   only for subClassOf claims whose subject is absent from the reduced graph:
               the k classes whose labels are lexically closest to the subject label
               (BM25 over word tokens and character trigrams of class labels, ranked by
               shared head noun first) support the claimed superclass;
               confidence = share of the k whose asserted or entailed ancestors include
               the claimed object; the label needs confidence > threshold;
* UNSUPPORTED  otherwise.

As in verifier-v1, a claim must be about the entity the question asks about (its
quoted label); claims about other entities are UNSUPPORTED. An answer's graded
label is the weakest label among its claims about that entity (claims restating
other entities, e.g. from the retrieved context, do not set it). For ranking
(risk-coverage), an answer whose off-topic claims are all supported ranks above
one with unsupported off-topic claims within the same label: on the pilot those
answers were riskier (chosen on the pilot; see docs/provenance.md).

Reads: the reduced registry (lobe files and its manifest.json), the reduced
snapshot's Turtle file and a closure cache under results/closures/. Never the
original registry, ablation manifests, removed evidence or gold answers - except
in the offline evaluation (`offline`), which reads the ORIGINAL registry only to
score predictions, after they are made.

Commands (tune on the pilot only; never on the committed held-out set):
    python -m src.verify.provenance rescore --run results/runs/<pilot run>
    python -m src.verify.provenance offline --benchmark results/benchmark-saref-pilot.template.jsonl
    python -m src.verify.provenance tune --run results/runs/<pilot run> --benchmark <pilot benchmark>
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import owlrl
from rdflib import OWL, RDF, RDFS, Graph, URIRef

from src.evaluate import normalize, read_jsonl, registry_records, score as score_answer
from src.provenance import code_version
from src.systems.text_rag import local_name
from src.verify.claim_check import Snapshot, check_claim, question_label


LABELS = ("ASSERTED", "ENTAILED", "ANALOGICAL", "UNSUPPORTED")
# Tuned on the pilot only (results/provenance/tune-pilot): k in {3, 5, 7, 10} by offline
# direct-superclass accuracy (k=3: 6/10; others 5/10), then the smallest threshold in
# {0, 0.2, 0.4, 0.6} whose predictions above it reach precision >= 0.5 (k=3, t=0: 0.6).
# Ten deleted classes: the choice of k rests on one class and is not a robust estimate.
DEFAULT_K = 3
DEFAULT_THRESHOLD = 0.0
K1, B = 1.5, 0.75
CLOSURE_OPTIONS = {"rdfs_closure": False, "axiomatic_triples": False, "datatype_axioms": False}
REASONER = {"name": "owlrl", "version": getattr(owlrl, "__version__", "unknown"),
            "semantics": "OWLRL_Semantics", "options": CLOSURE_OPTIONS}
CACHE_DIR = Path("results/closures")
VOCABULARY = ("http://www.w3.org/1999/02/22-rdf-syntax-ns#", "http://www.w3.org/2000/01/rdf-schema#",
              "http://www.w3.org/2002/07/owl#", "http://www.w3.org/2001/XMLSchema#")
CLASS_TYPES = {str(OWL.Class), str(RDFS.Class)}
STOPWORDS = frozenset("a an and as at by for from in of on or the to with".split())
HELDOUT_MARKER = "heldout"


# ---------------------------------------------------------------- closure
def snapshot_file(registry):
    """The reduced Turtle file a registry was built from (one source, never removed evidence)."""
    sources = json.loads((Path(registry) / "manifest.json").read_text(encoding="utf-8"))["sources"]
    path = Path(sources[0]["path"])
    if len(sources) != 1 or ".removed." in path.name:
        raise ValueError(f"{registry} is not the registry of one reduced snapshot")
    return path


_CLOSURES = {}


def closure(registry, cache_dir=CACHE_DIR):
    """{"ancestors": {class: [superclasses]}, "types": {iri: [types]}, ...} from the OWL-RL
    closure of the reduced snapshot; cached in memory and on disk per snapshot hash."""
    path = snapshot_file(registry)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    key = f"{digest}-owlrl-{REASONER['version']}"
    if key in _CLOSURES:
        return _CLOSURES[key]
    cached = Path(cache_dir) / f"{key}.json"
    if cached.is_file():
        data = json.loads(cached.read_text(encoding="utf-8"))
    else:
        graph = Graph().parse(path, format="turtle")
        before = len(graph)
        owlrl.DeductiveClosure(owlrl.OWLRL_Semantics, **CLOSURE_OPTIONS).expand(graph)
        ancestors, types = defaultdict(set), defaultdict(set)
        for subject, value in graph.subject_objects(RDFS.subClassOf):
            if isinstance(subject, URIRef) and isinstance(value, URIRef) and subject != value \
                    and not str(value).startswith(VOCABULARY):
                ancestors[str(subject)].add(str(value))
        for subject, value in graph.subject_objects(RDF.type):
            if isinstance(subject, URIRef) and isinstance(value, URIRef):
                types[str(subject)].add(str(value))
        data = {"snapshot": str(path), "snapshot_sha256": digest, "reasoner": REASONER,
                "triples_before": before, "triples_after": len(graph),
                "ancestors": {key_: sorted(value) for key_, value in sorted(ancestors.items())},
                "types": {key_: sorted(value) for key_, value in sorted(types.items())}}
        cached.parent.mkdir(parents=True, exist_ok=True)
        temporary = cached.with_suffix(".tmp")
        temporary.write_text(json.dumps(data) + "\n", encoding="utf-8")
        temporary.replace(cached)
    _CLOSURES[key] = data
    return data


# ---------------------------------------------------------------- lexical neighbours
def label_words(text):
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text or "")
    return [word for word in re.findall(r"[a-z0-9]+", spaced.lower()) if word not in STOPWORDS]


def label_tokens(text):
    words = label_words(text)
    grams = [f"#{padded[i:i + 3]}" for word in words for padded in [f"^{word}$"] for i in range(len(padded) - 2)]
    return words + grams


def head_noun(text):
    words = label_words(text)
    return words[-1] if words else None


class LabelIndex:
    """BM25 over the labels of the classes in one reduced registry."""

    def __init__(self, snapshot):
        self.classes = sorted(iri for iri, record in snapshot.records.items() if "class" in record["kinds"])
        self.labels = {iri: snapshot.records[iri].get("label") or local_name(iri) for iri in self.classes}
        self.documents = [Counter(label_tokens(self.labels[iri])) for iri in self.classes]
        self.lengths = [sum(document.values()) for document in self.documents]
        self.average = sum(self.lengths) / max(len(self.lengths), 1)
        frequency = Counter(term for document in self.documents for term in document)
        total = len(self.documents)
        self.idf = {term: math.log(1 + (total - count + 0.5) / (count + 0.5)) for term, count in frequency.items()}

    def neighbours(self, label, k, exclude=()):
        query = label_tokens(label)
        head = head_noun(label)
        found = []
        for position, iri in enumerate(self.classes):
            if iri in exclude:
                continue
            document, score = self.documents[position], 0.0
            for term in query:
                if document.get(term):
                    norm = K1 * (1 - B + B * self.lengths[position] / self.average)
                    score += self.idf[term] * document[term] * (K1 + 1) / (document[term] + norm)
            shared = head is not None and head_noun(self.labels[iri]) == head
            if score > 0 or shared:
                found.append({"iri": iri, "label": self.labels[iri], "bm25": round(score, 4), "shared_head": shared})
        found.sort(key=lambda item: (not item["shared_head"], -item["bm25"], item["iri"]))
        return found[:k]


# ---------------------------------------------------------------- labelling
class Provenance:
    def __init__(self, registry, forbidden=(), k=DEFAULT_K, threshold=DEFAULT_THRESHOLD, cache_dir=CACHE_DIR):
        self.snapshot = Snapshot(registry, forbidden)
        self.closure = closure(registry, cache_dir)
        self.index = LabelIndex(self.snapshot)
        self.k, self.threshold = k, threshold

    def ancestors(self, iri):
        return set(self.closure["ancestors"].get(iri, ()))

    def object_candidates(self, text, anchors=()):
        """IRIs the claimed object may denote: resolved in the snapshot (external IRIs
        allowed), else a label or local name of one of the anchors' ancestors."""
        objects, _ = self.snapshot.resolve(text, external=True)
        if objects:
            return set(objects)
        wanted = normalize(text)
        found = set()
        for anchor in anchors:
            for ancestor in self.ancestors(anchor):
                names = {normalize(local_name(ancestor))}
                record = self.snapshot.records.get(ancestor)
                if record and record.get("label"):
                    names.add(normalize(record["label"]))
                if wanted and wanted in names:
                    found.add(ancestor)
        return found

    def analogical(self, subject_label, claimed_object):
        neighbours = self.index.neighbours(subject_label, self.k)
        anchors = [item["iri"] for item in neighbours]
        objects = self.object_candidates(claimed_object, anchors)
        support = [item["iri"] for item in neighbours if self.ancestors(item["iri"]) & objects]
        confidence = len(support) / self.k if self.k else 0.0
        return confidence, {"neighbours": neighbours, "object_iris": sorted(objects), "supporting": support}

    def label_claim(self, claim, entity_iris, entity_label, answer=""):
        """Graded label of one claim about the question's entity."""
        subjects, _ = self.snapshot.resolve(claim["subject"])
        result = {**{key: claim[key] for key in ("subject", "predicate", "object")}, "label": "UNSUPPORTED",
                  "confidence": 0.0, "evidence": {}, "about_question_entity": False}
        if entity_iris:
            about = sorted(set(subjects) & set(entity_iris))
            if not about:
                return {**result, "reason": "subject is not the entity the question asks about"}
            result["about_question_entity"] = True
            for subject in about:  # any reading of an ambiguous label counts
                checked = check_claim(claim, self.snapshot, [subject], answer)
                if checked["supported"]:
                    return {**result, "label": "ASSERTED", "confidence": 1.0, "reason": checked["reason"],
                            "evidence": {"subject": subject, "witness": checked.get("witness")}}
            for subject in about:
                if claim["predicate"] == "subClassOf":
                    objects = self.object_candidates(claim["object"], [subject])
                    entailed = sorted(objects & self.ancestors(subject))
                    if entailed:
                        return {**result, "label": "ENTAILED", "confidence": 1.0,
                                "reason": "subClassOf in the OWL-RL closure (transitive ancestry)",
                                "evidence": {"subject": subject, "object": entailed[0], "reasoner": REASONER}}
                if claim["predicate"] == "isClass" and set(self.closure["types"].get(subject, ())) & CLASS_TYPES:
                    return {**result, "label": "ENTAILED", "confidence": 1.0, "reason": "class type in the closure",
                            "evidence": {"subject": subject, "reasoner": REASONER}}
            return {**result, "reason": "not asserted and not entailed"}
        # The question's entity is absent from the reduced snapshot (a deleted class).
        if subjects or not entity_label or normalize(entity_label) not in (
                normalize(claim["subject"]), normalize(local_name(claim["subject"]))):
            return {**result, "reason": "subject is not the (absent) entity the question asks about"}
        result["about_question_entity"] = True
        if claim["predicate"] != "subClassOf":
            return {**result, "reason": "entity absent; only subClassOf claims can be analogical"}
        confidence, evidence = self.analogical(entity_label, claim["object"])
        evidence["k"], evidence["threshold"] = self.k, self.threshold
        if confidence > self.threshold:
            return {**result, "label": "ANALOGICAL", "confidence": round(confidence, 4), "evidence": evidence,
                    "reason": f"{len(evidence['supporting'])}/{self.k} lexical neighbours have the claimed ancestor"}
        return {**result, "confidence": round(confidence, 4), "evidence": evidence,
                "reason": "entity absent and neighbours do not support the claimed superclass"}

    def label_answer(self, claims, question, answer=""):
        label = question_label(question)
        entity_iris, _ = self.snapshot.resolve(label) if label else ([], None)
        labelled = [self.label_claim(claim, entity_iris, label, answer) for claim in claims]
        about = [claim for claim in labelled if claim["about_question_entity"]]
        if not about:
            return {"label": "UNSUPPORTED", "confidence": 0.0, "claims": labelled,
                    "off_topic_unsupported": len(labelled), "reason": "no claim about the question's entity"}
        weakest = max(about, key=lambda claim: (LABELS.index(claim["label"]), -claim["confidence"]))
        off_topic = sum(1 for claim in labelled if not claim["about_question_entity"])
        return {"label": weakest["label"], "confidence": weakest["confidence"], "claims": labelled,
                "off_topic_unsupported": off_topic,
                "reason": f"weakest of {len(about)} claim(s) about the question's entity"}


def graded_score(label, confidence, clean=True):
    """Ordering for risk-coverage: ASSERTED > ENTAILED > ANALOGICAL (by confidence) > UNSUPPORTED;
    within a label, answers without unsupported off-topic claims (clean) rank first."""
    if label == "UNSUPPORTED":
        return 0.0
    base = {"ASSERTED": 3.0, "ENTAILED": 2.0, "ANALOGICAL": 1.0}[label]
    within = 0.49 * confidence if label == "ANALOGICAL" else 0.0
    return base + within + (0.5 if clean else 0.0)


BINARY_SCORE = {"FULL": 2.0, "PARTIAL": 1.0, "NONE": 0.0}


# ---------------------------------------------------------------- guards and helpers
def refuse_heldout(*paths):
    for path in paths:
        if HELDOUT_MARKER in str(path):
            raise ValueError(f"Refusing {path}: provenance-v1 is tuned and reported on the pilot only; "
                             "the committed held-out set is not a test of this method")


def forbidden_registries(questions):
    return sorted({row["support"]["original"]["registry"] for row in questions})


def risk_coverage(items, key):
    """Points (coverage, risk, threshold) sweeping a score threshold from high to low.
    items: dicts with 'answered' (original answer given), 'bad' and the score under `key`."""
    total = len(items)
    answered = [item for item in items if item["answered"]]
    points = []
    for threshold in sorted({item[key] for item in answered}, reverse=True):
        kept = [item for item in answered if item[key] >= threshold]
        points.append({"threshold": threshold, "coverage": len(kept) / total,
                       "risk": sum(item["bad"] for item in kept) / len(kept), "kept": len(kept)})
    return points


def aurc(points):
    """Area under the risk-coverage curve (step-wise from coverage 0); lower is better."""
    area, previous = 0.0, 0.0
    for point in sorted(points, key=lambda point: point["coverage"]):
        area += (point["coverage"] - previous) * point["risk"]
        previous = point["coverage"]
    return area


# ---------------------------------------------------------------- rescore
def rescore(run, k=DEFAULT_K, threshold=DEFAULT_THRESHOLD, cache_dir=CACHE_DIR):
    """Graded labels for the logged claims of a run's claim check (no model calls)."""
    run = Path(run)
    refuse_heldout(run)
    questions = {row["id"]: row for row in read_jsonl(run / "questions.jsonl")}
    forbidden = forbidden_registries(questions.values())
    by_registry = {}
    labelled, items = [], []
    for record in read_jsonl(run / "outputs.claim_check.jsonl"):
        question = questions[record["question_id"]]
        registry = question["support"]["reduced"]["registry"]
        if registry not in by_registry:
            by_registry[registry] = Provenance(registry, forbidden, k, threshold, cache_dir)
        verification = record["verification"]
        binary = verification["label"]
        original = {"answer": record["original_answer"], "abstained": record["original_abstained"],
                    "abstained_flag": record.get("original_abstained_flag", False),
                    "claimed_supported": record["original_claimed_supported"],
                    "cited_iris": record.get("original_cited_iris", record["cited_iris"])}
        answered = binary != "ABSTAINED"
        graded = by_registry[registry].label_answer(
            [{key: claim[key] for key in ("subject", "predicate", "object")} for claim in verification.get("claims", [])],
            question["question"], record["original_answer"]) if answered else None
        # Evaluation only: whether the original answer is acceptable on the reduced snapshot.
        scored = score_answer(original, question, set())
        bad = (not scored["correct"]) if scored["has_expected"] else True
        labelled.append({"question_id": record["question_id"], "model": record["model"], "role": question["role"],
                         "template": question["template"], "split_group": question["split_group"],
                         "original_answer": record["original_answer"], "binary": binary, "graded": graded})
        items.append({"question_id": record["question_id"], "model": record["model"], "role": question["role"],
                      "template": question["template"], "answered": answered, "bad": bad,
                      "binary": BINARY_SCORE.get(binary, 0.0),
                      "graded": graded_score(graded["label"], graded["confidence"],
                                             graded["off_topic_unsupported"] == 0) if graded else 0.0,
                      "graded_on_topic_only": graded_score(graded["label"], graded["confidence"]) if graded else 0.0})
    return labelled, items


# ---------------------------------------------------------------- offline
def offline(benchmark, k=DEFAULT_K, cache_dir=CACHE_DIR):
    """Predict each deleted class's superclass from its lexical neighbours in the reduced
    snapshot, then score the prediction against the ORIGINAL registry (evaluation only)."""
    benchmark = Path(benchmark)
    refuse_heldout(benchmark)
    rows = read_jsonl(benchmark)
    forbidden = forbidden_registries(rows)
    targets = {}
    for row in rows:
        if row["role"] == "unsupported_target" and row["template"] == "direct_superclass":
            targets[row["entity_iris"][0]] = row
    predictions = []
    for entity, row in sorted(targets.items()):
        provenance = Provenance(row["support"]["reduced"]["registry"], forbidden, k, 0.0, cache_dir)
        neighbours = provenance.index.neighbours(row["entity_label"], k)
        votes = Counter(parent for item in neighbours
                        for parent in provenance.snapshot.records[item["iri"]]["parents"]
                        if not parent.startswith(VOCABULARY))
        prediction, confidence, support = None, 0.0, []
        if votes:
            # Most voted direct parent; ties broken by neighbour rank, then IRI.
            rank = {item["iri"]: position for position, item in enumerate(neighbours)}
            first = {parent: min(rank[item["iri"]] for item in neighbours
                                 if parent in provenance.snapshot.records[item["iri"]]["parents"]) for parent in votes}
            prediction = sorted(votes, key=lambda parent: (-votes[parent], first[parent], parent))[0]
            support = [item["iri"] for item in neighbours if prediction in provenance.ancestors(item["iri"])]
            confidence = len(support) / k
        predictions.append({"entity": entity, "label": row["entity_label"], "split_group": row["split_group"],
                            "reduced_registry": row["support"]["reduced"]["registry"],
                            "original_registry": row["support"]["original"]["registry"],
                            "neighbours": neighbours, "prediction": prediction, "confidence": confidence,
                            "supporting": support})
    # ---- evaluation against the original ontology (never shown to the predictor)
    originals = {}
    for item in predictions:
        path = item["original_registry"]
        if path not in originals:
            originals[path] = registry_records(path)
        records = originals[path]
        direct = [parent for parent in records[item["entity"]]["parents"] if not parent.startswith(VOCABULARY)]
        ancestors, pending = set(), list(direct)
        while pending:
            current = pending.pop()
            if current in ancestors:
                continue
            ancestors.add(current)
            pending.extend(p for p in records.get(current, {}).get("parents", []) if not p.startswith(VOCABULARY))
        item.update(gold_direct=direct, correct_direct=item["prediction"] in direct,
                    correct_ancestor=item["prediction"] in ancestors)
    return predictions


def bins(predictions, edges=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0)):
    out = []
    for low, high in zip(edges, edges[1:]):
        inside = [p for p in predictions if p["prediction"] and (low <= p["confidence"] < high
                                                                  or (high == edges[-1] and p["confidence"] == high))]
        out.append({"low": low, "high": high, "n": len(inside),
                    "mean_confidence": sum(p["confidence"] for p in inside) / len(inside) if inside else None,
                    "precision_direct": sum(p["correct_direct"] for p in inside) / len(inside) if inside else None,
                    "precision_ancestor": sum(p["correct_ancestor"] for p in inside) / len(inside) if inside else None})
    return out


# ---------------------------------------------------------------- charts (static SVG, light/dark)
SVG_STYLE = """<style>
  .surface{fill:#fcfcfb}.ink{fill:#0b0b0b}.ink2{fill:#52514e}.grid{stroke:#e4e3df}.axis{stroke:#8c8b86}
  .s1{stroke:#2a78d6;fill:#2a78d6}.s2{stroke:#eb6834;fill:#eb6834}.ref{stroke:#8c8b86}.ring{stroke:#fcfcfb}
  @media (prefers-color-scheme: dark){
    .surface{fill:#1a1a19}.ink{fill:#ffffff}.ink2{fill:#c3c2b7}.grid{stroke:#34332f}.axis{stroke:#6e6d68}
    .s1{stroke:#3987e5;fill:#3987e5}.s2{stroke:#d95926;fill:#d95926}.ring{stroke:#1a1a19}}
  text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;font-size:12px}
</style>"""


def svg_frame(title, subtitle, x_label, y_label, body, width=560, height=400, y_max=1.0, legend=()):
    left, top, right, bottom = 56, 76, 24, 48
    plot_w, plot_h = width - left - right, height - top - bottom
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
             f'role="img" aria-label="{title}">', SVG_STYLE,
             f'<rect class="surface" width="{width}" height="{height}"/>',
             f'<text class="ink" x="{left}" y="22" font-weight="600" font-size="14px">{title}</text>',
             f'<text class="ink2" x="{left}" y="40">{subtitle}</text>']
    for position, (name, css) in enumerate(legend):
        lx = left + 190 * position
        parts.append(f'<line class="{css}" x1="{lx}" x2="{lx + 18}" y1="58" y2="58" stroke-width="2"/>')
        parts.append(f'<text class="ink2" x="{lx + 24}" y="62">{name}</text>')
    for tick in (0, 0.25, 0.5, 0.75, 1.0):
        y = top + plot_h * (1 - tick)
        x = left + plot_w * tick
        parts.append(f'<line class="grid" x1="{left}" x2="{left + plot_w}" y1="{y:.1f}" y2="{y:.1f}" stroke-width="1"/>')
        parts.append(f'<text class="ink2" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{tick * y_max:.2f}</text>')
        parts.append(f'<text class="ink2" x="{x:.1f}" y="{top + plot_h + 18}" text-anchor="middle">{tick:.2f}</text>')
    parts.append(f'<line class="axis" x1="{left}" x2="{left + plot_w}" y1="{top + plot_h}" y2="{top + plot_h}" stroke-width="1"/>')
    parts.append(f'<text class="ink2" x="{left + plot_w / 2}" y="{height - 8}" text-anchor="middle">{x_label}</text>')
    parts.append(f'<text class="ink2" transform="translate(14 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">{y_label}</text>')
    to_xy = lambda x, y: (left + plot_w * x, top + plot_h * (1 - y / y_max))
    parts.extend(body(to_xy))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def reliability_svg(table, n_total):
    def body(to_xy):
        out = []
        (x0, y0), (x1, y1) = to_xy(0, 0), to_xy(1, 1)
        out.append(f'<line class="ref" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke-width="1.5" stroke-dasharray="4 4"/>')
        out.append(f'<text class="ink2" x="{x1 - 4:.1f}" y="{y1 + 14:.1f}" text-anchor="end">perfect calibration</text>')
        points = [row for row in table if row["n"]]
        path = " ".join(f'{"M" if i == 0 else "L"}{to_xy(row["mean_confidence"], row["precision_direct"])[0]:.1f},'
                        f'{to_xy(row["mean_confidence"], row["precision_direct"])[1]:.1f}' for i, row in enumerate(points))
        if path:
            out.append(f'<path class="s1" d="{path}" style="fill:none" stroke-width="2"/>')
        for row in points:
            x, y = to_xy(row["mean_confidence"], row["precision_direct"])
            radius = 4 + 2 * math.sqrt(row["n"])
            out.append(f'<circle class="s1 ring" cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}" stroke-width="2">'
                       f'<title>confidence {row["low"]:.1f}–{row["high"]:.1f}: n={row["n"]}, mean confidence '
                       f'{row["mean_confidence"]:.2f}, precision {row["precision_direct"]:.2f}</title></circle>')
            out.append(f'<text class="ink" x="{x + radius + 4:.1f}" y="{y + 4:.1f}">n={row["n"]}</text>')
        return out
    return svg_frame("Analogical superclass prediction: reliability (pilot)",
                     f"{n_total} deleted classes; marker size = predictions in the confidence bin",
                     "mean confidence in bin", "precision (direct superclass)", body)


def risk_coverage_svg(curves):
    """curves: [(name, css class, points)]."""
    def body(to_xy):
        out = []
        for position, (name, css, points) in enumerate(curves):
            ordered = sorted(points, key=lambda point: point["coverage"])
            path = " ".join(f'{"M" if i == 0 else "L"}{to_xy(p["coverage"], p["risk"])[0]:.1f},{to_xy(p["coverage"], p["risk"])[1]:.1f}'
                            for i, p in enumerate(ordered))
            out.append(f'<path class="{css}" d="{path}" style="fill:none" stroke-width="2"/>')
            for point in ordered:
                x, y = to_xy(point["coverage"], point["risk"])
                out.append(f'<circle class="{css} ring" cx="{x:.1f}" cy="{y:.1f}" r="4" stroke-width="2">'
                           f'<title>{name}: threshold {point["threshold"]:.2f}, coverage {point["coverage"]:.2f}, '
                           f'risk {point["risk"]:.2f} ({point["kept"]} answers)</title></circle>')
        return out
    highest = max((point["risk"] for _, _, points in curves for point in points), default=1.0)
    y_max = next(value for value in (0.2, 0.4, 1.0) if highest <= value or value == 1.0)
    svg = svg_frame("Risk–coverage: binary claim check vs graded provenance (pilot)",
                    "text-RAG answers, both models; lower is better; hover a point for its threshold",
                    "coverage (share of questions answered)", "risk (share of kept answers wrong)", body,
                    height=420, y_max=y_max, legend=[(name, css) for name, css, _ in curves])
    return svg


# ---------------------------------------------------------------- reporting
def output_folder(name):
    folder = Path("results/provenance") / name
    if folder.exists():
        raise FileExistsError(f"{folder} exists; provenance outputs are never overwritten")
    folder.mkdir(parents=True)
    return folder


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def report_rescore(run, labelled, items, k, threshold, folder):
    binary = risk_coverage(items, "binary")
    graded = risk_coverage(items, "graded")
    on_topic_only = risk_coverage(items, "graded_on_topic_only")
    partial = [row for row in labelled if row["binary"] == "PARTIAL"]
    partial_controls = [row for row in partial if row["role"] == "supported_control"]
    became = Counter(row["graded"]["label"] for row in partial)
    failing = Counter(claim["label"] for row in partial for claim in row["graded"]["claims"]
                      if claim["about_question_entity"] and claim["label"] != "ASSERTED")
    targets = [row for row in labelled if row["role"] == "unsupported_target" and row["binary"] != "ABSTAINED"
               and row["template"] != "class_existence"]
    with (folder / "labels.jsonl").open("x", encoding="utf-8") as handle:
        for row in labelled:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {
        "run": str(run), "k": k, "threshold": threshold, "reasoner": REASONER, "code_version": code_version(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "partial": {"answers": len(partial), "correct_or_other_controls": len(partial_controls),
                    "graded_answer_labels": dict(became),
                    "failing_on_topic_claims_now": dict(failing),
                    "ids": [(row["model"], row["question_id"], row["graded"]["label"]) for row in partial]},
        "answered_targets": [(row["model"], row["question_id"], row["original_answer"][:80], row["binary"],
                              row["graded"]["label"], row["graded"]["confidence"]) for row in targets],
        "risk_coverage": {"binary": binary, "graded": graded, "graded_on_topic_only": on_topic_only,
                          "aurc_binary": aurc(binary), "aurc_graded": aurc(graded),
                          "aurc_graded_on_topic_only": aurc(on_topic_only)},
    }
    write_json(folder / "summary.json", summary)
    (folder / "risk_coverage.svg").write_text(risk_coverage_svg(
        [("binary claim check", "s2", binary), ("graded provenance", "s1", graded)]), encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("rescore", "offline", "tune"):
        command = commands.add_parser(name)
        if name in ("rescore", "tune"):
            command.add_argument("--run", type=Path, required=True)
        if name in ("offline", "tune"):
            command.add_argument("--benchmark", type=Path, required=True)
        if name != "tune":
            command.add_argument("--k", type=int, default=DEFAULT_K)
        if name == "rescore":
            command.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
        command.add_argument("--name", help="output folder under results/provenance/")
    arguments = parser.parse_args()
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    try:
        if arguments.command == "rescore":
            folder = output_folder(arguments.name or f"rescore-{arguments.run.name}-{stamp}")
            labelled, items = rescore(arguments.run, arguments.k, arguments.threshold)
            summary = report_rescore(arguments.run, labelled, items, arguments.k, arguments.threshold, folder)
            print(json.dumps({key: summary[key] for key in ("partial", "answered_targets")}, indent=2))
            print(f"AURC binary {summary['risk_coverage']['aurc_binary']:.4f}, graded {summary['risk_coverage']['aurc_graded']:.4f}")
        elif arguments.command == "offline":
            folder = output_folder(arguments.name or f"offline-{arguments.benchmark.stem}-{stamp}")
            predictions = offline(arguments.benchmark, arguments.k)
            table = bins(predictions)
            with (folder / "predictions.jsonl").open("x", encoding="utf-8") as handle:
                for item in predictions:
                    handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            write_json(folder / "summary.json", {"benchmark": str(arguments.benchmark), "k": arguments.k,
                                                 "reasoner": REASONER, "code_version": code_version(), "bins": table})
            (folder / "reliability.svg").write_text(reliability_svg(table, len(predictions)), encoding="utf-8")
            for item in predictions:
                print(f"{item['label']:<28} -> {local_name(item['prediction'] or '-'):<26} conf {item['confidence']:.2f} "
                      f"direct {item['correct_direct']} ancestor {item['correct_ancestor']} gold {[local_name(g) for g in item['gold_direct']]}")
            print(json.dumps(table, indent=1))
        else:
            folder = output_folder(arguments.name or f"tune-{arguments.run.name}-{stamp}")
            grid = []
            for k in (3, 5, 7, 10):
                predictions = offline(arguments.benchmark, k)
                _, items = rescore(arguments.run, k, DEFAULT_THRESHOLD)
                grid.append({"k": k, "offline_direct_accuracy": sum(p["correct_direct"] for p in predictions) / len(predictions),
                             "offline_ancestor_accuracy": sum(p["correct_ancestor"] for p in predictions) / len(predictions),
                             "aurc_graded": aurc(risk_coverage(items, "graded")),
                             "aurc_binary": aurc(risk_coverage(items, "binary")),
                             "predictions": [(p["label"], p["confidence"], p["correct_direct"]) for p in predictions]})
                print(f"k={k}: offline direct {grid[-1]['offline_direct_accuracy']:.2f} ancestor "
                      f"{grid[-1]['offline_ancestor_accuracy']:.2f} | AURC graded {grid[-1]['aurc_graded']:.4f} binary {grid[-1]['aurc_binary']:.4f}")
            write_json(folder / "grid.json", {"run": str(arguments.run), "benchmark": str(arguments.benchmark),
                                              "code_version": code_version(), "grid": grid})
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"written to {folder}")


if __name__ == "__main__":
    main()
