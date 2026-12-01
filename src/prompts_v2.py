"""prompts-v2: ontology-parametrised prompts, retrieval and abstention patterns (docs/prompts_v2_amendment.md).

The frozen verifier-v1 systems (src.systems, src.verify, src.evaluate) were written for
SAREF. prompts-v2 makes the three SAREF-specific places ontology-neutral; everything
else is the frozen code, imported unchanged:

1. LLM-only "abstain" prompt: "Answer the question from the {ontology} ontology. ..."
   filled with the question's ontology name (SAREF, FIBO, IOF). For SAREF the text is
   the frozen prompt character for character (tests/test_prompts_v2.py). The lobe is
   named in the question itself. The "forced" prompt, the text-RAG instruction, the
   output fields and the claim-extraction prompt never named an ontology and are
   used unchanged.
2. Text RAG query: the frozen tokenizer drops the stopword "saref"; prompts-v2 drops
   the scope words of the question generically (its ontology name, lobe and scope
   name, e.g. "fibo", "sec", "iof", "core", "saref4bldg"), only outside the quoted
   entity label(s), keeping the frozen token order. Index, BM25, k and excerpts are
   frozen.
3. Abstention from answer text: the frozen pattern (src.systems.common.ABSENCE) plus
   "not in / not part of / not defined in ... <ontology or lobe>" for SAREF lobes,
   FIBO, IOF and their lobes. Installed into the three frozen modules that call
   says_absent (output records, verifier wrapper, evaluator).
"""

from contextlib import contextmanager
import importlib
import re

from src.systems import common
from src.systems.common import FIELD_INSTRUCTIONS
from src.systems.llm_only import PROMPTS as FROZEN_PROMPTS
from src.systems.text_rag import DEFAULT_K, INSTRUCTION, K1, B, TextRAG, tokens


VERSION = "prompts-v2"
PROMPT_TEMPLATES = {
    "abstain": ("Answer the question from the {ontology} ontology. "
                "If you don't know, say you don't know and set abstained to true.\n" + FIELD_INSTRUCTIONS),
    "forced": FROZEN_PROMPTS["forced"],
}
ONTOLOGIES = ("SAREF", "FIBO", "IOF")
LOBE_WORDS = (r"saref4\w+|fbc|sec|der|be|ind|loan|core|biopharma|supply\s+chain|maintenance|certification")
EXTRA_ABSENCE = re.compile(
    r"\bnot\s+(?:explicitly\s+)?(?:in|part\s+of|defined\s+in|found\s+in|included\s+in|listed\s+in|present\s+in|"
    r"mentioned\s+in|covered\s+by)\s+(?:the\s+)?(?:saref\w*|fibo|iof|(?:(?:fibo|iof)\s+)?(?:%s))\b" % LOBE_WORDS,
    re.IGNORECASE)
PATCHED = ("src.systems.common", "src.verify.common", "src.evaluate")
SAREF_HOST = "https://saref.etsi.org/"


# ---------------------------------------------------------------- question scope
def ontology_of(question):
    """benchmark-v2 rows carry their ontology; heldout-v1 / pilot rows are SAREF (checked by IRI)."""
    if question.get("ontology"):
        return question["ontology"]
    if all(iri.startswith(SAREF_HOST) for iri in question["entity_iris"]):
        return "SAREF"
    raise ValueError(f"{question['id']}: cannot tell the ontology of this question")


def scope_words(question):
    """Tokens of the question's ontology name, lobe and scope name (removed from the retrieval query)."""
    names = [ontology_of(question), question.get("lobe") or "", question.get("scope") or ""]
    return {token for name in names for token in tokens(name)} | {name.lower() for name in names if name}


def prompt(variant, ontology):
    if ontology not in ONTOLOGIES:
        raise ValueError(f"Unknown ontology {ontology!r}")
    return PROMPT_TEMPLATES[variant].format(ontology=ontology)


# ---------------------------------------------------------------- systems
class LLMOnlyV2:
    """The frozen LLM-only baselines with the ontology-parametrised prompt; same system names."""

    def __init__(self, client, variant):
        if variant not in PROMPT_TEMPLATES:
            raise ValueError(f"Unknown LLM-only variant {variant!r}")
        self.client, self.variant = client, variant
        self.name = f"llm_only_{variant}"
        self.info = {"system": self.name, "context": "none", "prompts": VERSION,
                     "system_prompt_template": PROMPT_TEMPLATES[variant]}

    def answer(self, question, ontology):
        messages = [{"role": "system", "content": prompt(self.variant, ontology)}, {"role": "user", "content": question}]
        return {"system": self.name, "retrieved_context": None, "prompts": VERSION, **self.client(messages)}


def query_tokens(question, scope):
    """Frozen tokens of the question in order, minus scope words outside the quoted label(s)."""
    out = []
    for position, part in enumerate(re.split(r'("[^"]*")', question or "")):
        quoted = part.startswith('"') and part.endswith('"') and len(part) > 1
        out += [token for token in tokens(part) if quoted or token not in scope]
    return out


def bm25(index, query, k=DEFAULT_K):
    """The frozen ReducedRegistryIndex.search scoring, on a given token list."""
    scored = []
    for position, document in enumerate(index.documents):
        score = 0.0
        for term in query:
            frequency = document.get(term)
            if frequency:
                norm = K1 * (1 - B + B * index.lengths[position] / index.average)
                score += index.idf[term] * frequency * (K1 + 1) / (frequency + norm)
        if score > 0:
            scored.append((score, index.records[position]["iri"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [(index.by_iri[iri], round(score, 4)) for score, iri in scored[:k]]


class TextRAGV2(TextRAG):
    """The frozen text RAG; only the retrieval query drops the question's scope words."""

    def __init__(self, client, k=DEFAULT_K, forbidden=()):
        super().__init__(client, k, forbidden)
        self.info = {**self.info, "prompts": VERSION, "query": "frozen tokens minus scope words outside quoted labels"}

    def retrieve(self, question, registry, scope):
        index = self.index(registry)
        return index, bm25(index, query_tokens(question, scope), self.k)

    def answer(self, question, registry, scope=frozenset({"saref"})):
        index, hits = self.retrieve(question, registry, scope)
        excerpts = "\n\n".join(f"[{number}]\n{index.excerpt(record)}" for number, (record, _) in enumerate(hits, 1))
        user = f"Ontology excerpts:\n\n{excerpts or '(no matching records)'}\n\nQuestion: {question}"
        messages = [{"role": "system", "content": INSTRUCTION}, {"role": "user", "content": user}]
        context = {
            "registry": str(index.directory),
            "registry_source_sha256": index.source_sha256,
            "k": self.k,
            "query_scope_words": sorted(scope),
            "records": [{"iri": record["iri"], "score": score, "excerpt": index.excerpt(record)} for record, score in hits],
            "text": excerpts,
        }
        return {"system": self.name, "retrieved_context": context, "prompts": VERSION, **self.client(messages)}


# ---------------------------------------------------------------- abstention
def says_absent(text):
    """Frozen patterns (a subset) plus "not in <ontology or lobe>" for every ontology."""
    return common.ABSENCE.search(text or "") is not None or EXTRA_ABSENCE.search(text or "") is not None


@contextmanager
def generic_abstention():
    """Use the prompts-v2 abstention patterns in the frozen modules inside the block."""
    modules = [importlib.import_module(name) for name in PATCHED]
    originals = [module.says_absent for module in modules]
    for module in modules:
        module.says_absent = says_absent
    try:
        yield
    finally:
        for module, original in zip(modules, originals):
            module.says_absent = original
