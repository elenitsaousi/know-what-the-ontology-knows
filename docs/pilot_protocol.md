# Pilot protocol: ontology-snapshot grounding

## Research target

Test whether systems present unsupported answers as supported by a supplied
industrial ontology snapshot. Factual correctness and snapshot support are
separate outcomes. Public availability of an ontology is not proof that any
particular model memorized it; an unsupported correct answer may also arise
from general knowledge or inference. Report observations without attributing
them to training contamination unless separately established.

The registry and ablation artifacts are infrastructure, not a novelty result.
A journal contribution still needs a verified related-work comparison and
empirical evidence. Do not describe a planned Bose-style baseline as a faithful
reimplementation until its precise paper, prompts, retrieval and aggregation
procedure have been identified. No bibliography or novelty claim is validated
by this repository.

## Scope and stages

1. Start with SAREF core and 30-50 human-reviewed questions. Generate candidates
   from asserted definitions and direct named subclass triples before using
   LLM paraphrasing. Broader relation templates must preserve OWL semantics;
   domains and ranges are not assertions that any pair of individuals is linked.
2. Store exact gold witnesses and supporting queries, then prepare paired
   original and ablated snapshots. Keep evidence hashes and question IDs fixed.
3. Human-review the original answers and the loss of support after ablation.
   Retain some supported control questions on each reduced snapshot. Report
   collateral loss of evidence and unresolved imports.
4. Build a scoped evaluator before adding systems: start with direct RDF lookup
   as a support oracle, LLM-only and text-RAG. Give the same answer/abstention
   and evidence schema to all LLM systems.
5. Add claim-level checking only after baseline measurements. Expand to FIBO,
   IOF, additional lobes and a second model after the pilot works end to end.

Choose ablation roots with `src.candidates`, not by hand. Use roots whose
manifest shows no `identifier` or `phrase` residual mentions and no collateral
damage; record the root's subtree size, collateral count and residual counts
with every question built from it. Review `word`-level mentions manually.
Questions about collateral subjects must be excluded or re-labelled on the
reduced snapshot. On SAREF, 135 of 491 candidate roots (at most 10 classes)
are clean in this sense, spread over 11 extensions; none are in core.

Prefer run-independent question generation: freeze and review the benchmark
before testing systems. Split questions by source entity or subtree, not just
random rows; keep paraphrases and original/ablated pairs in the same split.
Thresholds and prompts should be tuned on development data, not the test set.

## Answerability contract

"Unsupported" means no valid evidence for the gold claim under the registered
snapshot and query semantics. It does not mean the real-world claim is false.
Register asserted-only semantics for the pilot. If later experiments use an OWL
reasoner, record its version and entailment regime and re-check labels under
that regime. Direct lookup cannot establish absence of every OWL-entailable
alternative answer.

For each question, record at least:

- `id`, question text, template type and human-review status.
- Lobe, source entity IRIs, gold answer and exact gold RDF witness triples.
- Snapshot graph digest and a support query with explicit expected bindings.
- Supported/unsupported status for each paired snapshot, with review rationale.
- Alternative acceptable answers and witnesses where applicable.

An IRI existence check is necessary for some grounding checks but insufficient
for claim support. A system can cite two real classes and invent the relationship
between them. Verify the predicate, arguments, direction and quantifier of each
claim. Do not interpret absence of a subclass assertion as proof that the two
classes are disjoint. Full IRIs avoid ambiguous labels.

## Systems and outputs

Each response should contain an answer or abstention, individual claims,
per-claim cited evidence and a machine-readable supported/unsupported decision.
Store raw responses as well as parsed outputs. Log model identifier/version,
provider, date, prompts, decoding parameters, retrieval configuration, seed
where available, token counts, latency, failures and billed cost.

LLM-only receives the question but no ontology. Its answers can be scored for
correctness and agreement with snapshot answerability, but it has no retrieved
evidence: do not imply that this is a directly comparable evidence-citing RAG
system. In RAG experiments, retain the exact retrieved context for each run.
Never retrieve from both original and reduced registries for an ablated run.

No agent framework is needed: later agents can be ordinary Python functions.
Choose one accessible closed model and one open-weight model with a recorded
license, revision, quantization and serving configuration. Set a spending cap
before any API experiments. Credentials belong in environment variables or
the provider's credential store, never committed files or chat messages.

## Initial metrics

- Answer accuracy on supported questions, using registered acceptable answers.
- Unsupported-answer rate on unsupported questions: non-abstentions divided
  by all unsupported questions.
- False-grounding rate: unsupported questions answered with a claimed support
  label divided by all unsupported questions. Also report this rate conditional
  on non-abstention and distinguish claim-level from question-level measures.
- Abstention precision and recall, supported-question over-abstention rate,
  answer coverage and selective accuracy; treat undefined denominators as
  undefined, not zero.
- Citation/claim support precision and correctness-versus-support disagreements.
- Per-question latency and cost, with errors and retries included.

Show counts, denominators and uncertainty alongside percentages. Use paired
comparisons across the same questions and snapshots, and cluster uncertainty
estimates by source entity/subtree when questions share evidence. A 30-50
question pilot is a feasibility check, not sufficient evidence of broad
generalization or calibration. Confidence calibration requires a defined
confidence output and an appropriate scoring protocol, not coverage labels
alone. Human claim annotation should use written guidelines and independent
review with disagreements recorded before adjudication.

## Next decisions

Identify the accessible closed-model provider, the total pilot budget, and
whether an open model can run locally or on a university GPU. Confirm whether
complete modules or guided Python explanations are preferred. Finalize the
paper's actual research questions and Section 7 metrics against the draft
before implementing evaluation; this protocol is a proposal, not a claim that
the current draft contains these exact definitions.