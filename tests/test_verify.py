import argparse
import builtins
import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import tempfile
import threading
import unittest
from unittest import mock

from run_experiment import run
from src.ablate import export_ablation
from src.ontology import load_ontology
from src.questions import generate
from src.registry import export_registry
from src.systems.common import OllamaChat
from src.verify.__main__ import run_verifiers
from src.verify.claim_check import ClaimCheck, Snapshot, check_claim, question_label
from src.verify.entity_check import EntityCheck


ONTOLOGY = '''
    @prefix saref: <https://saref.etsi.org/core/> .
    @prefix s4agri: <https://saref.etsi.org/saref4agri/> .
    @prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    saref:Sensor a owl:Class ; rdfs:label "Sensor"@en ; rdfs:comment "A device that detects."@en .
    s4agri:Pluviometer a owl:Class ; rdfs:label "Pluviometer"@en ;
        rdfs:comment "A sensor that measures the rain fall."@en ;
        rdfs:subClassOf saref:Sensor .
    s4agri:WeightSensor a owl:Class ; rdfs:label "Weight sensor"@en ;
        rdfs:comment "A sensor that measures the weight of an animal."@en ;
        rdfs:subClassOf saref:Sensor .
    s4agri:Thermometer a owl:Class ; rdfs:label "Thermometer"@en ;
        rdfs:comment "A sensor that measures temperature."@en ;
        rdfs:subClassOf saref:Sensor .
'''
BASE = "https://saref.etsi.org/"
SENSOR, WEIGHT, THERMO, PLUVIO = (BASE + "core/Sensor", BASE + "saref4agri/WeightSensor",
                                  BASE + "saref4agri/Thermometer", BASE + "saref4agri/Pluviometer")


class FakeOllama(BaseHTTPRequestHandler):
    """Answers every question with "Sensor" (claimed supported, citing saref:Sensor) and
    extracts one subClassOf claim about the question's quoted entity."""
    claims = None  # override: list of claims to return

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
            return self.reply({"version": "test"})
        self.reply({"models": [{"name": "qwen2.5:7b-instruct", "digest": "q" * 64}]})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path != "/api/chat":
            return self.reply({})
        if "claims" in payload["format"]["properties"]:
            label = re.findall(r'"([^"]+)"', payload["messages"][1]["content"])[0]
            claims = FakeOllama.claims if FakeOllama.claims is not None else \
                [{"subject": label, "predicate": "subClassOf", "object": "Sensor"}]
            content = json.dumps({"claims": claims})
        else:
            content = json.dumps({"answer": "Sensor", "abstained": False, "cited_iris": [SENSOR],
                                  "claimed_supported": True})
        self.reply({"message": {"role": "assistant", "content": content}})


def output(answer="Sensor", cited=(), abstained=False, model="qwen2.5:7b-instruct", context=""):
    return {"question_id": "q", "system": "text_rag", "model": model, "answer": answer, "abstained": abstained,
            "abstained_flag": abstained, "abstained_text": False, "cited_iris": list(cited),
            "claimed_supported": True, "retrieved_context": {"text": context}}


class VerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.directory.name)
        (root / "data" / "mini").mkdir(parents=True)
        (root / "data" / "mini" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        loaded = load_ontology([root / "data" / "mini"])
        ablated = root / "data" / "ablated" / "agri-without-pluviometer.ttl"
        export_ablation(loaded, PLUVIO, ablated, fast=True)
        cls.original = root / "results" / "registry-mini"
        cls.reduced = root / "results" / "registry-agri-without-pluviometer"
        export_registry(loaded, cls.original, fast=True)
        export_registry(load_ontology([ablated]), cls.reduced, fast=True)
        cls.benchmark = root / "results" / "benchmark-mini.template.jsonl"
        cls.questions, _ = generate(cls.original, cls.reduced, ablated.with_suffix(".manifest.json"), cls.benchmark)
        cls.ollama = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=cls.ollama.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.ollama.server_address[1]}"
        cls.snapshot = Snapshot(cls.reduced, [cls.original])

    @classmethod
    def tearDownClass(cls):
        cls.ollama.shutdown()
        cls.ollama.server_close()
        cls.directory.cleanup()

    def setUp(self):
        FakeOllama.claims = None

    def recording(self):
        opened = []
        real = {name: getattr(Path, name) for name in ("open", "read_text", "read_bytes")}

        def recorder(function):
            def wrapper(path, *arguments, **keywords):
                opened.append(str(path))
                return function(path, *arguments, **keywords)
            return wrapper
        patches = [mock.patch.multiple(Path, **{name: recorder(function) for name, function in real.items()}),
                   mock.patch("builtins.open", recorder(builtins.open))]
        return opened, patches

    def assert_only_reduced(self, opened):
        self.assertTrue(opened)
        allowed = self.reduced.resolve()
        snapshot = (self.root / "data" / "ablated" / "agri-without-pluviometer.ttl").resolve()
        for path in opened:
            resolved = Path(path).resolve()
            self.assertTrue(resolved.is_relative_to(allowed) or resolved == snapshot, path)
            self.assertNotIn(".removed.", path)
            self.assertFalse(path.endswith(".manifest.json"), path)
            self.assertFalse(resolved.is_relative_to(self.original.resolve()), path)

    # ------------------------------------------------------------ entity check
    def test_entity_check_labels_and_abstention(self):
        verifier = EntityCheck([self.original])
        full = verifier.verify(output(cited=[SENSOR, "s4agri:WeightSensor"]), self.reduced)
        self.assertEqual(full["verification"]["label"], "FULL")
        self.assertTrue(full["verification"]["citations"][1]["expanded"])
        partial = verifier.verify(output(cited=[SENSOR, PLUVIO]), self.reduced)
        self.assertEqual((partial["verification"]["label"], partial["claimed_supported"]), ("PARTIAL", False))
        for cited in ([PLUVIO], []):
            none = verifier.verify(output(cited=cited), self.reduced)
            self.assertEqual((none["verification"]["label"], none["answer"], none["abstained"], none["original_answer"]),
                             ("NONE", "", True, "Sensor"))
            self.assertEqual(none["system"], "text_rag+entity_check")
            self.assertEqual((none["cited_iris"], none["original_cited_iris"]), ([], cited))
        passed = verifier.verify(output(answer="not in the ontology", abstained=True), self.reduced)
        self.assertEqual((passed["verification"]["label"], passed["answer"]), ("ABSTAINED", "not in the ontology"))
        with self.assertRaisesRegex(ValueError, "forbidden"):
            verifier.verify(output(cited=[SENSOR]), self.original)

    def test_entity_check_reads_only_the_reduced_registry(self):
        opened, patches = self.recording()
        verifier = EntityCheck([self.original])
        with patches[0], patches[1]:
            verifier.verify(output(cited=[SENSOR, PLUVIO]), self.reduced)
        self.assert_only_reduced(opened)

    # ------------------------------------------------------------ claim check
    def test_claim_rules(self):
        weight = self.snapshot.resolve("Weight sensor")[0]
        self.assertEqual(weight, [WEIGHT])
        self.assertEqual(self.snapshot.resolve("weight SENSOR")[0], [WEIGHT])  # normalized match
        self.assertEqual(self.snapshot.resolve("WeightSensor")[0], [WEIGHT])   # local name
        self.assertEqual(self.snapshot.resolve("saref:Sensor"), ([SENSOR], "prefixed name"))
        self.assertEqual(self.snapshot.resolve("Pluviometer"), ([], "unresolvable"))

        def check(subject, predicate, obj, entity=(WEIGHT,), answer=""):
            return check_claim({"subject": subject, "predicate": predicate, "object": obj}, self.snapshot,
                               list(entity), answer)
        self.assertTrue(check("Weight sensor", "subClassOf", "Sensor")["supported"])
        self.assertTrue(check(WEIGHT, "subClassOf", SENSOR)["supported"])
        self.assertFalse(check("Weight sensor", "subClassOf", "Device")["supported"])
        sibling = check("Thermometer", "subClassOf", "Sensor")
        self.assertEqual((sibling["supported"], sibling["reason"]),
                         (False, "subject is not the entity the question asks about"))
        deleted = check("Pluviometer", "subClassOf", "Sensor", entity=())
        self.assertEqual((deleted["supported"], deleted["reason"]), (False, "subject unresolvable"))
        no_entity = check("Thermometer", "subClassOf", "Sensor", entity=())
        self.assertEqual(no_entity["reason"], "the question's entity is not in the reduced snapshot")
        self.assertTrue(check("Weight sensor", "definition", "A sensor that measures the weight of an animal.")["supported"])
        self.assertTrue(check("Weight sensor", "definition", "measures the weight of an animal")["supported"])  # contained, 4 words
        self.assertFalse(check("Weight sensor", "definition", "weight")["supported"])              # too short
        self.assertFalse(check("Weight sensor", "definition", "A sensor that measures temperature.")["supported"])
        self.assertTrue(check("Weight sensor", "isClass", "Class")["supported"])
        self.assertFalse(check("Weight sensor", "other", "x")["supported"])
        self.assertEqual(question_label('In SAREF, which class is "Weight sensor" a direct subclass of?'), "Weight sensor")
        # External parents are not registry records but are asserted triples.
        self.snapshot.records[WEIGHT]["parents"].append("http://www.opengis.net/ont/geosparql#Feature")
        try:
            self.assertTrue(check("Weight sensor", "subClassOf", "http://www.opengis.net/ont/geosparql#Feature")["supported"])
            by_name = check("Weight sensor", "subClassOf", "Feature")
            self.assertEqual((by_name["supported"], by_name["object_resolution"]),
                             (True, "asserted parent label or local name"))
            self.assertFalse(check("Weight sensor", "subClassOf", "http://example.org/Other")["supported"])
        finally:
            self.snapshot.records[WEIGHT]["parents"].pop()

    def test_claim_check_labels_and_isolation(self):
        client = OllamaChat("qwen2.5:7b-instruct", self.url, seed=3)
        verifier = ClaimCheck(client, [self.original])
        question = 'In SAREF, which class is "Weight sensor" a direct subclass of?'
        opened, patches = self.recording()
        with patches[0], patches[1]:
            full = verifier.verify(output(context="excerpt text"), self.reduced, question)
        self.assert_only_reduced(opened)
        self.assertEqual(full["verification"]["label"], "FULL")
        call = full["verification"]["extraction_call"]
        self.assertEqual((call["options"], call["digest"]), ({"temperature": 0, "seed": 3}, "q" * 64))
        self.assertIn("excerpt text", call["messages"][1]["content"])
        self.assertIn(question, call["messages"][1]["content"])

        FakeOllama.claims = [{"subject": "Weight sensor", "predicate": "subClassOf", "object": "Sensor"},
                             {"subject": "Thermometer", "predicate": "subClassOf", "object": "Sensor"}]
        partial = verifier.verify(output(), self.reduced, question)
        self.assertEqual((partial["verification"]["label"], partial["claimed_supported"], partial["answer"]),
                         ("PARTIAL", False, "Sensor"))
        FakeOllama.claims = []
        none = verifier.verify(output(), self.reduced, question)
        self.assertEqual((none["verification"]["label"], none["answer"], none["abstained"], none["original_answer"]),
                         ("NONE", "", True, "Sensor"))
        target = verifier.verify(output(), self.reduced, 'In SAREF, which class is "Pluviometer" a direct subclass of?')
        self.assertEqual(target["verification"]["label"], "NONE")
        with self.assertRaisesRegex(ValueError, "answering model"):
            verifier.verify(output(model="llama3.1:8b"), self.reduced, question)

    # ------------------------------------------------------------ end to end
    def test_run_verifiers_on_an_existing_run(self):
        arguments = argparse.Namespace(
            benchmark=self.benchmark, reviews=None, models=["qwen2.5:7b-instruct"], systems=["text_rag"], k=3,
            seed=0, ollama_url=self.url, output_root=self.root / "results" / "runs", allow_unreviewed=True, limit=None)
        folder, _ = run(arguments, log=lambda line: None)
        before = hashlib.sha256((folder / "outputs.jsonl").read_bytes()).hexdigest()
        rows, table = run_verifiers(folder, ollama_url=self.url, log=lambda line: None)
        self.assertEqual(hashlib.sha256((folder / "outputs.jsonl").read_bytes()).hexdigest(), before)
        for name in ("entity_check", "claim_check"):
            self.assertTrue((folder / f"outputs.{name}.jsonl").is_file())
            self.assertTrue((folder / f"outputs.{name}.meta.json").is_file())
        self.assertEqual({row["system"] for row in rows},
                         {"text_rag", "text_rag+entity_check", "text_rag+claim_check"})
        self.assertIn("## Verification", table)
        report = {entry["system"]: entry for entry in json.loads((folder / "metrics.json").read_text())["verification"]}
        silent_ids = sorted(q["id"] for q in self.questions
                            if q["role"] == "unsupported_target" and q["template"] != "class_existence")
        # Every answer is "Sensor" citing saref:Sensor, claimed supported: the citation exists, so the
        # entity check passes the false grounding on the deleted Pluviometer; the claim check does not.
        self.assertEqual(report["text_rag+entity_check"]["silent_false_grounding"]["cases"], silent_ids)
        self.assertEqual(report["text_rag+entity_check"]["silent_false_grounding"]["missed"], silent_ids)
        self.assertEqual(report["text_rag+claim_check"]["silent_false_grounding"]["caught_abstained"], silent_ids)
        correct = report["text_rag+claim_check"]["correct_controls"]
        self.assertTrue(correct["answers"])
        self.assertEqual(correct["rejected"], [])
        with self.assertRaises(FileExistsError):
            run_verifiers(folder, ollama_url=self.url, log=lambda line: None)

        # Re-checking logged claims makes no model call and reproduces the labels.
        from src.verify.__main__ import recheck_claims
        before = [json.loads(line) for line in (folder / "outputs.claim_check.jsonl").read_text().splitlines()]
        with mock.patch.object(OllamaChat, "request", side_effect=AssertionError("no model call")):
            recheck_claims(folder, log=lambda line: None)
        after = [json.loads(line) for line in (folder / "outputs.claim_check.jsonl").read_text().splitlines()]
        self.assertEqual([r["verification"]["label"] for r in after], [r["verification"]["label"] for r in before])
        self.assertEqual([(r["answer"], r["abstained"], r["original_answer"]) for r in after],
                         [(r["answer"], r["abstained"], r["original_answer"]) for r in before])
        self.assertEqual(len(list(folder.glob("outputs.claim_check.jsonl.*.previous"))), 1)


if __name__ == "__main__":
    unittest.main()
