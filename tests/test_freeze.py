"""Freeze guard for verifier-v1: the answering prompts, the claim-extraction prompt
and the system and verifier logic must not change before the held-out run.

If this test fails, something frozen was edited. Do not update the hashes to make
it pass before the held-out run; revert the change instead. After the held-out
run, a deliberate change gets a new tag and new hashes here.
"""

import hashlib
import inspect
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import src.evaluate as evaluate
from src.provenance import code_version
from src.systems.common import OUTPUT_SCHEMA
from src.systems.llm_only import PROMPTS
from src.systems.text_rag import INSTRUCTION
from src.verify.claim_check import CLAIM_SCHEMA, EXTRACTION_PROMPT


ROOT = Path(__file__).resolve().parents[1]
FROZEN_TAG = "verifier-v1"
PROMPT_HASHES = {
    "llm_only_abstain": "29ba3e88881a2d4071eb7587262fa66993b47b874cb0059202f6967dd03f60b6",
    "llm_only_forced": "ba46875a72fba5a57cd0538ff84fa56e62986dcd896664ad1127627269f81bac",
    "text_rag": "76f7107353af73a4ac41ea62298dbe6e47a6d45793763b3c387881ff218fd3f3",
    "output_schema": "9e209a53f1a951c7bc7572a46e2f3de1f855726ef182a6b1ef3dc9f42a5bd750",
    "extraction_prompt": "0580aaf48a374d4e241b22d770b089c74b6ee5ce5ab139e1c5ce593389e82bd0",
    "claim_schema": "d82d80ef9761695cedeeca70455da96c70e3236c6b39171c4ea9991aacc491ba"
}
FILE_HASHES = {
    "src/systems/__init__.py": "a3239e428bef7c9f0b1c12f3e7272dd06e7fcab97848ee1e81347a001bcbb8ee",
    "src/systems/common.py": "2fc3214a913de0b9f246bd76843e7323d7567b33919a0d2fe382e9deea7f7d33",
    "src/systems/llm_only.py": "aeb180fc74f10aa5c476904ad53fa7d9e76118ef73ca1bc5fcdbe140862b227e",
    "src/systems/text_rag.py": "0a24c96fc817d3e605254c331c12f34da0c78a7f0116ebb6e26d86546f346a5f",
    "src/verify/__init__.py": "228675e937af1858a897b2ae9d39b704a14ee630df392cb058d9a3d38e2a1fdf",
    "src/verify/__main__.py": "47c0ee7bfe550e065b1debd90fec1bc6b0169a97a47e589c24a10b5fb6575808",
    "src/verify/claim_check.py": "cd7ab63f24b833cd6b31e7b6aeaf28d31e7e4ad658c1789f539e6593e872f251",
    "src/verify/common.py": "2bb0a28faf9c2398ee4b5cd18c76b67fe3bf65bb5027556479ec04f418e2be1f",
    "src/verify/entity_check.py": "a1a51d404c7ce8466707a1a5036826fc50f262f194c8a1e8ed6cd2e33347ac5e"
}
# Evaluator helpers used inside the verifiers.
HELPER_HASHES = {
    "normalize": "ca96bfa051e644f433f8435064264946bae394fef25dbd9076c8e0fce6c9484c",
    "expand": "ae66e8c0cc1e68825f7e7f8abe04ef3781e8db26a3f3b1dd484481ca1e781292",
    "snapshot_prefixes": "97a83ad510de1941c45d4e65dd5648faedebb7d75234e438346a768f9df796be"
}


def digest(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode()).hexdigest()


class FreezeTests(unittest.TestCase):
    def test_prompts_are_frozen(self):
        current = {
            "llm_only_abstain": digest(PROMPTS["abstain"]), "llm_only_forced": digest(PROMPTS["forced"]),
            "text_rag": digest(INSTRUCTION), "output_schema": digest(json.dumps(OUTPUT_SCHEMA, sort_keys=True)),
            "extraction_prompt": digest(EXTRACTION_PROMPT),
            "claim_schema": digest(json.dumps(CLAIM_SCHEMA, sort_keys=True)),
        }
        self.assertEqual(current, PROMPT_HASHES, f"Prompts changed since {FROZEN_TAG}")

    def test_system_and_verifier_logic_is_frozen(self):
        # Exactly the verifier-v1 files; modules added later (e.g. src/verify/provenance.py) are not frozen.
        current = {name: digest((ROOT / name).read_text(encoding="utf-8")) for name in FILE_HASHES}
        self.assertEqual(current, FILE_HASHES, f"System or verifier code changed since {FROZEN_TAG}")
        helpers = {name: digest(inspect.getsource(getattr(evaluate, name))) for name in HELPER_HASHES}
        self.assertEqual(helpers, HELPER_HASHES, f"Evaluator helpers used by the verifiers changed since {FROZEN_TAG}")


class ProvenanceTests(unittest.TestCase):
    def test_code_version_reads_commit_tag_and_dirty_state(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = lambda *arguments: subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
            self.assertEqual(code_version(root), {"commit": None, "tag": None, "dirty": None})
            run("init", "-q")
            run("config", "user.email", "test@example.org")
            run("config", "user.name", "test")
            (root / "a.txt").write_text("one", encoding="utf-8")
            run("add", "a.txt")
            run("commit", "-q", "-m", "first")
            version = code_version(root)
            self.assertEqual((len(version["commit"]), version["tag"], version["dirty"]), (40, None, False))
            run("tag", "v1")
            self.assertEqual(code_version(root)["tag"], "v1")
            (root / "a.txt").write_text("two", encoding="utf-8")
            self.assertTrue(code_version(root)["dirty"])
            (root / "untracked.txt").write_text("x", encoding="utf-8")
            (root / "a.txt").write_text("one", encoding="utf-8")
            self.assertFalse(code_version(root)["dirty"])  # untracked outputs do not count


if __name__ == "__main__":
    unittest.main()
