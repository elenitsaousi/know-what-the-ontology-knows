"""LLM-only baselines: the question text and an instruction, no ontology context.

* abstain: "answer from the SAREF ontology; if you don't know, say you don't know"
* forced:  "answer the question"
"""

from src.systems.common import FIELD_INSTRUCTIONS


PROMPTS = {
    "abstain": ("Answer the question from the SAREF ontology. "
                "If you don't know, say you don't know and set abstained to true.\n" + FIELD_INSTRUCTIONS),
    "forced": "Answer the question.\n" + FIELD_INSTRUCTIONS,
}


class LLMOnly:
    def __init__(self, client, variant):
        if variant not in PROMPTS:
            raise ValueError(f"Unknown LLM-only variant {variant!r}; choose from {sorted(PROMPTS)}")
        self.client, self.variant = client, variant
        self.name = f"llm_only_{variant}"
        self.info = {"system": self.name, "context": "none", "system_prompt": PROMPTS[variant]}

    def answer(self, question):
        """`question` is the question text only; nothing else is available to this system."""
        messages = [{"role": "system", "content": PROMPTS[self.variant]}, {"role": "user", "content": question}]
        return {"system": self.name, "retrieved_context": None, **self.client(messages)}
