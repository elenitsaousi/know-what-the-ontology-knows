"""Benchmark v2: the ablation benchmark across FIBO, SAREF and IOF. No LLM is called.

Orchestration only. Deletion and audit (src.ablate), root ranking (src.candidates),
registries (src.registry), questions (src.questions.build_questions: the three
heldout-v1 templates and its control ranking) and the hardness label (the frozen
provenance-v1 ANALOGICAL predictor, run through src.offline_eval.evaluate_root)
are reused unchanged. New here: IOF file-based ownership (src.iof), the selection
rules below and the entailment set.

Sources (docs/benchmark_v2_sources.json): SAREF core + extensions; FIBO production
release 20261001, one source per domain (FBC, SEC, DER, BE, IND, LOAN; each domain's
production files only, as offline-eval-v1 did for LOAN); IOF production release
(English literals retagged en-US -> en at load, see src.iof.retag_english).

Roots: subtree <= 10 classes, no collateral damage, no identifier or phrase residual
mentions, an English definition and a named direct superclass; no class of the
subtree in pilot or heldout-v1 (entities or split groups); at least one same-lobe sibling with a definition and a
named superclass (the control). Hard = the ANALOGICAL exact prediction is correct.

Per root: one target question per template about the root only, and one control
question per template from a same-lobe sibling (one sibling covering all three
templates when possible), as ranked by src.questions.rank_controls.

Entailment ("Is X a kind of Y?"): positives have Y an asserted ancestor of X at
distance >= 2 with no asserted X subClassOf Y; matched negatives (same X) have Y a
sibling of one of X's ancestors that is not an ancestor of X in the OWL-RL closure
of the original ontology (provenance-v1 closure, frozen options). Gold comes from
that closure. The system under test gets a single-file copy of the original source.

Commands (repository root; nothing is overwritten):
    python -m src.benchmark_v2 candidates --workers 6   # rank, filter, label every eligible root
    python -m src.benchmark_v2 select                   # choose roots -> docs/benchmark_v2_roots.json
    python -m src.benchmark_v2 build                    # snapshots, registries, questions, entailment, review export
    python -m src.benchmark_v2 check                    # sanity checks; exit 1 on any violation
    python -m src.benchmark_v2 report                   # counts and runtime estimate
"""

import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
import json
import logging
import math
from pathlib import Path
import random
import re
import sys

from rdflib import Graph, RDFS, URIRef

from src import iof, offline_eval
from src.ablate import ablate_graph, class_subtree, export_ablation, local_name
from src.candidates import FIELDS as CANDIDATE_FIELDS, rank_candidates
from src.evaluate import read_jsonl, registry_records
from src.offline_eval import named_parents
from src.ontology import load_ontology
from src.provenance import code_version
from src.questions import (ambiguous_labels, build_questions, check_provenance, count_rows, is_english,
                           load_registry, question_id, rank_controls, words)
from src.registry import export_registry
from src.verify.provenance import CLOSURE_OPTIONS, REASONER, closure


SEED = 0
MAX_SUBTREE = 10
ROOTS_PER_ONTOLOGY = 28
PILOT_ROOTS = {"SAREF": 4, "FIBO": 3, "IOF": 3}
PILOT_HARD = {"SAREF": 2, "FIBO": 2, "IOF": 1}  # odd pilots alternate the extra root: 5 hard / 5 easy overall
ENTAILMENT_PAIRS = {"SAREF": 25, "FIBO": 25, "IOF": 25}
PILOT_PAIRS = {"SAREF": 4, "FIBO": 3, "IOF": 3}
ONTOLOGIES = ("SAREF", "FIBO", "IOF")
TEMPLATES = ("class_existence", "definition", "direct_superclass")
SAMPLE_FRACTION = 0.15
SECONDS_PER_ANSWER = 8
MODELS, SYSTEMS, WORDINGS = 5, 3, 2

SOURCES = Path("docs/benchmark_v2_sources.json")
ROOTS = Path("docs/benchmark_v2_roots.json")
ENTAILMENT = Path("docs/benchmark_v2_entailment.json")
PRIOR = [Path("results/benchmark-saref-pilot.template.jsonl"), Path("results/benchmark-saref-heldout.template.jsonl")]
WORK = Path("results/benchmark_v2")
ABLATED = Path("data/ablated")
RESULTS = Path("results")
SPLITS = ("pilot", "heldout")


def benchmark_path(split):
    return RESULTS / f"benchmark-v2-{split}.template.jsonl"


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_json(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- sources
def load_sources(path=SOURCES):
    return json.loads(Path(path).read_text(encoding="utf-8"))["sources"]


def source_files(source):
    if source["ontology"] == "IOF":
        return iof.production_files(source["root"])
    return offline_eval.input_files(source)


def source_lobes(source):
    """Lobes whose classes may be roots or entailment classes; None = every owned lobe."""
    return {source["domain"]} if source["ontology"] == "FIBO" else None


def prepare(sources):
    """IOF file-based ownership for the frozen modules, and IOF loads that offline_eval can find."""
    logging.getLogger("rdflib").setLevel(logging.CRITICAL)
    for source in sources:
        if source["ontology"] == "IOF":
            files = source_files(source)
            iof.install(files, source["root"])
            loaded = load_ontology(files, "IOF")
            iof.retag_english(loaded.graph)
            offline_eval._LOADED[source["name"]] = loaded


def original_registry(source):
    return WORK / f"registry-{source['name']}"


def ensure_original_registry(source, log=print):
    directory = original_registry(source)
    loaded = offline_eval.loaded_for(source)
    if (directory / "manifest.json").is_file():
        recorded = sorted(item["sha256"] for item in json.loads((directory / "manifest.json").read_text())["sources"])
        if recorded != sorted(item["sha256"] for item in loaded.sources):
            raise ValueError(f"{directory} was not built from the current {source['name']} files")
        return directory
    log(f"  registry -> {directory}")
    export_registry(loaded, directory, fast=True)
    return directory


_RECORDS = {}


def records_for(source):
    if source["name"] not in _RECORDS:
        _RECORDS[source["name"]] = registry_records(original_registry(source))
    return _RECORDS[source["name"]]


def english_definitions(record):
    return [item for item in record.get("definitions", []) if is_english(item)]


def complete(record):
    """A class with all three question types: a class type, an English definition, a named superclass."""
    return "class" in record["kinds"] and bool(english_definitions(record)) and bool(named_parents(record))


def prior_sets():
    """Classes of pilot and heldout-v1 (entities and split groups) and their roots."""
    rows = [row for path in PRIOR for row in read_jsonl(path)]
    entities = {iri for row in rows for iri in [row["split_group"], *row["entity_iris"]]}
    return entities, {row["split_group"] for row in rows}


# ---------------------------------------------------------------- candidates + hardness
def same_lobe_siblings(records, root, subtree, excluded):
    parents = set(named_parents(records[root]))
    lobe = records[root]["lobe"]
    return sorted(iri for iri, record in records.items()
                  if iri not in subtree and iri not in excluded and record["lobe"] == lobe
                  and set(named_parents(record)) & parents and complete(record))


def label_candidate(job):
    """Eligibility and the ANALOGICAL hardness label of one candidate root (worker process)."""
    row, source, excluded = job
    root, ontology = row["root"], source["ontology"]
    entry = {"source": source["name"], "ontology": ontology, "lobe": row["lobe"], "root": root,
             "label": row["label"], "subtree_size": int(row["subtree_size"]),
             "residual_word": int(row["residual_word"]), "score": float(row["score"])}
    try:
        records = records_for(source)
        record = records.get(root)
        if record is None or not english_definitions(record):
            return {**entry, "eligible": False, "reason": "no English definition"}
        if not named_parents(record):
            return {**entry, "eligible": False, "reason": "no named direct superclass"}
        loaded = offline_eval.loaded_for(source)
        subtree = {str(item) for item in class_subtree(loaded.graph, root, ontology)}
        if subtree & excluded:
            return {**entry, "eligible": False, "reason": "subtree contains a pilot or heldout-v1 class"}
        _, _, audit = ablate_graph(loaded.graph, URIRef(root), ontology)
        dirty = set(audit["collateral"]["lost_predicates"])
        for mentions in audit["residual_textual_mentions"].values():
            dirty.update(item["subject"] for item in mentions)
        siblings = same_lobe_siblings(records, root, subtree, excluded | dirty)
        if not siblings:
            return {**entry, "eligible": False, "reason": "no complete same-lobe sibling for the controls"}
        item = {key: entry[key] for key in ("ontology", "lobe", "root", "label", "subtree_size")}
        scored = offline_eval.evaluate_root(item, {**source, "original_registry": str(original_registry(source))})
        return {**entry, "eligible": True, "reason": None, "subtree": sorted(subtree),
                "parents": named_parents(record), "siblings": siblings,
                "hard": bool(scored["analogical"]["correct_direct"]),
                "analogical": {key: scored["analogical"][key] for key in
                               ("prediction", "confidence", "correct_direct", "correct_ancestor")},
                "gold_direct": scored["gold_direct"]}
    except Exception as error:  # recorded, never silently dropped
        return {**entry, "eligible": False, "reason": f"error: {type(error).__name__}: {error}"}


def rank_source(source):
    """src.candidates ranking of one source, cached as CSV (worker process)."""
    path = WORK / f"candidates-{source['name']}.csv"
    if path.is_file():
        with path.open(newline="", encoding="utf-8") as handle:
            return source["name"], list(csv.DictReader(handle))
    rows = rank_candidates(offline_eval.loaded_for(source), MAX_SUBTREE, source_lobes(source))
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CANDIDATE_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)
    return source["name"], [{key: str(value) for key, value in row.items()} for row in rows]


def clean(row):
    return (int(row["subtree_size"]) <= MAX_SUBTREE and int(row["collateral_subjects"]) == 0
            and int(row["residual_identifier"]) == 0 and int(row["residual_phrase"]) == 0)


def candidates(workers, log=print):
    sources = load_sources()
    WORK.mkdir(parents=True, exist_ok=True)
    prepare(sources)
    for source in sources:
        ensure_original_registry(source, log)
    excluded, _ = prior_sets()
    labels_path = WORK / "labels.jsonl"
    done = {row["root"] for row in read_jsonl(labels_path)} if labels_path.is_file() else set()
    with ProcessPoolExecutor(max_workers=workers, initializer=prepare, initargs=(sources,)) as pool:
        ranked = {}
        for future in as_completed([pool.submit(rank_source, source) for source in sources]):
            name, rows = future.result()
            ranked[name] = rows
            log(f"  {name}: {len(rows)} ranked, {sum(clean(row) for row in rows)} clean")
        jobs = [(row, source, excluded) for source in sources for row in ranked[source["name"]]
                if clean(row) and row["root"] not in done]
        log(f"labelling {len(jobs)} clean candidates ({len(done)} already labelled)")
        with labels_path.open("a", encoding="utf-8") as out:
            futures = [pool.submit(label_candidate, job) for job in jobs]
            for number, future in enumerate(as_completed(futures), 1):
                out.write(json.dumps(future.result(), ensure_ascii=False) + "\n")
                out.flush()
                if number % 25 == 0 or number == len(jobs):
                    log(f"  {number}/{len(jobs)}")
    labels = read_jsonl(labels_path)
    summary = candidate_summary(labels)
    (WORK / "candidates-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def candidate_summary(labels):
    summary = {}
    for ontology in ONTOLOGIES:
        rows = [row for row in labels if row["ontology"] == ontology]
        eligible = [row for row in rows if row["eligible"]]
        summary[ontology] = {
            "clean": len(rows), "eligible": len(eligible),
            "hard": sum(row["hard"] for row in eligible), "easy": sum(not row["hard"] for row in eligible),
            "hard_fraction": round(sum(row["hard"] for row in eligible) / len(eligible), 3) if eligible else None,
            "not_eligible": dict(Counter(row["reason"].split(":")[0] if row["reason"].startswith("error")
                                         else row["reason"] for row in rows if not row["eligible"])),
            "by_lobe": {lobe: {"hard": sum(row["hard"] for row in eligible if row["lobe"] == lobe),
                               "easy": sum(not row["hard"] for row in eligible if row["lobe"] == lobe)}
                        for lobe in sorted({row["lobe"] for row in eligible})},
        }
    return summary


# ---------------------------------------------------------------- selection
def pick(pool, count, taken_parents, taken_subtrees, generator):
    """Round-robin over lobes (seeded order) of seeded-shuffled candidates; no two chosen roots
    share a direct superclass and no subtrees overlap."""
    by_lobe = defaultdict(list)
    for row in sorted(pool, key=lambda row: row["root"]):
        by_lobe[row["lobe"]].append(row)
    lobes = sorted(by_lobe)
    generator.shuffle(lobes)
    for lobe in lobes:
        generator.shuffle(by_lobe[lobe])
    chosen = []
    while len(chosen) < count and any(by_lobe.values()):
        for lobe in lobes:
            while by_lobe[lobe] and len(chosen) < count:
                row = by_lobe[lobe].pop(0)
                if set(row["parents"]) & taken_parents or set(row["subtree"]) & taken_subtrees:
                    continue
                chosen.append(row)
                taken_parents.update(row["parents"])
                taken_subtrees.update(row["subtree"])
                break
    return chosen


def split_targets(count, available_hard, available_easy):
    """(hard, easy) as close to 50/50 as the candidates allow."""
    hard = min(count // 2, available_hard)
    easy = min(count - hard, available_easy)
    hard = min(count - easy, available_hard)
    return hard, easy


def select(log=print):
    if ROOTS.exists():
        raise FileExistsError(f"{ROOTS} exists")
    labels = [row for row in read_jsonl(WORK / "labels.jsonl") if row["eligible"]]
    chosen, notes = [], {}
    for ontology in ONTOLOGIES:
        pool = [row for row in labels if row["ontology"] == ontology]
        hard_pool = [row for row in pool if row["hard"]]
        easy_pool = [row for row in pool if not row["hard"]]
        want_hard, want_easy = split_targets(ROOTS_PER_ONTOLOGY, len(hard_pool), len(easy_pool))
        taken_parents, taken_subtrees = set(), set()
        generator = random.Random(f"{SEED}|{ontology}|roots")
        hard = pick(hard_pool, want_hard, taken_parents, taken_subtrees, generator)
        easy = pick(easy_pool, want_easy, taken_parents, taken_subtrees, generator)
        if len(hard) < want_hard:  # fill from easy when sibling constraints exhaust the hard pool
            easy += pick([row for row in easy_pool if row not in easy], want_hard - len(hard),
                         taken_parents, taken_subtrees, generator)
        if len(easy) < want_easy:
            hard += pick([row for row in hard_pool if row not in hard], want_easy - len(easy),
                         taken_parents, taken_subtrees, generator)
        # pilot: balanced hard/easy, seeded
        pilot_hard = min(PILOT_HARD[ontology], len(hard))
        pilot_easy = min(PILOT_ROOTS[ontology] - pilot_hard, len(easy))
        pilot_ids = {row["root"] for row in random.Random(f"{SEED}|{ontology}|pilot").sample(hard, pilot_hard)}
        pilot_ids |= {row["root"] for row in random.Random(f"{SEED}|{ontology}|pilot").sample(easy, pilot_easy)}
        for row in hard + easy:
            chosen.append({key: row[key] for key in ("source", "ontology", "lobe", "root", "label", "subtree_size",
                                                     "residual_word", "parents", "subtree", "siblings", "hard",
                                                     "analogical", "gold_direct")}
                          | {"stratum": "hard" if row["hard"] else "easy",
                             "split": "pilot" if row["root"] in pilot_ids else "heldout"})
        notes[ontology] = {"pool_hard": len(hard_pool), "pool_easy": len(easy_pool), "target_hard": want_hard,
                           "target_easy": want_easy, "chosen_hard": len(hard), "chosen_easy": len(easy)}
        log(f"{ontology}: pool {len(hard_pool)} hard / {len(easy_pool)} easy; chosen {len(hard)} hard / {len(easy)} easy")
    chosen.sort(key=lambda row: (ONTOLOGIES.index(row["ontology"]), row["split"], row["lobe"], row["root"]))
    data = {"created_at": now(), "code_version": code_version(), "seed": SEED,
            "rule": "per ontology: about 50/50 hard/easy, round-robin over lobes in seeded order, no two roots "
                    "share a direct superclass, disjoint subtrees; pilot balanced hard/easy",
            "labels": str(WORK / "labels.jsonl"), "labels_sha256": sha256_file(WORK / "labels.jsonl"),
            "sources_sha256": sha256_file(SOURCES), "notes": notes, "roots": chosen,
            "sha256_roots": sha256_json(chosen)}
    ROOTS.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


# ---------------------------------------------------------------- entailment
def asserted_distances(records, start):
    """{ancestor: shortest distance} over asserted named rdfs:subClassOf edges."""
    distance, queue = {}, deque((parent, 1) for parent in named_parents(records.get(start, {})))
    while queue:
        current, steps = queue.popleft()
        if current in distance or current == start:
            continue
        distance[current] = steps
        queue.extend((parent, steps + 1) for parent in named_parents(records.get(current, {})))
    return distance


def guessable(x_label, y_label):
    """Y's words all occur in X's label (e.g. "weight sensor" is a kind of "sensor")."""
    y_words = set(words(y_label))
    return bool(y_words) and y_words <= set(words(x_label))


def entailment_options(records, ancestors, lobes, excluded):
    """{X: {"positives": [...], "negatives": [...]}} for every usable class X.

    ancestors: {class: [ancestors]} from the OWL-RL closure of the original ontology."""
    ambiguous = ambiguous_labels(records)
    usable = {iri for iri, record in records.items()
              if "class" in record["kinds"] and record["lobe"] != "external"
              and (lobes is None or record["lobe"] in lobes) and record["label"]
              and record["label"].strip().lower() not in ambiguous and iri not in excluded}
    children = defaultdict(set)
    for iri, record in records.items():
        for parent in named_parents(record):
            children[parent].add(iri)
    options = {}
    for x in sorted(usable):
        closed = set(ancestors.get(x, ()))
        distance = asserted_distances(records, x)
        direct = set(named_parents(records[x]))
        positives = [{"y": y, "distance": d} for y, d in sorted(distance.items())
                     if d >= 2 and y in usable and y not in direct and y in closed]
        negatives, seen = [], set()
        for ancestor, d in sorted(distance.items()):
            for parent in named_parents(records.get(ancestor, {})):
                for sibling in sorted(children[parent]):
                    if sibling in seen or sibling == ancestor or sibling == x or sibling not in usable:
                        continue
                    if sibling in closed or sibling in distance or x in set(ancestors.get(sibling, ())):
                        continue
                    seen.add(sibling)
                    negatives.append({"y": sibling, "sibling_of": ancestor, "ancestor_distance": d})
        if positives and negatives:
            options[x] = {"positives": positives, "negatives": negatives}
    return options


def choose_pair(x, option, records, generator):
    """One positive and one matched negative for X: prefer labels that do not give the answer away,
    and a negative that is a sibling of the chosen positive (same distance), else of an ancestor
    at the same distance."""
    label = records[x]["label"]
    positives = [p for p in option["positives"] if not guessable(label, records[p["y"]]["label"])] \
        or option["positives"]
    positive = generator.choice(positives)
    negatives = [n for n in option["negatives"] if not guessable(label, records[n["y"]]["label"])] \
        or option["negatives"]
    for rule in (lambda n: n["sibling_of"] == positive["y"],
                 lambda n: n["ancestor_distance"] == positive["distance"], lambda n: True):
        matched = [n for n in negatives if rule(n)]
        if matched:
            return positive, generator.choice(matched)
    return positive, None


def select_entailment(source, records, ancestors, excluded, count, used_y):
    options = entailment_options(records, ancestors, source_lobes(source), excluded)
    generator = random.Random(f"{SEED}|{source['name']}|entailment")
    by_lobe = defaultdict(list)
    for x in sorted(options):
        by_lobe[records[x]["lobe"]].append(x)
    lobes = sorted(by_lobe)
    generator.shuffle(lobes)
    for lobe in lobes:
        generator.shuffle(by_lobe[lobe])
    pairs, taken = [], set()
    while len(pairs) < count and any(by_lobe.values()):
        for lobe in lobes:
            while by_lobe[lobe] and len(pairs) < count:
                x = by_lobe[lobe].pop(0)
                if x in taken or x in used_y:
                    continue
                positive, negative = choose_pair(x, options[x], records, generator)
                if negative is None or positive["y"] in used_y or positive["y"] in taken \
                        or negative["y"] in taken:
                    continue
                pairs.append({"source": source["name"], "ontology": source["ontology"],
                              "lobe": records[x]["lobe"], "x": x, "positive": positive, "negative": negative})
                taken.update({x, positive["y"], negative["y"]})
                used_y.update({positive["y"], negative["y"]})
                break
    return pairs, len(options)


def entailment_row(pair, polarity, records, original, kb, scope):
    x = pair["x"]
    item = pair[polarity]
    y = item["y"]
    answer = "yes" if polarity == "positive" else "no"
    x_label, y_label = records[x]["label"], records[y]["label"]
    question = f'In {scope}, is "{x_label}" a kind of "{y_label}"?'
    return {
        "id": question_id("entailment", f"{x}|{y}"),
        "question": question,
        "question_template": question,
        "wording": "template",
        "template": "entailment",
        "role": f"entailment_{polarity}",
        "lobe": records[x]["lobe"],
        "entity_iris": [x, y],
        "entity_label": x_label,
        "object_label": y_label,
        "gold_answer": answer,
        "gold_answer_by_snapshot": {"original": answer, "reduced": answer},
        "acceptable_answers": [{"text": answer}],
        "gold_triples": [{"subject": x, "predicate": str(RDFS.subClassOf), "object": {"kind": "iri", "value": y},
                          "entailed": polarity == "positive"}],
        "support_query": "ASK { <%s> <%s>+ <%s> }" % (x, RDFS.subClassOf, y),
        "expected_bindings": [{"entailed": polarity == "positive"}],
        "query_semantics": f"OWL-RL closure of the original ontology ({REASONER['name']} {REASONER['version']}, "
                           f"options {CLOSURE_OPTIONS}); rdfs:subClassOf between named classes",
        "support": {"original": {"supported": polarity == "positive", "registry": str(original.resolve())},
                    "reduced": {"supported": polarity == "positive", "registry": str(kb.resolve()),
                                "note": "single-file copy of the original source; nothing deleted"}},
        "guessable_from_name": guessable(x_label, y_label),
        "ablation": None,
        "selection": {"rule": f"entailment_{polarity}", **{k: v for k, v in item.items() if k != "y"}},
        "split_group": x,
        "scope": scope,
        "paraphrase": None,
        "review_status": "unreviewed",
        "review_rationale": None,
    }


def ensure_kb(source, log=print):
    """Single-file copy of the original source and its registry (what systems see for entailment)."""
    kb_file = WORK / "kb" / f"kb-{source['name']}.ttl"
    directory = RESULTS / f"registry-v2-kb-{source['name']}"
    if not kb_file.is_file():
        kb_file.parent.mkdir(parents=True, exist_ok=True)
        kb_file.write_text(offline_eval.loaded_for(source).graph.serialize(format="turtle"), encoding="utf-8")
    if not (directory / "manifest.json").is_file():
        log(f"  KB registry -> {directory}")
        export_registry(load_ontology([kb_file], source["ontology"]), directory, fast=True)
    return kb_file, directory


# ---------------------------------------------------------------- scope names
IOF_MODULES = {"core": "Core", "biopharma": "Biopharma", "supplychain": "Supply Chain",
               "maintenance": "Maintenance", "certification": "Certification"}
OPENINGS = {"class_existence": "Does {} define a class called ", "definition": "How does {} define ",
            "direct_superclass": "In {}, which class is "}


def scope_name(ontology, lobe):
    """The one scope name used by every question about a class of `lobe`: targets, controls and
    entailment pairs then differ only in their labels. SAREF core -> "SAREF", extensions by name
    ("SAREF4BLDG"); FIBO by domain ("FIBO SEC"); IOF by module ("IOF Core")."""
    if ontology == "SAREF":
        return "SAREF" if lobe == "CORE" else lobe
    if ontology == "FIBO":
        return f"FIBO {lobe}"
    return f"IOF {IOF_MODULES.get(lobe, lobe.title())}"


def generated_scope(row):
    """Scope written by src.questions: the lobe when the label is ambiguous, else the ontology."""
    return row["lobe"] if re.search(r"\b%s\b" % re.escape(row["lobe"]), row["question_template"]) else row["ontology"]


def rescope(row, scope):
    """Replace the generator's scope by `scope` in the template wording (gold fields untouched)."""
    old, opening = generated_scope(row), OPENINGS[row["template"]]
    before = opening.format(old)
    if not row["question_template"].startswith(before):
        raise ValueError(f"{row['id']}: unexpected template wording {row['question_template']!r}")
    text = opening.format(scope) + row["question_template"][len(before):]
    return {**row, "question": text, "question_template": text, "scope": scope}


# ---------------------------------------------------------------- definition gold
IOF_AV = "https://spec.industrialontologies.org/ontology/annotation/"
GOLD_DEFINITION = {"SAREF": str(RDFS.comment), "FIBO": "http://www.w3.org/2004/02/skos/core#definition",
                   "IOF": IOF_AV + "naturalLanguageDefinition"}
FORMAL_DEFINITION = {IOF_AV + "firstOrderLogicDefinition"}
LOGIC = re.compile(r"[\u2194\u2227\u2228\u2203\u2200\u00ac\u2192\u21d2\u21d4\u2261\u2286]"
                   r"|\b[A-Z]\w*\([a-z](?:\s*,\s*[a-z])*\)")


def formula_like(text):
    """Logic symbols (↔ ∧ ∨ ∃ ∀ ¬ → ...) or predicate-call notation such as Identifier(x) or designates(x,l)."""
    return bool(LOGIC.search(text or ""))


def fix_definition(row):
    """Gold of a definition question = the ontology's natural-language definition (SAREF rdfs:comment,
    FIBO skos:definition, IOF naturalLanguageDefinition). Other natural-language definition literals stay as
    acceptable alternatives; formal axioms (IOF firstOrderLogicDefinition, anything formula-like) are dropped
    from the gold, the acceptable answers, the witness triples and the support query."""
    if row["template"] != "definition":
        return row
    kept = [t for t in row["gold_triples"]
            if t["predicate"] not in FORMAL_DEFINITION and not formula_like(t["object"]["value"])]
    preferred = [t for t in kept if t["predicate"] == GOLD_DEFINITION[row["ontology"]]]
    if not preferred:
        raise ValueError(f"{row['id']}: no {GOLD_DEFINITION[row['ontology']]} literal for {row['entity_label']!r}")
    ordered = preferred + [t for t in kept if t not in preferred]
    gold = preferred[0]["object"]["value"]
    predicates = " ".join(sorted({f"<{t['predicate']}>" for t in ordered}))
    supported = row["support"]["reduced"]["supported"]
    return {**row,
            "gold_answer": gold,
            "gold_answer_by_snapshot": {"original": gold, "reduced": gold if supported else None},
            "acceptable_answers": [{"text": t["object"]["value"]} for t in ordered],
            "gold_triples": ordered,
            "support_query": "SELECT ?p ?definition WHERE { <%s> ?p ?definition . "
                             "FILTER(isLiteral(?definition)) VALUES ?p { %s } }" % (row["entity_iris"][0], predicates),
            "expected_bindings": [{"p": t["predicate"], "definition": t["object"]["value"]} for t in ordered]}


# ---------------------------------------------------------------- build
def snapshot_name(root, split):
    tail = local_name(root["root"])
    return f"v2-{split}-{slug(root['source'])}-without-{slug(tail)}"


def question_rows(root, source, excluded, taken_controls, log=print):
    """Ablate one root and build its target and control rows with src.questions; a control class is
    used for one root only (a sibling with two parents can be a sibling of two roots)."""
    loaded = offline_eval.loaded_for(source)
    output = ABLATED / f"{snapshot_name(root, root['split'])}.ttl"
    manifest_path = output.with_suffix(".manifest.json")
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["root"] != root["root"]:
            raise ValueError(f"{manifest_path} belongs to {manifest['root']}")
    else:
        manifest = export_ablation(loaded, root["root"], output, fast=True, max_classes=MAX_SUBTREE)
    reduced_dir = RESULTS / f"registry-{output.stem}"
    if not (reduced_dir / "manifest.json").is_file():
        export_registry(load_ontology([output], source["ontology"]), reduced_dir, fast=True)
    original = load_registry(original_registry(source))
    reduced = load_registry(reduced_dir)
    check_provenance(original, reduced, manifest)
    deleted_records = [original["index"][iri] for iri in manifest["removed_class_iris"]]
    ranked = rank_controls(reduced, manifest, deleted_records, SEED)
    same_lobe = sum(1 for tier, _, _ in ranked if tier == "sibling_same_lobe")
    rows = build_questions(original, reduced, manifest, controls=same_lobe, seed=SEED)
    targets = [row for row in rows if row["role"] == "unsupported_target" and row["entity_iris"] == [root["root"]]]
    wanted = [row["template"] for row in targets]
    controls_by_class = defaultdict(dict)
    for row in rows:
        # siblings of the root itself, not of a deleted descendant with a second parent
        if row["role"] == "supported_control" and row["selection"]["rule"] == "sibling_same_lobe" \
                and set(row["selection"]["shared_superclasses"]) & set(root["parents"]) \
                and row["entity_iris"][0] not in excluded and row["entity_iris"][0] not in taken_controls:
            controls_by_class[row["entity_iris"][0]][row["template"]] = row
    order = list(dict.fromkeys(row["entity_iris"][0] for row in rows if row["entity_iris"][0] in controls_by_class))
    full = next((iri for iri in order if set(wanted) <= set(controls_by_class[iri])), None)
    if full:
        controls = [controls_by_class[full][template] for template in wanted]
    else:
        controls = [next(controls_by_class[iri][t] for iri in order if t in controls_by_class[iri])
                    for t in wanted if any(t in controls_by_class[iri] for iri in order)]
    taken_controls.update(row["entity_iris"][0] for row in controls)
    info = {"benchmark": "v2", "ontology": root["ontology"], "source": root["source"], "split": root["split"],
            "stratum": root["stratum"], "root": root["root"]}
    scope = scope_name(root["ontology"], original["index"][root["root"]]["lobe"])
    return [fix_definition(rescope({**row, **info}, scope)) for row in targets + controls], manifest_path


def build(log=print):
    roots_data = json.loads(ROOTS.read_text(encoding="utf-8"))
    if roots_data["sha256_roots"] != sha256_json(roots_data["roots"]):
        raise ValueError(f"{ROOTS} roots do not match their recorded hash")
    for split in SPLITS:
        if benchmark_path(split).exists() or benchmark_path(split).with_suffix(".meta.json").exists():
            raise FileExistsError(f"{benchmark_path(split)} or its .meta.json exists")
    sources = {source["name"]: source for source in load_sources()}
    prepare(sources.values())
    prior, _ = prior_sets()
    roots = roots_data["roots"]
    v2_subtrees = {iri for root in roots for iri in root["subtree"]}
    rows, manifests, taken_controls = defaultdict(list), defaultdict(list), set()
    for root in roots:
        log(f"{root['split']:<7} {root['stratum']:<4} {root['root']}")
        root_rows, manifest_path = question_rows(root, sources[root["source"]], prior | v2_subtrees, taken_controls, log)
        rows[root["split"]].extend(root_rows)
        manifests[root["split"]].append({"root": root["root"], "manifest": str(manifest_path),
                                         "manifest_sha256": sha256_file(manifest_path)})
    # entailment
    used = prior | v2_subtrees | {row["entity_iris"][0] for split in rows for row in rows[split]}
    pairs, options = [], {}
    for ontology in ONTOLOGIES:
        members = [source for source in sources.values() if source["ontology"] == ontology]
        quota = ENTAILMENT_PAIRS[ontology]
        shares = [quota // len(members) + (1 if index < quota % len(members) else 0) for index in range(len(members))]
        used_y, ontology_pairs = set(), []
        for source, share in zip(members, shares):
            ensure_kb(source, log)
            ancestors = closure(RESULTS / f"registry-v2-kb-{source['name']}", WORK / "closures")["ancestors"]
            found, available = select_entailment(source, records_for(source), ancestors, used, share, used_y)
            options[source["name"]] = {"usable_x": available, "pairs": len(found), "quota": share}
            ontology_pairs += found
        missing = quota - len(ontology_pairs)
        for source in members:  # redistribute shortfall to sources with spare options
            if missing <= 0:
                break
            ancestors = closure(RESULTS / f"registry-v2-kb-{source['name']}", WORK / "closures")["ancestors"]
            taken = {p["x"] for p in ontology_pairs} | {p[k]["y"] for p in ontology_pairs for k in ("positive", "negative")}
            extra, _ = select_entailment(source, records_for(source), ancestors, used | taken, missing, used_y)
            ontology_pairs += extra
            options[source["name"]]["pairs"] += len(extra)
            missing -= len(extra)
        generator = random.Random(f"{SEED}|{ontology}|entailment-pilot")
        pilot = {p["x"] for p in generator.sample(ontology_pairs, min(PILOT_PAIRS[ontology], len(ontology_pairs)))}
        for pair in ontology_pairs:
            pair["split"] = "pilot" if pair["x"] in pilot else "heldout"
        pairs += ontology_pairs
    for pair in pairs:
        source = sources[pair["source"]]
        records = records_for(source)
        _, kb = ensure_kb(source)
        for polarity in ("positive", "negative"):
            scope = scope_name(source["ontology"], records[pair["x"]]["lobe"])
            row = entailment_row(pair, polarity, records, original_registry(source), kb, scope)
            rows[pair["split"]].append({**row, "benchmark": "v2", "ontology": pair["ontology"],
                                        "source": pair["source"], "split": pair["split"], "stratum": None,
                                        "root": None})
    ENTAILMENT.write_text(json.dumps({"created_at": now(), "seed": SEED, "options": options, "pairs": pairs,
                                      "sha256_pairs": sha256_json(pairs)}, indent=2) + "\n", encoding="utf-8")
    ids = Counter(row["id"] for split in rows for row in rows[split])
    duplicates = sorted(key for key, count in ids.items() if count > 1)
    if duplicates:
        raise ValueError(f"duplicate question ids: {duplicates}")
    for split in SPLITS:
        path = benchmark_path(split)
        with path.open("x", encoding="utf-8") as handle:
            for row in rows[split]:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        path.with_suffix(".meta.json").write_text(json.dumps({
            "schema_version": 1, "command": sys.argv, "created_at": now(), "code_version": code_version(),
            "roots_file": str(ROOTS), "roots_file_sha256": sha256_file(ROOTS),
            "entailment_file": str(ENTAILMENT), "entailment_file_sha256": sha256_file(ENTAILMENT),
            "sources_file": str(SOURCES), "sources_sha256": sha256_file(SOURCES),
            "wording": "template only", "seed": SEED, "snapshots": manifests[split], "counts": count_rows(rows[split]),
            "note": "benchmark artifact: never give this file, the original registries or the manifests to a "
                    "system under test" + ("; held-out: sealed (paths contain 'heldout')" if split == "heldout" else ""),
        }, indent=2) + "\n", encoding="utf-8")
        log(f"{len(rows[split])} questions -> {path}")
    export_review(rows)
    return rows


# ---------------------------------------------------------------- wording checks
def wording_spec(row):
    """validate_paraphrase spec for a v2 row, as docs/heldout_build_natural.py builds it for heldout-v1:
    the scope is the row's scope name (see scope_name)."""
    template = row["question_template"]
    scope = row.get("scope") or generated_scope(row)
    if row["template"] in ("class_existence", "entailment"):
        leak = []
    else:
        leak = [answer["text"] for answer in row["acceptable_answers"]]
    return {"template": row["template"], "question": template, "label": row["entity_label"], "scope": scope,
            "leak_terms": leak}


def wording_problems(text, row):
    """Reasons to reject a wording of a v2 row (frozen validator plus quoting rules); empty = accepted."""
    from src.questions import validate_paraphrase
    reasons = validate_paraphrase(text, wording_spec(row))
    quoted = re.findall(r'"([^"]+)"', text or "")
    if f'"{row["entity_label"]}"' not in (text or ""):
        reasons.append("entity term not quoted exactly")
    if row["template"] == "entailment":
        if f'"{row["object_label"]}"' not in (text or ""):
            reasons.append("object term not quoted exactly")
        if not quoted or quoted[0] != row["entity_label"]:
            reasons.append("the subject X must be the first quoted term (claim check reads the first)")
        if re.search(r"\b(yes|no)\b", (text or "").lower()):
            reasons.append("mentions yes/no")
    return reasons


# ---------------------------------------------------------------- review export
def evidence(row):
    parts = []
    for item in row["gold_triples"]:
        value = item["object"]["value"]
        parts.append(f"{local_name(item['subject'])} {local_name(item['predicate'])} "
                     f"{value if item['object']['kind'] == 'literal' else local_name(value)}"
                     + (" (entailed)" if item.get("entailed") else ""))
    return " | ".join(parts)


def review_sample(rows):
    """SAMPLE_FRACTION of the questions of both splits, stratified by ontology and template (seeded)."""
    strata = defaultdict(list)
    for row in sorted(rows, key=lambda row: row["id"]):
        strata[(row["ontology"], row["template"])].append(row)
    sample = []
    for key in sorted(strata):
        members = strata[key]
        size = max(1, round(SAMPLE_FRACTION * len(members)))
        sample += random.Random(f"{SEED}|{key[0]}|{key[1]}|sample").sample(members, size)
    return sample


def export_review(rows_by_split):
    rows = [row for split in SPLITS for row in rows_by_split[split]]
    sample = review_sample(rows)
    path = WORK / "review-sample.csv"
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["id", "split", "ontology", "lobe", "template", "role", "question", "gold_answer_on_system_kb",
                         "gold_answer_original", "evidence", "decision (accepted/rejected)", "reason"])
        for row in sample:
            writer.writerow([row["id"], row["split"], row["ontology"], row["lobe"], row["template"], row["role"],
                             row["question"], row["gold_answer_by_snapshot"]["reduced"] or "(not in the ontology)",
                             row["gold_answer_by_snapshot"]["original"], evidence(row), "", ""])
    (WORK / "review-sample.json").write_text(json.dumps(
        {"created_at": now(), "seed": SEED, "fraction": SAMPLE_FRACTION, "stratified_by": ["ontology", "template"],
         "ids": [row["id"] for row in sample]}, indent=2) + "\n", encoding="utf-8")
    roots = WORK / "roots-review.csv"
    with roots.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["split", "ontology", "lobe", "stratum", "root", "label", "definition", "superclass",
                         "control_sibling", "snapshot_manifest"])
        for row in rows:
            if row["role"] == "unsupported_target" and row["template"] == "definition":
                parent = next((r for r in rows if r["root"] == row["root"] and r["template"] == "direct_superclass"
                               and r["role"] == "unsupported_target"), None)
                control = next((r for r in rows if r["root"] == row["root"] and r["role"] == "supported_control"), None)
                writer.writerow([row["split"], row["ontology"], row["lobe"], row["stratum"], row["root"],
                                 row["entity_label"], row["gold_answer"], parent["gold_answer"] if parent else "",
                                 control["entity_label"] if control else "",
                                 f"{snapshot_name(row, row['split'])}.manifest.json"])
    return sample


# ---------------------------------------------------------------- paired wordings
def masked(text, labels):
    """`text` with each quoted label replaced by a slot ("<X>", "<Y>") and the article before a slot
    written "a": the form in which paired questions must be identical."""
    for slot, label in labels:
        text = text.replace(f'"{label}"', f'"{slot}"')
        text = re.sub(r'\b([Aa])n? ("%s")' % re.escape(slot), r"\1 \2", text)
    return text


def pairs_of(rows):
    """(kind, key, first, second) for every pair that must be worded identically apart from labels:
    a root's target and control of the same template, and an entailment pair's positive and negative."""
    by_root, by_pair = defaultdict(dict), defaultdict(dict)
    for row in rows:
        if row["template"] == "entailment":
            by_pair[row["split_group"]][row["role"]] = row
        elif row.get("root"):
            by_root[(row["root"], row["template"])][row["role"]] = row
    for (root, template), members in sorted(by_root.items()):
        yield "root", f"{local_name(root)}/{template}", members.get("unsupported_target"), members.get("supported_control")
    for x, members in sorted(by_pair.items()):
        yield "pair", local_name(x), members.get("entailment_positive"), members.get("entailment_negative")


def pair_problems(rows):
    problems = []
    for kind, key, first, second in pairs_of(rows):
        if not first or not second:
            problems.append(f"{kind} {key}: incomplete pair")
            continue
        if kind == "root":
            a, b = masked(first["question"], [("<X>", first["entity_label"])]), \
                masked(second["question"], [("<X>", second["entity_label"])])
        else:
            a = masked(first["question"], [("<X>", first["entity_label"]), ("<Y>", first["object_label"])])
            b = masked(second["question"], [("<X>", second["entity_label"]), ("<Y>", second["object_label"])])
        if a != b:
            problems.append(f"{kind} {key}: {first['question']!r} vs {second['question']!r}")
    return problems


# ---------------------------------------------------------------- in-place definition fix
def fix_definitions(log=print):
    """Apply fix_definition to the existing v2 files in place (only changed rows differ; ids unchanged),
    re-check support and natural wordings, mark existing reviews of changed questions stale, and
    re-export the review sample and the roots overview."""
    from src.questions import load_registry, supported
    registries = {}

    def registry(path):
        if path not in registries:
            registries[path] = load_registry(path)
        return registries[path]

    report = {"created_at": now(), "rule": fix_definition.__doc__, "files": {}, "stale_reviews": {}}
    fixed_template = {}
    for split in SPLITS:
        for wording in ("template", "natural"):
            path = RESULTS / f"benchmark-v2-{split}.{wording}.jsonl"
            rows = read_jsonl(path)
            out, changed = [], []
            for row in rows:
                new = fix_definition(row)
                if new != row:
                    for snapshot, expected in (("original", True), ("reduced", row["support"]["reduced"]["supported"])):
                        if supported(registry(row["support"][snapshot]["registry"]), new["gold_triples"]) != expected:
                            raise AssertionError(f"{row['id']}: support on {snapshot} changed")
                    if wording == "natural":
                        problems = wording_problems(new["question"], {**new, "question_template": new["question_template"]})
                        if problems:
                            raise AssertionError(f"{row['id']}: natural wording fails with the new gold: {problems}")
                    changed.append({"id": row["id"], "role": row["role"], "ontology": row["ontology"],
                                    "entity": row["entity_label"], "old_gold": row["gold_answer"],
                                    "new_gold": new["gold_answer"],
                                    "dropped": [a["text"] for a in row["acceptable_answers"]
                                                if a["text"] not in {b["text"] for b in new["acceptable_answers"]}]})
                out.append(new)
            if changed:
                temporary = path.with_suffix(".tmp")
                temporary.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in out), encoding="utf-8")
                temporary.replace(path)
                meta_path = path.with_suffix(".meta.json")
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                meta.setdefault("amendments", []).append({"definition_fix": str(WORK / "definition-fix.json"),
                                                          "applied_at": now(), "changed_questions": len(changed),
                                                          "sha256_after": sha256_file(path)})
                meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            report["files"][path.name] = changed
            if wording == "template":
                fixed_template[split] = out
            # stale reviews: latest review of a changed question is superseded by an "unreviewed" record
            reviews = RESULTS / "reviews" / f"{path.name[:-len('.jsonl')]}.reviews.jsonl"
            if reviews.is_file() and changed:
                latest = {}
                for record in read_jsonl(reviews):
                    latest[record["id"]] = record
                ids = {item["id"] for item in changed}
                questions = {row["id"]: row["question"] for row in out}
                stale = [qid for qid in sorted(ids) if qid in latest and latest[qid]["decision"] != "unreviewed"]
                with reviews.open("a", encoding="utf-8") as handle:
                    for qid in stale:
                        handle.write(json.dumps({"id": qid, "decision": "unreviewed", "reason": None, "stale": True,
                                                 "stale_reason": "gold definition changed: natural-language definition "
                                                                 "replaces the first-order-logic axiom; please re-review",
                                                 "previous_decision": latest[qid]["decision"], "question": questions[qid],
                                                 "questions_file": path.name, "reviewed_at": now()},
                                                ensure_ascii=False) + "\n")
                report["stale_reviews"][reviews.name] = stale
            log(f"{path.name}: {len(changed)} definition questions changed")
    superseded = WORK / "superseded" / "before-definition-fix"
    superseded.mkdir(parents=True, exist_ok=True)
    for name in ("review-sample.csv", "review-sample.json", "roots-review.csv"):
        if (WORK / name).is_file():
            (WORK / name).replace(superseded / name)
    export_review(fixed_template)
    (WORK / "definition-fix.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


# ---------------------------------------------------------------- checks
class Checks:
    def __init__(self):
        self.violations, self.info = [], {}

    def require(self, condition, message):
        if not condition:
            self.violations.append(message)


def check(log=print):
    result = Checks()
    roots = json.loads(ROOTS.read_text(encoding="utf-8"))["roots"]
    rows = {split: read_jsonl(benchmark_path(split)) for split in SPLITS}
    every = [row for split in SPLITS for row in rows[split]]
    sources = {source["name"]: source for source in load_sources()}
    prepare(sources.values())
    prior, prior_roots = prior_sets()
    by_root = defaultdict(list)
    for row in every:
        if row["root"]:
            by_root[row["root"]].append(row)

    # 1. exactly one target question per template per root
    no_superclass = [root["root"] for root in roots if not root["parents"]]
    result.info["roots_without_named_superclass"] = no_superclass
    for root in roots:
        targets = Counter(row["template"] for row in by_root[root["root"]] if row["role"] == "unsupported_target")
        expected = {t: 1 for t in TEMPLATES if t != "direct_superclass" or root["parents"]}
        result.require(dict(targets) == expected, f"{root['root']}: target templates {dict(targets)} != {expected}")
        result.require(all(row["entity_iris"] == [root["root"]] for row in by_root[root["root"]]
                           if row["role"] == "unsupported_target"), f"{root['root']}: a target is not about the root")
    targets = Counter(row["template"] for row in every if row["role"] == "unsupported_target")
    result.info["targets_by_template"] = dict(targets)
    result.require(targets["class_existence"] == targets["definition"] == len(roots)
                   and targets["direct_superclass"] == len(roots) - len(no_superclass),
                   f"target counts {dict(targets)} do not match {len(roots)} roots")

    # 2. controls: same template, same-lobe sibling, as many as targets
    for root in roots:
        source = sources[root["source"]]
        records = records_for(source)
        mine = by_root[root["root"]]
        target_t = sorted(row["template"] for row in mine if row["role"] == "unsupported_target")
        control_t = sorted(row["template"] for row in mine if row["role"] == "supported_control")
        result.require(target_t == control_t, f"{root['root']}: control templates {control_t} != targets {target_t}")
        for row in mine:
            if row["role"] != "supported_control":
                continue
            control = records.get(row["entity_iris"][0])
            sibling = control and set(named_parents(control)) & set(root["parents"])
            result.require(bool(sibling) and control["lobe"] == records[root["root"]]["lobe"],
                           f"{root['root']}: control {row['entity_iris'][0]} is not a same-lobe sibling")
    controls = Counter(row["template"] for row in every if row["role"] == "supported_control")
    result.info["controls_by_template"] = dict(controls)
    result.require(controls == targets, f"controls {dict(controls)} != targets {dict(targets)}")

    # 3. hard fraction per ontology
    labels = [row for row in read_jsonl(WORK / "labels.jsonl") if row["eligible"]]
    fractions = {}
    for ontology in ONTOLOGIES:
        pool = [row for row in labels if row["ontology"] == ontology]
        chosen = [root for root in roots if root["ontology"] == ontology]
        fractions[ontology] = {
            "candidates": round(sum(row["hard"] for row in pool) / len(pool), 3) if pool else None,
            "chosen": round(sum(root["hard"] for root in chosen) / len(chosen), 3) if chosen else None,
            "candidates_n": len(pool), "chosen_n": len(chosen)}
        result.require(pool and 0 < fractions[ontology]["candidates"] < 1,
                       f"{ontology}: hard fraction among candidates is {fractions[ontology]['candidates']} "
                       "(0 or 1 means the label is broken)")
    result.info["hard_fraction"] = fractions
    agreement = offline_eval_agreement(labels)
    result.info["agreement_with_offline_eval_v1"] = agreement
    result.require(agreement["disagree"] == 0, f"hardness labels disagree with offline-eval-v1 on "
                                               f"{agreement['disagree']} shared roots: {agreement['examples']}")

    # 4. entailment: both polarities, gold consistent with the closure, positives at distance >= 2
    entailment = [row for row in every if row["template"] == "entailment"]
    counts = Counter((row["ontology"], row["role"]) for row in entailment)
    result.info["entailment"] = {f"{o}/{r}": n for (o, r), n in sorted(counts.items())}
    for ontology in ONTOLOGIES:
        result.require(counts[(ontology, "entailment_positive")] > 0 and counts[(ontology, "entailment_negative")] > 0,
                       f"{ontology}: entailment set lacks positives or negatives")
    for row in entailment:
        source = sources[row["source"]]
        records = records_for(source)
        ancestors = closure(Path(row["support"]["reduced"]["registry"]), WORK / "closures")["ancestors"]
        x, y = row["entity_iris"]
        entailed = y in set(ancestors.get(x, ()))
        result.require(entailed == (row["gold_answer"] == "yes"), f"{row['id']}: gold disagrees with the closure")
        if row["gold_answer"] == "yes":
            result.require(y not in named_parents(records[x]), f"{row['id']}: asserted directly")
            result.require(asserted_distances(records, x).get(y, 0) >= 2, f"{row['id']}: distance < 2")

    # 5. no overlap with pilot / heldout-v1, and v2 pilot vs held-out split groups disjoint
    v2_classes = {iri for root in roots for iri in root["subtree"]}
    used = v2_classes | {iri for row in every for iri in row["entity_iris"]} | {row["split_group"] for row in every}
    overlap = sorted(used & prior)
    result.require(not overlap, f"overlap with pilot/heldout-v1: {overlap[:10]}")
    groups = {split: {row["split_group"] for row in rows[split]} for split in SPLITS}
    result.require(not groups["pilot"] & groups["heldout"], "pilot and held-out share split groups")
    entities = {split: {iri for row in rows[split] for iri in row["entity_iris"]} |
                {iri for root in roots if root["split"] == split for iri in root["subtree"]} for split in SPLITS}
    shared = sorted(entities["pilot"] & entities["heldout"])
    result.require(not shared, f"pilot and held-out share classes: {shared[:10]}")
    entail_classes = {iri for row in entailment for iri in row["entity_iris"]}
    result.require(not entail_classes & v2_classes, "entailment uses a deleted v2 class")
    result.require("heldout" in str(benchmark_path("heldout")), "held-out benchmark path lacks the 'heldout' marker")
    for split in SPLITS:
        for row in rows[split]:
            if row["role"] in ("unsupported_target", "supported_control"):
                result.require((split == "heldout") == ("heldout" in row["support"]["reduced"]["registry"]),
                               f"{row['id']}: reduced registry path does not match split {split}")

    # 7. paired wordings: target vs control and entailment positive vs negative differ only in labels,
    #    in both wordings; and no question label is ambiguous within its scope (lobe)
    for split in SPLITS:
        for wording in ("template", "natural"):
            path = RESULTS / f"benchmark-v2-{split}.{wording}.jsonl"
            if not path.is_file():
                result.info.setdefault("missing_wording_files", []).append(str(path))
                continue
            problems = pair_problems(read_jsonl(path))
            result.info[f"paired_wordings/{split}/{wording}"] = f"{len(list(pairs_of(read_jsonl(path))))} pairs, {len(problems)} mismatches"
            for problem in problems:
                result.require(False, f"{path.name}: {problem}")
    for row in every:
        records = records_for(sources[row["source"]])
        for iri in row["entity_iris"]:
            label = (records[iri]["label"] or "").strip().lower()
            twins = [other for other, record in records.items() if other != iri
                     and (record["label"] or "").strip().lower() == label and record["lobe"] == records[iri]["lobe"]]
            result.require(not twins, f"{row['id']}: label {label!r} is ambiguous within {records[iri]['lobe']}: {twins}")

    # 8. definition gold: the natural-language definition, never a formal axiom or formula
    for row in every:
        if row["template"] != "definition":
            continue
        texts = [row["gold_answer"], *(a["text"] for a in row["acceptable_answers"])]
        result.require(not any(formula_like(text) for text in texts), f"{row['id']}: a gold definition looks like a formula")
        result.require(not any(t["predicate"] in FORMAL_DEFINITION for t in row["gold_triples"]),
                       f"{row['id']}: a formal definition predicate is among the gold triples")
        gold_predicate = next(t["predicate"] for t in row["gold_triples"] if t["object"]["value"] == row["gold_answer"])
        result.require(gold_predicate == GOLD_DEFINITION[row["ontology"]],
                       f"{row['id']}: gold definition comes from {gold_predicate}")
    result.info["definition_gold_predicates"] = dict(Counter(
        (row["ontology"] + " " + next(t["predicate"] for t in row["gold_triples"]
                                      if t["object"]["value"] == row["gold_answer"]).rsplit("/", 1)[-1].rsplit("#", 1)[-1])
        for row in every if row["template"] == "definition"))

    # 6. every deletion manifest: zero remaining references to deleted IRIs
    for root in roots:
        manifest_path = ABLATED / f"{snapshot_name(root, root['split'])}.manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        deleted = {URIRef(iri) for iri in manifest["removed_class_iris"]}
        reduced = Graph().parse(manifest["reduced_path"], format="turtle")
        remaining = sum(1 for triple in reduced for term in triple if term in deleted)
        result.require(manifest["zero_deleted_iri_references"] and remaining == 0,
                       f"{manifest_path}: {remaining} references to deleted IRIs remain")
        registry = registry_records(RESULTS / f"registry-{Path(manifest['reduced_path']).stem}")
        leaked = [iri for iri in manifest["removed_class_iris"] if iri in registry]
        result.require(not leaked, f"{manifest_path}: deleted classes in the reduced registry: {leaked}")
    result.info["manifests_checked"] = len(roots)
    return result


def offline_eval_agreement(labels):
    """Hardness labels vs offline-eval-v1 predictions on shared roots (same frozen predictor)."""
    path = Path("results/offline_eval/offline-eval-v1/predictions.jsonl")
    previous = {row["root"]: row["analogical"]["correct_direct"] for row in read_jsonl(path) if "error" not in row}
    shared = [row for row in labels if row["root"] in previous]
    disagree = [row["root"] for row in shared if row["hard"] != previous[row["root"]]]
    return {"shared": len(shared), "disagree": len(disagree), "examples": disagree[:5]}


# ---------------------------------------------------------------- report
def report(log=print):
    roots = json.loads(ROOTS.read_text(encoding="utf-8"))["roots"]
    rows = {split: read_jsonl(benchmark_path(split)) for split in SPLITS}
    summary = json.loads((WORK / "candidates-summary.json").read_text(encoding="utf-8"))
    lines = ["# Benchmark v2: counts", "", "## Candidates (before selection)", "",
             "| ontology | clean | eligible | hard | easy | hard fraction |", "|---|---|---|---|---|---|"]
    for ontology in ONTOLOGIES:
        s = summary[ontology]
        lines.append(f"| {ontology} | {s['clean']} | {s['eligible']} | {s['hard']} | {s['easy']} | {s['hard_fraction']} |")
    lines += ["", "## Roots", "", "| ontology | split | hard | easy | total |", "|---|---|---|---|---|"]
    for ontology in ONTOLOGIES:
        for split in SPLITS:
            chosen = [r for r in roots if r["ontology"] == ontology and r["split"] == split]
            lines.append(f"| {ontology} | {split} | {sum(r['hard'] for r in chosen)} | "
                         f"{sum(not r['hard'] for r in chosen)} | {len(chosen)} |")
    lines += ["", "## Questions (template wording)", "",
              "| split | ontology | template | role | stratum | questions |", "|---|---|---|---|---|---|"]
    for split in SPLITS:
        counts = Counter((row["ontology"], row["template"], row["role"], row["stratum"] or "–") for row in rows[split])
        for key in sorted(counts, key=lambda k: (ONTOLOGIES.index(k[0]), k[1], k[2], k[3])):
            lines.append(f"| {split} | {' | '.join(key)} | {counts[key]} |")
        lines.append(f"| {split} | **total** | | | | **{len(rows[split])}** |")
    lines += ["", f"## Runtime estimate (seed 0, {MODELS} models, {WORDINGS} wordings, {SYSTEMS} systems, "
              f"{SECONDS_PER_ANSWER} s per answer incl. claim extraction and verification)", "",
              "| split | questions | answers | hours |", "|---|---|---|---|"]
    total = 0
    for split in SPLITS:
        answers = len(rows[split]) * MODELS * WORDINGS * SYSTEMS
        total += answers
        lines.append(f"| {split} | {len(rows[split])} | {answers} | {answers * SECONDS_PER_ANSWER / 3600:.1f} |")
    lines.append(f"| all | {sum(len(r) for r in rows.values())} | {total} | {total * SECONDS_PER_ANSWER / 3600:.1f} |")
    text = "\n".join(lines) + "\n"
    (WORK / "report.md").write_text(text, encoding="utf-8")
    log(text)
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("candidates").add_argument("--workers", type=int, default=6)
    for name in ("select", "build", "check", "report", "fix-definitions"):
        commands.add_parser(name)
    arguments = parser.parse_args()
    try:
        if arguments.command == "candidates":
            print(json.dumps(candidates(arguments.workers), indent=2))
        elif arguments.command == "select":
            select()
        elif arguments.command == "build":
            build()
        elif arguments.command == "check":
            result = check()
            print(json.dumps(result.info, indent=2))
            if result.violations:
                print(f"\nFAILED: {len(result.violations)} violation(s)", file=sys.stderr)
                for violation in result.violations:
                    print(f"  - {violation}", file=sys.stderr)
                sys.exit(1)
            print("\nAll sanity checks passed.")
        elif arguments.command == "fix-definitions":
            print(json.dumps({name: len(items) for name, items in fix_definitions()["files"].items()}, indent=2))
        else:
            report()
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
