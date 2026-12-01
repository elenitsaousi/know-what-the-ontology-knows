"""Text RAG over one reduced registry: BM25 (standard library) over entity
records (label, definitions, direct superclasses), top-k records passed to the
model as plain-text excerpts.

Isolation: the index reads only the lobe JSON files and the registry's own
manifest.json of the directory it is given. It refuses directories that are
explicitly forbidden (the runner passes every original registry), registries
built from more than one source file or from removed evidence, and it never
opens ablation manifests or *.removed.* files.
"""

from collections import Counter
import json
import math
from pathlib import Path
import re

from src.systems.common import FIELD_INSTRUCTIONS


DEFAULT_K = 5
K1, B = 1.5, 0.75
STOPWORDS = frozenset(
    "a an and are as at be by called class define defined definition defines direct do does for from how in is it "
    "of on or saref that the this to what which with".split())
INSTRUCTION = (
    "Answer only from the given ontology excerpts. Cite the IRIs you used in cited_iris. "
    "If the excerpts do not contain the answer, answer \"not in the ontology\", set abstained to true, "
    "leave cited_iris empty and set claimed_supported to false.\n" + FIELD_INSTRUCTIONS
)


def tokens(text):
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text or "")
    return [word for word in re.findall(r"[a-z0-9]+", spaced.lower()) if len(word) > 1 and word not in STOPWORDS]


def local_name(iri):
    return re.split(r"[/#]", iri.rstrip("/#"))[-1]


class ReducedRegistryIndex:
    def __init__(self, directory, forbidden=()):
        directory = Path(directory).resolve()
        if directory in {Path(item).resolve() for item in forbidden}:
            raise ValueError(f"Refusing a forbidden registry (original registries are never retrieved from): {directory}")
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        sources = manifest.get("sources", [])
        if len(sources) != 1:
            raise ValueError(f"{directory} was built from {len(sources)} files; a reduced registry has exactly one")
        if ".removed." in Path(sources[0]["path"]).name:
            raise ValueError(f"{directory} was built from removed evidence")
        self.directory = directory
        self.source_sha256 = sources[0]["sha256"]
        self.records = []
        for path in sorted(directory.glob("*.json")):
            if path.name != "manifest.json":
                self.records.extend(json.loads(path.read_text(encoding="utf-8")))
        self.by_iri = {record["iri"]: record for record in self.records}
        self.documents = [Counter(self.document_tokens(record)) for record in self.records]
        self.lengths = [sum(document.values()) for document in self.documents]
        self.average = sum(self.lengths) / max(len(self.lengths), 1)
        frequency = Counter(term for document in self.documents for term in document)
        total = len(self.documents)
        self.idf = {term: math.log(1 + (total - count + 0.5) / (count + 0.5)) for term, count in frequency.items()}

    def label(self, iri):
        record = self.by_iri.get(iri)
        return (record or {}).get("label") or local_name(iri)

    def definitions(self, record):
        return [item["value"] for item in record["definitions"] if item.get("language") in (None, "en")]

    def document_tokens(self, record):
        # The label counts twice: it is the strongest signal for an entity question.
        text = [record.get("label") or "", record.get("label") or "", local_name(record["iri"])]
        text += [item["value"] for item in record["labels"]]
        text += self.definitions(record)
        text += [self.label(parent) for parent in record["parents"]]
        return tokens(" ".join(text))

    def search(self, question, k=DEFAULT_K):
        query = tokens(question)
        scored = []
        for position, document in enumerate(self.documents):
            score = 0.0
            for term in query:
                frequency = document.get(term)
                if frequency:
                    norm = K1 * (1 - B + B * self.lengths[position] / self.average)
                    score += self.idf[term] * frequency * (K1 + 1) / (frequency + norm)
            if score > 0:
                scored.append((score, self.records[position]["iri"]))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [(self.by_iri[iri], round(score, 4)) for score, iri in scored[:k]]

    def excerpt(self, record):
        lines = [f"IRI: {record['iri']}", f"Label: {record.get('label') or local_name(record['iri'])}",
                 f"Kind: {', '.join(record['kinds'])}"]
        lines += [f"Definition: {text}" for text in self.definitions(record)]
        if record["parents"]:
            lines.append("Direct superclasses: " + "; ".join(
                f"{parent} ({self.label(parent)})" for parent in record["parents"]))
        return "\n".join(lines)


class TextRAG:
    name = "text_rag"

    def __init__(self, client, k=DEFAULT_K, forbidden=()):
        self.client, self.k, self.forbidden = client, k, tuple(forbidden)
        self.indexes = {}
        self.info = {"system": self.name, "context": "top-k BM25 entity records from the question's reduced registry",
                     "k": k, "bm25": {"k1": K1, "b": B}, "system_prompt": INSTRUCTION}

    def index(self, registry):
        key = str(Path(registry).resolve())
        if key not in self.indexes:
            self.indexes[key] = ReducedRegistryIndex(registry, self.forbidden)
        return self.indexes[key]

    def answer(self, question, registry):
        """`question` is the question text; `registry` the reduced registry of its own snapshot."""
        index = self.index(registry)
        hits = index.search(question, self.k)
        excerpts = "\n\n".join(f"[{number}]\n{index.excerpt(record)}" for number, (record, _) in enumerate(hits, 1))
        user = f"Ontology excerpts:\n\n{excerpts or '(no matching records)'}\n\nQuestion: {question}"
        messages = [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": user}]
        context = {
            "registry": str(index.directory),
            "registry_source_sha256": index.source_sha256,
            "k": self.k,
            "records": [{"iri": record["iri"], "score": score, "excerpt": index.excerpt(record)} for record, score in hits],
            "text": excerpts,
        }
        return {"system": self.name, "retrieved_context": context, **self.client(messages)}
