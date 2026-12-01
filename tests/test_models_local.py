import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

import src.models_local as ml
from src.ablate import export_ablation
from src.ontology import load_ontology
from src.questions import generate
from src.registry import export_registry


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ;
        rdfs:comment "A sensor that measures the rain fall."@en ; rdfs:subClassOf saref:Sensor .
    s4agri:WeightSensor a owl:Class ; rdfs:label "Weight sensor"@en ;
        rdfs:comment "A sensor that measures weight."@en ; rdfs:subClassOf saref:Sensor .
'''
MODELS = {"qwen2.5:7b-instruct": "q" * 64, "llama3.1:8b-instruct-q8_0": "b" * 64}
INSTALLED = set(MODELS)


class FakeOllama(BaseHTTPRequestHandler):
    chats = 0

    def log_message(self, *arguments):
        pass

    def reply(self, body):
        data = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/version":
            return self.reply({"version": "0.35.1"})
        if self.path == "/api/ps":
            return self.reply({"models": [{"name": tag, "size": 10, "size_vram": 10} for tag in INSTALLED]})
        self.reply({"models": [{"name": tag, "digest": MODELS[tag]} for tag in sorted(INSTALLED)]})

    def do_DELETE(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        INSTALLED.discard(payload["model"])
        self.reply({})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/pull":
            INSTALLED.add(payload["model"])
            return self.reply({"status": "success"})
        if self.path != "/api/chat":
            return self.reply({})
        FakeOllama.chats += 1
        if "claims" in payload["format"]["properties"]:
            content = {"claims": [{"subject": "Weight sensor", "predicate": "subClassOf", "object": "Sensor"}]}
        else:
            content = {"answer": "Sensor", "abstained": False, "cited_iris": ["https://saref.etsi.org/core/Sensor"],
                       "claimed_supported": True}
        self.reply({"message": {"content": json.dumps(content)}, "eval_count": 5, "eval_duration": 10**8})


class ModelsLocalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.directory.name)
        (root / "data" / "mini").mkdir(parents=True)
        (root / "data" / "mini" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        loaded = load_ontology([root / "data" / "mini"])
        ablated = root / "data" / "ablated" / "agri-without-pluviometer.ttl"
        export_ablation(loaded, "https://saref.etsi.org/saref4agri/Pluviometer", ablated, fast=True)
        export_registry(loaded, root / "results" / "registry-mini", fast=True)
        export_registry(load_ontology([ablated]), root / "results" / "registry-reduced", fast=True)
        cls.benchmark = root / "results" / "benchmark-mini.template.jsonl"
        rows, _ = generate(root / "results" / "registry-mini", root / "results" / "registry-reduced",
                           ablated.with_suffix(".manifest.json"), cls.benchmark)
        (root / "results" / "reviews").mkdir()
        (root / "results" / "reviews" / "benchmark-mini.template.reviews.jsonl").write_text(
            "".join(json.dumps({"id": r["id"], "decision": "accepted", "reason": None}) + "\n" for r in rows))
        cls.questions = len(rows)
        cls.ollama = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=cls.ollama.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.ollama.server_address[1]}"
        (root / "plan.json").write_text("{}")
        (root / "prereg.md").write_text("prereg")

    @classmethod
    def tearDownClass(cls):
        cls.ollama.shutdown()
        cls.ollama.server_close()
        cls.directory.cleanup()

    def setUp(self):
        INSTALLED.clear()
        INSTALLED.update(MODELS)
        self.out = Path(tempfile.mkdtemp(dir=self.root))
        patches = [mock.patch.object(ml, "ROOT", self.out),
                   mock.patch.object(ml, "code_version", lambda: {"commit": "c1", "tag": "models-local-v1", "dirty": False})]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        self.plan = {
            "path": str(self.root / "plan.json"), "prereg": str(self.root / "prereg.md"),
            "models": [{"tag": "qwen2.5:7b-instruct", "digest": "q" * 12}],
            "benchmarks": {"heldout-template": str(self.benchmark)}, "seeds": [0, 1], "primary_seed": 0,
            "quantisation_sensitivity": {"model": {"tag": "llama3.1:8b-instruct-q8_0", "digest": "b" * 12},
                                         "benchmark_name": "pilot-q8", "benchmark": str(self.benchmark), "seed": 0,
                                         "questions": self.questions, "compare_run": "", "compare_model": ""},
            "reproducibility": [], "estimate_benchmark": str(self.benchmark)}

    def write_check(self, q8_fits=True):
        (self.out / "check.json").write_text(json.dumps({
            "qwen2.5:7b-instruct": {"fits": True}, "llama3.1:8b-instruct-q8_0": {"fits": q8_fits, "size": 9, "size_vram": 5}}))

    def test_read_records_cuts_a_truncated_last_line(self):
        path = self.out / "x.jsonl"
        path.write_text('{"a": 1}\n{"a": 2}\n{"a": 3', encoding="utf-8")
        self.assertEqual(ml.read_records(path), [{"a": 1}, {"a": 2}])
        self.assertEqual(path.read_text(), '{"a": 1}\n{"a": 2}\n')

    def test_jobs_order_and_dropped_models(self):
        with self.assertRaisesRegex(ValueError, "check"):
            ml.jobs(self.plan)
        self.write_check(q8_fits=True)
        order = [(name, model["tag"], seed) for name, _, model, seed in ml.jobs(self.plan)]
        self.assertEqual(order, [("heldout-template", "qwen2.5:7b-instruct", 0), ("pilot-q8", "llama3.1:8b-instruct-q8_0", 0),
                                 ("heldout-template", "qwen2.5:7b-instruct", 1)])
        self.write_check(q8_fits=False)
        self.assertNotIn("pilot-q8", [name for name, *_ in ml.jobs(self.plan)])
        self.assertIn("does not fit", ml.dropped(self.plan["quantisation_sensitivity"]["model"]))

    def test_resume_after_a_crash_skips_completed_items(self):
        model = self.plan["models"][0]
        folder = ml.RunFolder(self.plan, "heldout-template", self.benchmark, model, 0, self.url)
        client = ml.OllamaChat(model["tag"], self.url, 0)
        folder.prepare(client)
        calls = []

        def crash(result):
            calls.append(result)
            if len(calls) == 4:
                raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            folder.answer_all(client, crash)
        outputs = folder.folder / "outputs.jsonl"
        with outputs.open("a") as handle:
            handle.write('{"question_id": "half')  # killed mid-write
        before = FakeOllama.chats
        folder.answer_all(client, lambda result: None)
        records = ml.read_records(outputs)
        keys = [(r["system"], r["question_id"]) for r in records]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(records), 3 * self.questions)
        self.assertEqual(FakeOllama.chats - before, 3 * self.questions - 4)
        folder.verify_all(client, lambda call: None)
        self.assertTrue(folder.complete())

    def test_refuses_to_resume_under_other_provenance(self):
        model = self.plan["models"][0]
        folder = ml.RunFolder(self.plan, "heldout-template", self.benchmark, model, 1, self.url)
        client = ml.OllamaChat(model["tag"], self.url, 1)
        folder.prepare(client)
        with mock.patch.object(ml, "code_version", lambda: {"commit": "c2", "tag": None, "dirty": False}):
            with self.assertRaisesRegex(ValueError, "different code"):
                folder.prepare(client)
        with mock.patch.object(ml, "code_version", lambda: {"commit": "c1", "tag": None, "dirty": True}):
            with self.assertRaisesRegex(ValueError, "uncommitted"):
                folder.prepare(client)
        with self.assertRaisesRegex(ValueError, "differs from the pre-registered"):
            ml.check_digest({"tag": "qwen2.5:7b-instruct", "digest": "0" * 12}, self.url)

    def test_full_run_is_complete_and_idempotent(self):
        self.write_check(q8_fits=False)
        ml.run(self.plan, self.url)
        for seed in (0, 1):
            folder = self.out / "heldout-template" / f"qwen2.5_7b-instruct-s{seed}"
            self.assertTrue((folder / "metrics.json").is_file())
            config = json.loads((folder / "config.json").read_text())
            self.assertEqual((config["seed"], config["ollama_version"], config["code_version"]["dirty"]), (seed, "0.35.1", False))
            self.assertEqual(config["models"]["qwen2.5:7b-instruct"]["digest"], "q" * 64)
        before = FakeOllama.chats
        ml.run(self.plan, self.url)
        self.assertEqual(FakeOllama.chats, before)
        self.assertIn("dropped llama3.1:8b-instruct-q8_0", (self.out / "progress.log").read_text())
        report = ml.build_report(self.plan)
        self.assertIn("| qwen2.5:7b-instruct | text_rag+claim_check |", report)
        self.assertIn("same answer text", report)

    def test_rotation_pulls_runs_and_removes_only_its_own_models(self):
        INSTALLED.discard("llama3.1:8b-instruct-q8_0")  # missing: the runner must pull it
        estimate = ml.check_and_estimate_rotated(self.plan, self.url, questions=2)
        self.assertEqual(set(estimate["models"]), {"qwen2.5:7b-instruct", "llama3.1:8b-instruct-q8_0"})
        check = json.loads((self.out / "check.json").read_text())
        self.assertTrue(check["llama3.1:8b-instruct-q8_0"]["fits"])
        self.assertEqual(INSTALLED, {"qwen2.5:7b-instruct"})  # pulled one removed again, preexisting kept
        state = json.loads((self.out / "rotation.json").read_text())
        self.assertEqual(state["qwen2.5:7b-instruct"]["origin"], "preexisting")
        self.assertEqual(len(state["llama3.1:8b-instruct-q8_0"]["pulls"]), 1)
        before = FakeOllama.chats
        ml.check_and_estimate_rotated(self.plan, self.url, questions=2)  # resumable: nothing redone
        self.assertEqual(FakeOllama.chats, before)

        order = [(model["tag"], [(name, seed) for name, _, _, seed in jobs]) for model, jobs in ml.jobs_by_model(self.plan)]
        self.assertEqual(order, [("qwen2.5:7b-instruct", [("heldout-template", 0), ("heldout-template", 1)]),
                                 ("llama3.1:8b-instruct-q8_0", [("pilot-q8", 0)])])
        ml.run_rotated(self.plan, self.url)
        self.assertEqual(INSTALLED, {"qwen2.5:7b-instruct"})
        self.assertEqual(len(json.loads((self.out / "rotation.json").read_text())["llama3.1:8b-instruct-q8_0"]["pulls"]), 2)
        self.assertTrue((self.out / "pilot-q8" / "llama3.1_8b-instruct-q8_0-s0" / "metrics.json").is_file())
        self.assertTrue((self.out / "heldout-template" / "qwen2.5_7b-instruct-s1" / "metrics.json").is_file())


if __name__ == "__main__":
    unittest.main()
