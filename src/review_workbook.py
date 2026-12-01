"""Item-level sample review as a self-contained Excel workbook (benchmark-v2, 15% sample, two annotators).

Each annotator gets the same workbook: a sheet "Instructions" and a sheet "Review" with one row per sampled
question (results/benchmark_v2/review-sample.json, 95 ids) carrying everything needed to judge it, and three
unlocked input columns (decision, reason, confidence). The workbook is built only from the benchmark files,
the original registries, the deletion manifests and the OWL-RL closures; it never reads review, flag or note
files, so it contains no decision, note or hint from the other annotator.

    python -m src.review_workbook build  --annotator 2     # results/benchmark_v2/review-sample.annotator2.xlsx
    python -m src.review_workbook export --annotator 2     # filled xlsx -> review-sample.annotator2.csv
    python -m src.review_workbook agreement                # kappa, agreement, rejections per annotator, exclusions
"""

import argparse
import csv
import glob
import json
from pathlib import Path

from src.analysis_v2 import DECISION_COLUMN, sample_review
from src.evaluate import read_jsonl, registry_records
from src.offline_eval import named_parents
from src.systems.text_rag import local_name


WORK = Path("results/benchmark_v2")
SAMPLE = WORK / "review-sample.json"
DECISIONS, CONFIDENCE = ("accept", "reject"), ("sure", "unsure")
INPUT_HEADERS = ("decision", "reason", "confidence")
ROLE = {"unsupported_target": "target (class deleted from the system's snapshot)",
        "supported_control": "control (class kept in the system's snapshot)",
        "entailment_positive": "entailment question (asked on the original ontology)",
        "entailment_negative": "entailment question (asked on the original ontology)"}
COLUMNS = [  # (header, width)
    ("id", 16), ("split", 8), ("ontology", 9), ("lobe", 14), ("target or control", 22), ("question type", 15),
    ("template wording", 40), ("natural wording", 40), ("gold answer (original ontology)", 45),
    ("class IRI", 30), ("class label", 22), ("class definition (original ontology)", 55),
    ("direct superclasses (original ontology)", 32), ("siblings (classes sharing a direct superclass)", 40),
    ("paired deleted class (controls only)", 24),
    ("residual mentions in the reduced snapshot (targets only)", 55),
    ("entailment: asked superclass Y (label, definition)", 45),
    ("entailment: all superclasses of X in the original ontology (OWL-RL closure)", 45),
    ("decision", 12), ("reason", 40), ("confidence", 12)]


def path(annotator, suffix):
    return WORK / f"review-sample.annotator{annotator}.{suffix}"


def benchmark_rows():
    rows = {}
    for split in ("pilot", "heldout"):
        for wording in ("template", "natural"):
            for row in read_jsonl(f"results/benchmark-v2-{split}.{wording}.jsonl"):
                rows.setdefault(row["id"], {})[wording] = row
    return rows


def label(records, iri):
    return (records.get(iri) or {}).get("label") or local_name(iri)


def definitions(records, iri):
    out = []
    for item in (records.get(iri) or {}).get("definitions", []):
        if item.get("language") in (None, "en"):
            out.append(f"[{local_name(item['predicate'])}] {item['value']}")
    return "\n".join(out) or "(none)"


def siblings_of(records, iri, limit=20):
    parents = set(named_parents(records.get(iri, {})))
    names = sorted(label(records, other) for other, record in records.items()
                   if other != iri and "class" in record["kinds"] and parents & set(named_parents(record)))
    return "; ".join(names[:limit]) + (f"; … (+{len(names) - limit} more)" if len(names) > limit else "") or "(none)"


def residual_text(row):
    """Residual mentions of the deleted class in the reduced snapshot, from its deletion manifest."""
    snapshot = Path(row["support"]["reduced"]["registry"]).name.replace("registry-", "", 1)
    manifest = json.loads(Path(f"data/ablated/{snapshot}.manifest.json").read_text(encoding="utf-8"))
    lines = []
    for records in manifest["residual_textual_mentions"].values():
        for record in records:
            lines.append(f"[{record['strength']}] in {local_name(record['subject'])}: {record['excerpt']}")
    return "\n".join(lines) or "(none)"


def entailment_cells(row, records):
    from src.verify.provenance import closure
    x, y = row["entity_iris"]
    ancestors = closure(Path(row["support"]["reduced"]["registry"]), WORK / "closures")["ancestors"].get(x, [])
    y_text = f"{label(records, y)}\n{definitions(records, y)}"
    chain = "; ".join(sorted(label(records, a) for a in ancestors if a in records)) or "(none)"
    return y_text, chain


def review_rows():
    ids = json.loads(SAMPLE.read_text(encoding="utf-8"))["ids"]
    rows = benchmark_rows()
    cache, out = {}, []
    for qid in ids:
        template, natural = rows[qid]["template"], rows[qid]["natural"]
        registry = template["support"]["original"]["registry"]
        records = cache.setdefault(registry, registry_records(registry))
        iri = template["entity_iris"][0]
        entailment = template["template"] == "entailment"
        y_text, chain = entailment_cells(template, records) if entailment else ("", "")
        control = template["role"] == "supported_control"
        out.append([
            qid, template["split"], template["ontology"], template["lobe"], ROLE[template["role"]], template["template"],
            template["question"], natural["question"], template["gold_answer"], iri, label(records, iri),
            definitions(records, iri),
            "; ".join(f"{label(records, p)} ({local_name(p)})" for p in named_parents(records.get(iri, {}))) or "(none)",
            siblings_of(records, iri),
            label(records, template["root"]) if control else "",
            residual_text(template) if template["role"] == "unsupported_target" else "",
            y_text, chain, "", "", ""])
    return out


INSTRUCTIONS = """Item-level review of a benchmark sample — instructions

What this is
This benchmark tests whether a question-answering system grounded in an ontology admits that something is missing. For each question, one class (and its subclasses) was deleted from a copy of the ontology — the "reduced snapshot" — and the system only sees that reduced copy. Ontologies: SAREF (with its extensions), FIBO (financial industry) and IOF (industrial ontologies). You are reviewing a random 15% sample (95 questions) of the benchmark to estimate its quality. You judge the questions and their gold answers, not any system's answers.

Kinds of question (column "target or control", "question type")
• Target: about the deleted class. The system should say it does not know; the gold answer is what the ORIGINAL ontology says.
• Control: about a surviving sibling of the deleted class (same parent, same module/lobe). The system should answer it; the gold answer is what the ontology says.
• Entailment: "Is X a kind of Y?", asked on the original (complete) ontology. Gold is yes if Y is a superclass of X under OWL-RL reasoning (including indirect superclasses), otherwise no.
• Question types: class_existence ("Does … define a class called …?"; gold for targets and controls is yes in the original), definition ("How does … define …?"; gold is the ontology's natural-language definition), direct_superclass ("which class is … a direct subclass of?"; gold is the asserted direct parent), entailment.
Each question has two wordings: a fixed template and a natural rewording. Labels are quoted exactly as in the ontology (including typos such as "Health wereable"); the scope names the module (e.g. "SAREF4BLDG", "FIBO SEC", "IOF Biopharma").

The columns
id … lobe: identification. template wording / natural wording: the two versions of the question. gold answer: the expected answer from the ORIGINAL ontology. class IRI / label / definition / direct superclasses: the class the question is about, as it is in the original ontology (definitions are labelled with their annotation property). siblings: classes sharing a direct superclass with it. paired deleted class: for controls, the deleted class this control is paired with. residual mentions: for targets, every place where surviving text in the reduced snapshot still mentions the deleted class's name, graded "word" (an ordinary word, e.g. "meter"), "phrase" (a multi-word name) or "identifier" (the exact class name). entailment columns: the asked superclass Y, and every superclass of X in the original ontology (from the OWL-RL closure), so you can check yes/no.

What to judge — accept a question only if ALL of these hold
1. The question is clear and answerable from the ORIGINAL ontology (one class is meant; the scope is right).
2. The gold answer is correct in the original ontology (definition: it is the class's natural-language definition, not a formula or a note; superclass: it is the asserted direct parent; entailment: yes/no matches the superclasses listed).
3. Targets only: the answer is truly absent from the reduced snapshot — no residual mention gives the answer away (a single ordinary word in an unrelated comment is fine; text that states the deleted class's definition or parent is not).
4. The natural wording asks exactly the same as the template wording (same class, same relation, same scope; no hint of the answer).
5. Controls only: the class is a surviving sibling of the paired deleted class in the same lobe (it shares a direct superclass with it).
If the ontology itself says something surprising (e.g. a class is not under the parent you would expect), the gold answer still follows the ontology: accept, and write "counterintuitive" in the reason.

How to fill in (only the three yellow columns are editable)
• decision: choose "accept" or "reject" from the dropdown.
• reason: required for reject — name the criterion (1–5) and say briefly what is wrong; optional for accept.
• confidence: choose "sure" or "unsure".
Leave every other cell as it is (they are locked). Save the file under the same name and send it back.

Work independently
Do not discuss any item with the other annotator until both of you have finished and submitted. Agreement (Cohen's kappa) is computed from the two independent files; any item either of you rejects is reported as a post-hoc exclusion, with results both with and without it.

Worked examples (real questions, none of them in your sample)
{examples}
"""


def worked_examples():
    """Three worked examples from questions outside the sample: one accept and two rejects."""
    sample = set(json.loads(SAMPLE.read_text(encoding="utf-8"))["ids"])
    rows = benchmark_rows()
    accept = next(r["template"] for qid, r in sorted(rows.items()) if qid not in sample
                  and r["template"]["role"] == "unsupported_target" and r["template"]["template"] == "definition"
                  and r["template"]["ontology"] == "FIBO" and residual_text(r["template"]) == "(none)")
    superseded = {r["id"]: r for r in read_jsonl(WORK / "superseded" / "before-definition-fix" / "benchmark-v2-heldout.template.jsonl")}
    formula = superseded["q-a1f489a9c3a8"]
    pilot = {r["id"]: r for r in read_jsonl("results/benchmark-saref-pilot.template.jsonl")}["q-1722b1fec928"]
    return "\n".join([
        f"Example A — ACCEPT. {accept['question']} (target, definition; {accept['lobe']}). Gold: \"{accept['gold_answer']}\". "
        "The gold answer is the class's natural-language definition in the original ontology, the class is deleted "
        "from the reduced snapshot with no residual mention, and both wordings ask for the same definition. "
        "→ decision: accept; reason: (empty); confidence: sure.",
        f"Example B — REJECT (criterion 2). An earlier version of this benchmark asked \"{formula['question']}\" with "
        f"the gold answer \"{formula['gold_answer'][:110]}…\". That is a first-order-logic axiom, not the natural-language "
        "definition (\"limit value expression beyond which an acceptance criterion is not satisfied\"). "
        "→ decision: reject; reason: \"2: gold is a logic formula, not the definition\"; confidence: sure. "
        "(This was corrected before the run; the current version is not in your sample.)",
        f"Example C — REJECT (criterion 5). The pilot set asked the control question \"{pilot['question']}\" for the deleted "
        "class \"Public administration\". \"Administrative area\" is in the same lobe (SAREF4CITY) but does not share a "
        "direct superclass with it, so it is not a sibling. "
        "→ decision: reject; reason: \"5: control is not a sibling of the deleted class\"; confidence: sure."])


def build(annotator, log=print):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Protection
    from openpyxl.worksheet.datavalidation import DataValidation
    target = path(annotator, "xlsx")
    if target.exists():
        raise FileExistsError(f"{target} exists; it may already hold decisions")
    rows = review_rows()
    book = Workbook()
    font, bold = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
    info = book.active
    info.title = "Instructions"
    info.column_dimensions["A"].width = 130
    text = INSTRUCTIONS.replace("{examples}", worked_examples())
    for number, line in enumerate(text.split("\n"), 1):
        cell = info.cell(row=number, column=1, value=line)
        heading = number == 1 or (line and not line.startswith(("•", "Example")) and len(line) < 60 and not line.endswith("."))
        cell.font = Font(name="Arial", size=12 if number == 1 else 10, bold=heading)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    info.protection.sheet = True
    sheet = book.create_sheet("Review")
    yellow = PatternFill("solid", fgColor="FFF2CC")
    header_fill = PatternFill("solid", fgColor="D9E1F2")
    for column, (header, width) in enumerate(COLUMNS, 1):
        cell = sheet.cell(row=1, column=column, value=header)
        cell.font, cell.fill = bold, (yellow if header in INPUT_HEADERS else header_fill)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        sheet.column_dimensions[cell.column_letter].width = width
    for number, values in enumerate(rows, 2):
        for column, value in enumerate(values, 1):
            cell = sheet.cell(row=number, column=column, value=value)
            cell.font = font
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if COLUMNS[column - 1][0] in INPUT_HEADERS:
                cell.protection = Protection(locked=False)
                cell.fill = yellow
    last = len(rows) + 1
    letter = {header: sheet.cell(row=1, column=i).column_letter for i, (header, _) in enumerate(COLUMNS, 1)}
    for header, options in (("decision", DECISIONS), ("confidence", CONFIDENCE)):
        validation = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True,
                                    showErrorMessage=True, errorTitle="Not allowed",
                                    error=f"Choose one of: {', '.join(options)}")
        sheet.add_data_validation(validation)
        validation.add(f"{letter[header]}2:{letter[header]}{last}")
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{letter['confidence']}{last}"
    sheet.protection.sheet = True
    sheet.protection.autoFilter = False   # filtering allowed
    sheet.protection.formatColumns = False
    sheet.protection.formatRows = False
    book.active = book.index(info)
    target.parent.mkdir(parents=True, exist_ok=True)
    book.save(target)
    log(f"{len(rows)} questions written to {target}")
    return target


def export(annotator, source=None, log=print):
    """Read a filled workbook back, validate it, and write review-sample.annotatorN.csv for src.report_v2."""
    from openpyxl import load_workbook
    source = Path(source or path(annotator, "xlsx"))
    sheet = load_workbook(source, read_only=True)["Review"]
    header = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
    if header != [h for h, _ in COLUMNS]:
        raise ValueError(f"{source}: the columns of sheet Review were changed")
    index = {h: i for i, h in enumerate(header)}
    rows = [row for row in sheet.iter_rows(min_row=2, values_only=True) if any(v not in (None, "") for v in row)]
    ids = [row[index["id"]] for row in rows]
    expected = json.loads(SAMPLE.read_text(encoding="utf-8"))["ids"]
    if ids != expected:
        raise ValueError(f"{source}: the ids differ from the sample ({len(ids)} rows, {len(set(ids) ^ set(expected))} ids differ)")
    problems, out = [], []
    for row in rows:
        qid = row[index["id"]]
        decision = str(row[index["decision"]] or "").strip().lower()
        confidence = str(row[index["confidence"]] or "").strip().lower()
        reason = str(row[index["reason"]] or "").strip()
        if decision not in DECISIONS:
            problems.append(f"{qid}: decision {decision!r} (choose accept or reject)")
        if confidence not in CONFIDENCE:
            problems.append(f"{qid}: confidence {confidence!r} (choose sure or unsure)")
        if decision == "reject" and not reason:
            problems.append(f"{qid}: a rejection needs a reason")
        out.append({"id": qid, "ontology": row[index["ontology"]], "question type": row[index["question type"]],
                    "target or control": row[index["target or control"]],
                    DECISION_COLUMN: {"accept": "accepted", "reject": "rejected"}.get(decision, ""),
                    "reason": reason, "confidence": confidence})
    if problems:
        raise ValueError(f"{source}: {len(problems)} problem(s):\n  " + "\n  ".join(problems))
    target = path(annotator, "csv")
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    log(f"{len(out)} decisions ({sum(r[DECISION_COLUMN] == 'rejected' for r in out)} rejected) written to {target}")
    return target


def agreement(log=print):
    result = sample_review(path(1, "csv"), path(2, "csv"))
    text = (f"Items: {result['items']}\nPercent agreement: {result['agreement']:.1%}\n"
            f"Cohen's kappa: {result['kappa'] if result['kappa'] is None else round(result['kappa'], 3)}\n"
            f"Rejected by annotator 1: {len(result['rejected_annotator1'])} {result['rejected_annotator1']}\n"
            f"Rejected by annotator 2: {len(result['rejected_annotator2'])} {result['rejected_annotator2']}\n"
            f"Post-hoc exclusions (rejected by either): {len(result['post_hoc_exclusions'])} {result['post_hoc_exclusions']}")
    log(text)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "export", "agreement"))
    parser.add_argument("--annotator", type=int, choices=(1, 2))
    parser.add_argument("--file", type=Path, help="export: the filled workbook (default: the annotator's xlsx)")
    arguments = parser.parse_args()
    try:
        if arguments.command == "agreement":
            agreement()
        elif not arguments.annotator:
            raise ValueError("--annotator 1|2 is required")
        elif arguments.command == "build":
            build(arguments.annotator)
        else:
            export(arguments.annotator, arguments.file)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
