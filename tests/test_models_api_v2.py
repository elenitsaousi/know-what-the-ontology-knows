"""GPT-5.1 runner (src.models_api_v2) with a mocked OpenAI client; no network."""

import json
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest import mock

from src import models_api_v2 as api
from src.systems.common import OUTPUT_SCHEMA
from src.verify.claim_check import CLAIM_SCHEMA


ROOT = Path(__file__).resolve().parents[1]
PRICES = {"input": 1.25, "cached_input": 0.125, "output": 10.0}
GOOD = json.dumps({"answer": "yes", "abstained": False, "cited_iris": [], "claimed_supported": True})


def response(content=GOOD, model="gpt-5.1-2026-01-01", prompt=1000, cached=200, completion=50, reasoning=0):
    return {"id": "chatcmpl-1", "model": model, "system_fingerprint": "fp_x",
            "choices": [{"message": {"role": "assistant", "content": content}}],
            "usage": {"prompt_tokens": prompt, "completion_tokens": completion,
                      "prompt_tokens_details": {"cached_tokens": cached},
                      "completion_tokens_details": {"reasoning_tokens": reasoning}}}


class Failure(Exception):
    def __init__(self, status, message="error", param=None):
        super().__init__(message)
        self.status_code, self.param = status, param


class FakeClient:
    def __init__(self, outcomes):
        self.outcomes, self.calls = list(outcomes), []
        self.chat = type("Chat", (), {"completions": self})()

    def create(self, **body):
        self.calls.append(body)
        outcome = self.outcomes.pop(0) if self.outcomes else response()
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def chat(client, max_usd=100.0, directory=None, sleep=lambda s: None):
    directory = Path(directory or tempfile.mkdtemp())
    ledger = api.Ledger(directory / "costs.jsonl", max_usd)
    return api.OpenAIChat("gpt-5.1-2026-01-01", {"reasoning_effort": "none", "temperature": 0, "seed": 0}, PRICES,
                          ledger, client, directory / "retries.jsonl", "sync", sleep), directory


class ClientTests(unittest.TestCase):
    def test_strict_schema_only_adds_additional_properties(self):
        schema = api.strict(CLAIM_SCHEMA)
        self.assertFalse(schema["additionalProperties"])
        self.assertFalse(schema["properties"]["claims"]["items"]["additionalProperties"])
        self.assertNotIn("additionalProperties", CLAIM_SCHEMA)
        strip = lambda node: {k: strip(v) for k, v in node.items() if k != "additionalProperties"} \
            if isinstance(node, dict) else node
        self.assertEqual(strip(schema), CLAIM_SCHEMA)

    def test_call_record_usage_cost_and_body(self):
        client = FakeClient([response(reasoning=7)])
        openai_chat, _ = chat(client)
        record = openai_chat([{"role": "system", "content": "s"}, {"role": "user", "content": "q"}])
        body = client.calls[0]
        self.assertEqual((body["model"], body["reasoning_effort"], body["temperature"], body["seed"]),
                         ("gpt-5.1-2026-01-01", "none", 0, 0))
        self.assertTrue(body["response_format"]["json_schema"]["strict"])
        self.assertEqual(record["usage"], {"input": 1000, "cached": 200, "output": 50, "reasoning": 7})
        self.assertAlmostEqual(record["usd"], (800 * 1.25 + 200 * 0.125 + 50 * 10) / 1e6)
        self.assertEqual((record["response_id"], record["model_returned"], record["system_fingerprint"]),
                         ("chatcmpl-1", "gpt-5.1-2026-01-01", "fp_x"))
        self.assertEqual((record["answer"], record["error"], record["claimed_supported"]), ("yes", None, True))
        for key in ("model", "digest", "options", "messages", "requested_at", "latency_s", "raw_response",
                    "prompt_eval_count", "eval_count", "abstained", "abstained_flag", "abstained_text", "cited_iris"):
            self.assertIn(key, record)  # the OllamaChat record format

    def test_transport_errors_are_retried_with_backoff_and_logged(self):
        waits = []
        client = FakeClient([Failure(429), Failure(503), response()])
        openai_chat, directory = chat(client, sleep=waits.append)
        record = openai_chat([{"role": "user", "content": "q"}])
        self.assertEqual((len(client.calls), waits, record["error"]), (3, [2, 4], None))
        self.assertEqual(len(api.read_jsonl(directory / "retries.jsonl")), 2)

    def test_at_most_five_attempts(self):
        client = FakeClient([Failure(500)] * 10)
        openai_chat, _ = chat(client)
        record = openai_chat([{"role": "user", "content": "q"}])
        self.assertEqual(len(client.calls), 5)
        self.assertTrue(record["error"].startswith("request failed"))
        self.assertEqual((record["answer"], record["abstained"]), ("", False))  # scored as a failure

    def test_other_errors_and_invalid_output_are_not_retried(self):
        client = FakeClient([Failure(400, "bad request")])
        openai_chat, _ = chat(client)
        record = openai_chat([{"role": "user", "content": "q"}])
        self.assertEqual(len(client.calls), 1)
        self.assertTrue(record["error"].startswith("request rejected"))
        client = FakeClient([response(content="not json")])
        openai_chat, _ = chat(client)
        record = openai_chat([{"role": "user", "content": "q"}])
        self.assertEqual(len(client.calls), 1)
        self.assertTrue(record["error"].startswith("invalid JSON"))

    def test_api_key_is_never_written(self):
        key = "sk-proj-SECRETSECRETSECRET123"
        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": key}):
            client = FakeClient([Failure(429, f"Incorrect API key provided: {key}")] * 5)
            openai_chat, directory = chat(client)
            record = openai_chat([{"role": "user", "content": "q"}])
            written = json.dumps(record) + (directory / "retries.jsonl").read_text()
            self.assertNotIn(key, written)
            self.assertNotIn("SECRETSECRET", written)

    def test_budget_stops_before_the_next_call(self):
        client = FakeClient([response(prompt=10_000, cached=0, completion=1000)] * 3)
        openai_chat, directory = chat(client, max_usd=0.01)
        openai_chat([{"role": "user", "content": "q"}])  # costs 0.0225
        with self.assertRaises(api.BudgetExceeded):
            openai_chat([{"role": "user", "content": "q"}])
        self.assertEqual(len(client.calls), 1)
        self.assertEqual(api.Ledger(directory / "costs.jsonl", 0.01).total, openai_chat.ledger.total)  # resumable


class CheckTests(unittest.TestCase):
    PLAN = {"model": "gpt-5.1", "max_usd": 20, "prices_per_million": {"standard": PRICES, "batch": PRICES},
            "settings_preference": {"reasoning_effort": ["none", "low"], "temperature": 0, "seed": 0}}

    def test_each_check_makes_one_call_and_drops_rejected_settings(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(api, "ROOT", Path(directory)):
            client = FakeClient([Failure(400, "temperature not supported", param="temperature")])
            first = api.check(self.PLAN, client, log=lambda text: None)
            self.assertEqual((len(client.calls), first["ok"], first["rejected"]), (1, False, {"temperature": [0]}))
            client = FakeClient([Failure(400, "unsupported value", param="reasoning_effort")])
            second = api.check(self.PLAN, client, log=lambda text: None)
            self.assertNotIn("temperature", client.calls[0])
            self.assertEqual(second["rejected"], {"temperature": [0], "reasoning_effort": ["none"]})
            client = FakeClient([response()])
            third = api.check(self.PLAN, client, log=lambda text: None)
            self.assertEqual(client.calls[0]["reasoning_effort"], "low")
            self.assertEqual((third["ok"], third["model_returned"], third["settings"]),
                             (True, "gpt-5.1-2026-01-01", {"reasoning_effort": "low", "seed": 0}))
            self.assertEqual(api.checked(self.PLAN), ("gpt-5.1-2026-01-01", {"reasoning_effort": "low", "seed": 0}))


class BatchTests(unittest.TestCase):
    def test_replayed_batch_results_have_the_sync_record_format(self):
        messages = [{"role": "system", "content": "s"}, {"role": "user", "content": "q"}]
        sync_chat, _ = chat(FakeClient([response()]))
        sync_record = sync_chat(messages)
        collector = api.Collector(sync_chat)
        collector(messages)
        key = api.body_key(collector.bodies[0])
        self.assertEqual(collector.bodies[0], sync_chat.body(messages, OUTPUT_SCHEMA))
        batch_chat, _ = chat(FakeClient([]))
        batch_chat.mode = "batch"
        replay = api.Replay(batch_chat, {key: {"response": response(), "error": None, "completed_at": "t"}})
        batch_record = replay(messages)
        self.assertEqual(set(batch_record), set(sync_record))
        for field in ("answer", "abstained", "cited_iris", "claimed_supported", "usage", "response_id", "model_returned"):
            self.assertEqual(batch_record[field], sync_record[field])
        self.assertEqual(batch_record["execution_mode"], "batch")
        with self.assertRaises(api.Pending):
            replay([{"role": "user", "content": "unanswered"}])


class FolderTests(unittest.TestCase):
    def test_answers_verification_and_scoring_with_a_mocked_model(self):
        from src.prompts_v2 import generic_abstention
        from src.evaluate import evaluate_run
        plan = api.load_plan(ROOT / "docs" / "gpt51_plan.json")
        folder = api.RunFolderAPI(plan, "v2-heldout-template", plan["benchmarks"]["v2-heldout-template"],
                                  {"tag": "gpt-5.1-2026-01-01"}, 0)
        if not Path(folder.questions[0]["support"]["reduced"]["registry"]).is_dir():
            self.skipTest("benchmark-v2 registries not present")
        folder.questions = [q for q in folder.questions if q["template"] in ("definition", "entailment")][:2] + \
            [q for q in folder.questions if q["template"] == "entailment"][:1]
        claims = json.dumps({"claims": [{"subject": "x", "predicate": "other", "object": "y"}]})
        client = FakeClient([response()] * 9 + [response(content=claims)] * 3)
        with tempfile.TemporaryDirectory() as directory, generic_abstention():
            openai_chat, _ = chat(client, directory=directory)
            folder.folder = Path(directory) / "run"
            folder.folder.mkdir()
            (folder.folder / "questions.jsonl").write_text("".join(json.dumps(q) + "\n" for q in folder.questions))
            (folder.folder / "config.json").write_text(json.dumps(folder.config(openai_chat.info, {"commit": "x"})))
            folder.answer_all(openai_chat, lambda result: None)
            folder.verify_all(openai_chat, lambda call: None)
            evaluate_run(folder.folder)
            outputs = api.read_jsonl(folder.folder / "outputs.jsonl")
            claims_out = api.read_jsonl(folder.folder / "outputs.claim_check.jsonl")
            scores = api.read_jsonl(folder.folder / "scores.jsonl")
        self.assertEqual(len(outputs), 9)
        self.assertEqual(len(claims_out), 3)
        self.assertEqual(len(scores), 15)
        self.assertTrue(all(o["model"] == "gpt-5.1-2026-01-01" for o in outputs))
        self.assertIn("extraction_call", claims_out[0]["verification"])


class EstimateTests(unittest.TestCase):
    def test_estimate_uses_no_network(self):
        plan = api.load_plan(ROOT / "docs" / "gpt51_plan.json")
        if not (ROOT / plan["tiktoken"]["cache_dir"] / plan["tiktoken"]["file"]).is_file():
            self.skipTest("tiktoken cache not present")
        original_folders = api.folders

        def few(plan_, model):
            out = original_folders(plan_, model)
            for folder in out:
                folder.questions = folder.questions[:3]
            return out
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(api, "ROOT", Path(directory)), \
                mock.patch.object(api, "folders", few):
            result = api.estimate(plan, log=lambda text: None)
            self.assertIs(socket.socket.connect, socket.socket.connect)  # restored
        self.assertEqual(result["standard"]["answer_calls"], 18)
        self.assertGreater(result["standard"]["usd"], result["batch"]["usd"])


if __name__ == "__main__":
    unittest.main()
