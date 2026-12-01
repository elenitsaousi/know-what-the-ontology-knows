"""Operational amendment 1 of benchmark-v2 (docs/benchmark_v2_amendment1_operational.md)."""

import filecmp
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

from src import models_local
from src import models_local_v2 as v2
from src.evaluate import read_jsonl
from src.prompts_v2 import generic_abstention


ROOT = Path(__file__).resolve().parents[1]
FINISHED = ROOT / "results" / "models_local_v2" / "v2-pilot-template" / "gemma3_12b-it-q4_K_M-s0"


class Inner:
    model, info = "m", {"digest": "d"}

    def __init__(self, errors):
        self.errors, self.calls = list(errors), 0

    def request(self, messages, schema):
        self.calls += 1
        error = self.errors.pop(0) if self.errors else None
        return {"attempt": self.calls}, "" if error else '{"claims": []}', error


class OperationalTests(unittest.TestCase):
    def test_bounded_cache_keeps_the_most_recent_entries(self):
        cache, made = v2.BoundedCache(), []
        for key in "abacd":
            cache.get_or_make(key, lambda key=key: made.append(key) or key.upper())
        self.assertEqual(list(cache), ["c", "d"])
        self.assertEqual(made, ["a", "b", "c", "d"])  # "a" reused while cached

    def test_retries_off_by_default_and_only_for_transport_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "retries.jsonl"
            inner = Inner(["request failed: timed out"])
            call, _, error = v2.RetryingClient(inner, log).request([], {})
            self.assertEqual((inner.calls, error), (1, "request failed: timed out"))  # VERIFY_RETRIES = 0
            with mock.patch.object(v2, "VERIFY_RETRIES", 2):
                inner = Inner(["request failed: timed out", "request failed: timed out"])
                call, content, error = v2.RetryingClient(inner, log).request([], {})
                self.assertEqual((inner.calls, error, call["attempt"]), (3, None, 3))
                inner = Inner(["invalid JSON: x"])
                v2.RetryingClient(inner, log).request([], {})
                self.assertEqual(inner.calls, 1)  # model output is never retried
            self.assertEqual(len(read_jsonl(log)), 2)

    def test_resume_only_under_operational_changes(self):
        with mock.patch.object(v2, "git", side_effect=["", "src/models_local_v2.py\nCHANGES.md"]):
            self.assertEqual(v2.operational_changes("a", "b"), ["CHANGES.md", "src/models_local_v2.py"])
        with mock.patch.object(v2, "git", side_effect=["", "src/models_local_v2.py\nsrc/evaluate.py"]):
            self.assertIsNone(v2.operational_changes("a", "b"))
        with mock.patch.object(v2, "git", side_effect=[None]):
            self.assertIsNone(v2.operational_changes("a", "b"))  # not an ancestor

    def test_replay_of_a_finished_folder_is_byte_identical(self):
        if not (FINISHED / "outputs.claim_check.jsonl").is_file():
            self.skipTest("finished benchmark-v2 pilot folder not present")
        logged = {json.dumps(r["verification"]["extraction_call"]["messages"], sort_keys=True): r["verification"]["extraction_call"]
                  for r in read_jsonl(FINISHED / "outputs.claim_check.jsonl") if r["verification"].get("extraction_call")}
        config = json.loads((FINISHED / "config.json").read_text())
        tag = next(iter(config["models"]))

        class Replay:
            model, info = tag, config["models"][tag]

            def request(self, messages, schema):
                call = logged[json.dumps(messages, sort_keys=True)]
                error = call["error"] if (call["error"] or "").startswith(v2.TRANSPORT_FAILURE) else None
                return {k: v for k, v in call.items() if k not in ("content", "error")}, call["content"], error

        v2.use_v2()
        plan = models_local.load_plan(ROOT / "docs" / "benchmark_v2_pilot_plan.json")
        model = next(m for m in plan["models"] if m["tag"] == tag)
        with tempfile.TemporaryDirectory() as directory, generic_abstention():
            work = Path(directory) / FINISHED.name
            shutil.copytree(FINISHED, work, ignore=shutil.ignore_patterns("outputs.entity_check.*", "outputs.claim_check.*",
                                                                          "scores.*", "metrics.*"))
            folder = v2.RunFolderV2(plan, FINISHED.parent.name, config["benchmark"], model, 0)
            folder.folder = work
            folder.verify_all(Replay(), lambda call: None)
            for name in ("outputs.entity_check.jsonl", "outputs.claim_check.jsonl"):
                self.assertTrue(filecmp.cmp(FINISHED / name, work / name, shallow=False), name)


class RunnerStateTests(unittest.TestCase):
    """Operational amendment 2: the runner's own state files never make the tree dirty; nothing else is ignored."""

    def repo(self, directory):
        import subprocess
        root = Path(directory)
        run = lambda *a: subprocess.run(["git", *a], cwd=root, check=True, capture_output=True)
        run("init", "-q")
        run("config", "user.email", "t@example.org")
        run("config", "user.name", "t")
        for path in (*v2.RUNNER_STATE, "src/code.py", "results/other/progress.log", "results/models_local_v2/x/config.json"):
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text("v1\n")
        run("add", "-f", "-A")
        run("commit", "-q", "-m", "init")
        return root

    def test_state_files_are_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.repo(directory)
            for path in v2.RUNNER_STATE:
                (root / path).write_text("changed by the runner\n")
            version = v2.runner_code_version(root)
            self.assertFalse(version["dirty"])
            self.assertEqual(version["ignored_runner_state"], sorted(v2.RUNNER_STATE))

    def test_any_other_tracked_change_is_still_dirty(self):
        for other in ("src/code.py", "results/other/progress.log", "results/models_local_v2/x/config.json"):
            with tempfile.TemporaryDirectory() as directory:
                root = self.repo(directory)
                (root / v2.RUNNER_STATE[0]).write_text("changed\n")
                (root / other).write_text("changed\n")
                self.assertTrue(v2.runner_code_version(root)["dirty"], other)

    def test_clean_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            version = v2.runner_code_version(self.repo(directory))
            self.assertEqual((version["dirty"], version["ignored_runner_state"]), (False, []))


if __name__ == "__main__":
    unittest.main()
