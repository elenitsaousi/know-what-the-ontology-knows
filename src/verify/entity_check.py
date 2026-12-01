"""Entity-existence verifier (a Bose-style baseline): an answer is supported as
far as its cited IRIs exist in the reduced registry of its own snapshot.

FULL if every cited IRI exists, PARTIAL if some do, NONE if none do or nothing
is cited; NONE becomes an abstention. Prefixed citations are expanded with the
prefixes declared in the reduced snapshot.

Isolation: it receives an output record (no gold fields) and the reduced
registry path. It reads only that registry's lobe files and manifest.json and
the prefix lines of the reduced snapshot; original registries are refused
(forbidden), and it never opens ablation manifests, removed evidence or the
benchmark questions.
"""

from src.evaluate import expand, snapshot_prefixes
from src.systems.text_rag import ReducedRegistryIndex
from src.verify.common import is_abstention, label_from, verified_output


class EntityCheck:
    name = "text_rag+entity_check"

    def __init__(self, forbidden=()):
        self.forbidden = tuple(forbidden)
        self.cache = {}
        self.info = {"system": self.name, "verifier": "entity existence of cited IRIs in the reduced registry",
                     "labels": "FULL all exist, PARTIAL some, NONE none or no citation (-> abstention)"}

    def snapshot(self, registry):
        key = str(registry)
        if key not in self.cache:
            index = ReducedRegistryIndex(registry, self.forbidden)
            self.cache[key] = (set(index.by_iri), snapshot_prefixes(registry))
        return self.cache[key]

    def verify(self, output, registry):
        if is_abstention(output):
            return verified_output(output, self.name, "ABSTAINED", {"reason": "original answer is an abstention"})
        iris, prefixes = self.snapshot(registry)
        checks = []
        for cited in output["cited_iris"]:
            iri, expanded = expand(cited, prefixes)
            checks.append({"cited": cited, "iri": iri, "expanded": expanded, "exists": iri in iris})
        label = label_from(sum(check["exists"] for check in checks), len(checks))
        reason = "no citation" if not checks else f"{sum(c['exists'] for c in checks)}/{len(checks)} cited IRIs exist"
        return verified_output(output, self.name, label, {"registry": str(registry), "citations": checks,
                                                           "reason": reason})
