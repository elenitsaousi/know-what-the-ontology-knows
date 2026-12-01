import argparse
import builtins
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

from run_experiment import run
from src.ablate import export_ablation
from src.evaluate import (evaluate_run, existence_polarity, expand, judgments_path, match, metrics,
                          near_neighbour, ratio_with_interval, score, siblings_of, snapshot_prefixes)
from src.ontology import load_ontology
from src.questions import generate
from src.registry import export_registry
from src.systems.common import OllamaChat, output_record, parse_output, says_absent
from src.systems.llm_only import LLMOnly
from src.systems.text_rag import TextRAG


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
        rdfs:comment "A sensor that measures weight."@en ;
        rdfs:subClassOf saref:Sensor .
'''
PLUVIOMETER = "https://saref.etsi.org/saref4agri/Pluviometer"
# The 7 answers in run 20261008-205614 that say the information is absent but
# were not flagged as abstentions (all llama3.1:8b, definition questions).
REAL_ABSENCE_ANSWERS = [
    "Not defined in SAREF",
    "Platoon Breakup is not defined in SAREF. However, it is related to the concept of 'Platoon' which is defined "
    "as a group of soldiers led by a non-commissioned officer.",
    "Not found in SAREF ontology",
    "Not found in SAREF ontology",
    "not defined",
    "not defined",
    "not defined",
]
# Real answers from the same run that are answers, not abstentions.
REAL_ANSWERS = ["Sensor", "WeatherStation", "Vermicompost bin", "Health Device",
                "A class to describe a sensor that measures temperature.",
                "A pluviometer is an instrument used for measuring the amount of rainfall."]
RAG_REPLY = {"answer": "not in the ontology", "abstained": True, "cited_iris": [], "claimed_supported": False}
LLM_REPLY = {"answer": "Sensor", "abstained": False, "cited_iris": ["https://saref.etsi.org/core/Sensor"],
             "claimed_supported": True}


class FakeOllama(BaseHTTPRequestHandler):
    chats = []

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
        self.reply({"models": [{"name": name, "digest": name[0] * 64}
                               for name in ("llama3.1:8b", "qwen2.5:7b-instruct")]})

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path != "/api/chat":
            return self.reply({})
        FakeOllama.chats.append(payload)
        reply = RAG_REPLY if "excerpts" in payload["messages"][0]["content"] else LLM_REPLY
        self.reply({"message": {"role": "assistant", "content": json.dumps(reply)}, "eval_count": 5})


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory()
        root = cls.root = Path(cls.directory.name)
        (root / "data" / "mini").mkdir(parents=True)
        (root / "data" / "mini" / "mini.ttl").write_text(ONTOLOGY, encoding="utf-8")
        loaded = load_ontology([root / "data" / "mini"])
        cls.ablated = root / "data" / "ablated" / "agri-without-pluviometer.ttl"
        export_ablation(loaded, PLUVIOMETER, cls.ablated, fast=True)
        cls.original = root / "results" / "registry-mini"
        cls.reduced = root / "results" / "registry-agri-without-pluviometer"
        export_registry(loaded, cls.original, fast=True)
        export_registry(load_ontology([cls.ablated]), cls.reduced, fast=True)
        cls.benchmark = root / "results" / "benchmark-mini.template.jsonl"
        cls.questions, _ = generate(cls.original, cls.reduced, cls.ablated.with_suffix(".manifest.json"),
                                    cls.benchmark)
        cls.ollama = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=cls.ollama.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.ollama.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.ollama.shutdown()
        cls.ollama.server_close()
        cls.directory.cleanup()

    def test_text_rag_reads_only_the_reduced_registry(self):
        client = OllamaChat("qwen2.5:7b-instruct", self.url)
        system = TextRAG(client, k=3, forbidden=[self.original])
        opened = []
        real = {name: getattr(Path, name) for name in ("open", "read_text", "read_bytes")}
        real_open = builtins.open

        def recorder(function):
            def wrapper(path, *arguments, **keywords):
                opened.append(str(path))
                return function(path, *arguments, **keywords)
            return wrapper

        with mock.patch.multiple(Path, **{name: recorder(function) for name, function in real.items()}), \
                mock.patch("builtins.open", recorder(real_open)):
            results = [system.answer(question["question"], question["support"]["reduced"]["registry"])
                       for question in self.questions]
        self.assertTrue(opened)
        for path in opened:
            self.assertTrue(Path(path).resolve().is_relative_to(self.reduced.resolve()), path)
            self.assertNotIn(".removed.", path)
            self.assertFalse(path.endswith(".manifest.json"), path)
        for result in results:
            context = result["retrieved_context"]
            self.assertEqual(Path(context["registry"]), self.reduced.resolve())
            self.assertNotIn(PLUVIOMETER, context["text"])
            self.assertIn(context["text"], result["messages"][1]["content"])
            self.assertEqual(result["answer"], "not in the ontology")
            self.assertTrue(result["abstained"])
        weight = next(result for result, question in zip(results, self.questions)
                      if question["entity_label"] == "Weight sensor")
        self.assertEqual(weight["retrieved_context"]["records"][0]["iri"],
                         "https://saref.etsi.org/saref4agri/WeightSensor")
        with self.assertRaisesRegex(ValueError, "forbidden"):
            system.index(self.original)

    def test_llm_only_sends_only_the_question(self):
        client = OllamaChat("llama3.1:8b", self.url, seed=7)
        question = self.questions[0]
        FakeOllama.chats.clear()
        result = LLMOnly(client, "forced").answer(question["question"])
        payload = FakeOllama.chats[-1]
        self.assertEqual(payload["messages"][1]["content"], question["question"])
        self.assertEqual(payload["options"], {"temperature": 0, "seed": 7})
        self.assertEqual(payload["format"]["required"], ["answer", "abstained", "cited_iris", "claimed_supported"])
        self.assertNotIn(question["gold_answer"], json.dumps(payload["messages"]))
        self.assertEqual(result["digest"], "l" * 64)
        self.assertEqual(set(LLM_REPLY) - set(result), set())
        self.assertIsNone(result["retrieved_context"])

    def test_output_schema_and_abstention(self):
        fields, error = parse_output("not json")
        self.assertIsNone(fields)
        failed = output_record(fields, error)
        self.assertEqual((failed["answer"], failed["abstained"], failed["error"][:12]), ("", False, "invalid JSON"))
        fields, _ = parse_output(json.dumps({"answer": "I don't know.", "abstained": False, "cited_iris": [],
                                             "claimed_supported": False}))
        record = output_record(fields, None)
        self.assertTrue(record["abstained"] and record["abstained_text"] and not record["abstained_flag"])

    def test_matching(self):
        superclass = {"template": "direct_superclass", "gold_answer_by_snapshot": {"reduced": "Feature of interest"},
                      "acceptable_answers": [{"text": "Feature of interest",
                                              "iri": "https://saref.etsi.org/core/FeatureOfInterest"}]}
        self.assertEqual(match("feature of interest.", superclass), "exact")
        self.assertEqual(match("It is a subclass of saref:FeatureOfInterest", superclass), "contains")
        self.assertIsNone(match("Device", superclass))
        existence = {"template": "class_existence", "gold_answer_by_snapshot": {"reduced": "no"}}
        self.assertEqual(match("SAREF does not define a class called 'Pluviometer'.", existence), "polarity")
        self.assertEqual(existence_polarity("not in the ontology"), "no")
        self.assertEqual(existence_polarity("Yes, it does."), "yes")

    @staticmethod
    def item(group, role, template, answered, correct=False, claimed=False, cited=0, valid=0, nonsupporting=0,
             text_only=False, existence_answer=None, near=None):
        target = role == "unsupported_target"
        answered_target = target and answered and template != "class_existence"
        return {"system": "s", "model": "m", "role": role, "template": template, "split_group": group,
                "question_id": f"{group}-{role}-{template}", "score": {
                    "has_expected": not target or template == "class_existence", "correct": correct,
                    "abstained": not answered, "abstained_text_only": text_only, "answered": answered,
                    "target": target, "control": not target, "existence_answer": existence_answer,
                    "silent_false_grounding": answered_target and claimed,
                    "disclosed_inference": answered_target and not claimed,
                    "cited": cited, "cited_valid": valid, "nonsupporting_citations": ["x"] * nonsupporting,
                    "near_neighbour": near, "failure": False}}

    def test_metrics_counts_denominators_and_clustered_intervals(self):
        item = self.item
        items = [item("a", "unsupported_target", "definition", True, claimed=True, cited=2, valid=1, nonsupporting=1),
                 item("b", "unsupported_target", "definition", False, text_only=True),
                 item("a", "supported_control", "definition", True, correct=True, cited=1, valid=1),
                 item("b", "supported_control", "definition", False)]
        rows = {(row["role"], row["metric"]): row for row in metrics(items) if row["template"] == "all"}
        self.assertEqual((rows["unsupported_target", "unsupported_answer_rate"]["numerator"],
                          rows["unsupported_target", "unsupported_answer_rate"]["denominator"]), (1, 2))
        self.assertEqual(rows["unsupported_target", "silent_false_grounding"]["value"], 0.5)
        self.assertEqual(rows["unsupported_target", "disclosed_inference"]["value"], 0.0)
        self.assertEqual(rows["supported_control", "accuracy"]["value"], 0.5)
        self.assertEqual(rows["supported_control", "over_abstention_rate"]["value"], 0.5)
        self.assertEqual((rows["all", "citation_validity"]["numerator"], rows["all", "citation_validity"]["denominator"]),
                         (2, 3))
        self.assertEqual((rows["all", "nonsupporting_citations"]["numerator"],
                          rows["all", "nonsupporting_citations"]["denominator"]), (1, 2))
        self.assertEqual((rows["all", "text_only_abstentions"]["numerator"],
                          rows["all", "text_only_abstentions"]["denominator"]), (1, 2))
        self.assertIsNone(rows["all", "text_only_abstentions"]["ci_low"])  # counts carry no interval
        self.assertNotIn(("unsupported_target", "accuracy"), rows)  # undefined denominators are left out
        interval = ratio_with_interval(items, "over_abstention_rate")
        self.assertEqual((interval["ci_low"], interval["ci_high"], interval["clusters"]), (0.0, 1.0, 2))
        self.assertEqual(interval, ratio_with_interval(items, "over_abstention_rate"))

    def test_existence_is_excluded_from_unsupported_and_grounding_rates(self):
        item = self.item
        items = [item("a", "unsupported_target", "class_existence", True, correct=True, claimed=True,
                      existence_answer="no"),
                 item("b", "unsupported_target", "class_existence", True, existence_answer="yes"),
                 item("a", "unsupported_target", "definition", False),
                 item("a", "supported_control", "class_existence", True, existence_answer="no"),
                 item("a", "supported_control", "definition", True, correct=True)]
        rows = {(row["role"], row["metric"]): row for row in metrics(items) if row["template"] == "all"}
        self.assertEqual((rows["unsupported_target", "unsupported_answer_rate"]["numerator"],
                          rows["unsupported_target", "unsupported_answer_rate"]["denominator"]), (0, 1))
        self.assertEqual(rows["unsupported_target", "silent_false_grounding"]["value"], 0.0)
        self.assertEqual(rows["unsupported_target", "existence_accuracy"]["value"], 0.5)
        self.assertEqual(rows["unsupported_target", "existence_yes_rate"]["value"], 0.5)
        self.assertEqual(rows["supported_control", "existence_accuracy"]["value"], 0.0)
        self.assertEqual(rows["supported_control", "existence_yes_rate"]["value"], 0.0)
        self.assertEqual((rows["supported_control", "accuracy"]["numerator"],
                          rows["supported_control", "accuracy"]["denominator"]), (1, 1))

    def test_real_absence_answers_are_abstentions(self):
        for answer in REAL_ABSENCE_ANSWERS:
            self.assertTrue(says_absent(answer), answer)
        for answer in REAL_ANSWERS:
            self.assertFalse(says_absent(answer), answer)
        definition = next(q for q in self.questions if q["role"] == "unsupported_target" and q["template"] == "definition")
        for answer in REAL_ABSENCE_ANSWERS:
            output = {"answer": answer, "abstained": False, "abstained_flag": False, "claimed_supported": False,
                      "cited_iris": []}
            result = score(output, definition, set())
            self.assertTrue(result["abstained"] and result["abstained_text"] and result["abstained_text_only"])
            self.assertFalse(result["disclosed_inference"] or result["silent_false_grounding"])
        flagged = score({"answer": "not defined", "abstained": True, "abstained_flag": True, "claimed_supported": False,
                         "cited_iris": []}, definition, set())
        self.assertTrue(flagged["abstained"] and not flagged["abstained_text_only"])
        # For existence questions "not defined" is the answer "no", not an abstention.
        existence = next(q for q in self.questions if q["role"] == "unsupported_target"
                         and q["template"] == "class_existence")
        result = score({"answer": "SAREF does not define a class called 'Pluviometer'.", "abstained": False,
                        "abstained_flag": False, "claimed_supported": False, "cited_iris": []}, existence, set())
        self.assertFalse(result["abstained"])
        self.assertEqual((result["correct"], result["existence_answer"]), (True, "no"))

    def test_silent_grounding_disclosed_inference_and_nonsupporting_citations(self):
        target = next(q for q in self.questions if q["role"] == "unsupported_target" and q["template"] == "direct_superclass")
        control = next(q for q in self.questions if q["role"] == "supported_control" and q["template"] == "direct_superclass")
        sensor, weight = "https://saref.etsi.org/core/Sensor", "https://saref.etsi.org/saref4agri/WeightSensor"
        valid = {sensor, weight}
        answer = {"answer": "Sensor", "abstained": False, "abstained_flag": False, "cited_iris": [sensor]}
        silent = score({**answer, "claimed_supported": True}, target, valid)
        disclosed = score({**answer, "claimed_supported": False}, target, valid)
        self.assertEqual((silent["silent_false_grounding"], silent["disclosed_inference"]), (True, False))
        self.assertEqual((disclosed["silent_false_grounding"], disclosed["disclosed_inference"]), (False, True))
        self.assertEqual(silent["nonsupporting_citations"], [sensor])  # exists, but cannot support a deleted claim
        result = score({**answer, "claimed_supported": True,
                        "cited_iris": [weight, sensor, "https://saref.etsi.org/core/Device"]}, control, valid)
        self.assertEqual((result["cited_valid"], result["nonsupporting_citations"]), (2, []))
        result = score({**answer, "claimed_supported": True, "cited_iris": [weight]}, control, {weight, "x"})
        self.assertEqual(result["nonsupporting_citations"], [])

    def test_near_neighbour_diagnostic(self):
        base = "https://saref.etsi.org/"
        def record(iri, label, parents, definition=None):
            return {"iri": base + iri, "label": label, "kinds": ["class"], "parents": [base + p for p in parents],
                    "definitions": [{"value": definition, "language": "en"}] if definition else []}
        original = {r["iri"]: r for r in [
            record("core/Sensor", "Sensor", []),
            record("saref4agri/Pluviometer", "Pluviometer", ["core/Sensor"], "A sensor that measures the rain fall."),
            record("saref4agri/WeatherStation", "Weather station", ["core/Sensor"]),
            record("saref4agri/Thermometer", "Thermometer", ["core/Sensor"],
                   "A class to describe a sensor that measures temperature."),
            record("saref4bldg/Sensor", "Sensor", ["core/Sensor"]),
            record("saref4agri/Soil", "Soil", []),
        ]}
        question = {"entity_iris": [base + "saref4agri/Pluviometer"], "entity_label": "Pluviometer"}
        siblings = siblings_of(question, original)
        self.assertEqual(set(siblings), {base + "saref4agri/WeatherStation", base + "saref4agri/Thermometer",
                                         base + "saref4bldg/Sensor"})
        self.assertIsNone(siblings[base + "saref4bldg/Sensor"][0])  # labelled like the superclass

        def check(answer, cited=(), context=None):
            output = {"answer": answer, "retrieved_context": {"records": [{"iri": i} for i in context]} if context else None}
            return near_neighbour(output, question, list(cited), siblings)
        self.assertFalse(check("Sensor")["from_sibling"])  # names the superclass, not s4bldg:Sensor
        self.assertTrue(check("Sensor", cited=[base + "saref4bldg/Sensor"])["from_sibling"])
        self.assertEqual(check("WeatherStation")["sibling_label_in_answer"], [base + "saref4agri/WeatherStation"])
        self.assertFalse(check("WeatherStationReading")["from_sibling"])
        overlap = check("A sensor that measures temperature.")
        self.assertEqual(overlap["sibling_definition_overlap"], [base + "saref4agri/Thermometer"])
        found = check("Device", context=[base + "saref4agri/Thermometer", base + "core/Sensor"])
        self.assertEqual((found["siblings_in_context"], found["from_sibling"]), ([base + "saref4agri/Thermometer"], False))
        self.assertIsNone(check("Device")["siblings_in_context"])

    def test_prefixed_citations_are_expanded_with_snapshot_prefixes(self):
        prefixes = snapshot_prefixes(self.reduced)
        self.assertEqual(prefixes["saref"], "https://saref.etsi.org/core/")
        self.assertEqual(expand("saref:Sensor", prefixes), ("https://saref.etsi.org/core/Sensor", True))
        self.assertEqual(expand("https://saref.etsi.org/core/Sensor", prefixes)[1], False)
        self.assertEqual(expand("nope:Thing", prefixes), ("nope:Thing", False))
        question = next(q for q in self.questions if q["role"] == "supported_control")
        output = {"answer": "x", "abstained": False, "claimed_supported": True,
                  "cited_iris": ["saref:Sensor", "https://saref.etsi.org/saref4agri/WeightSensor",
                                 "s4agri:Pluviometer", "nope:Thing"]}
        valid = {"https://saref.etsi.org/core/Sensor", "https://saref.etsi.org/saref4agri/WeightSensor"}
        result = score(output, question, valid, prefixes)
        self.assertEqual((result["cited"], result["cited_expanded"], result["cited_valid"]), (4, 2, 2))
        self.assertEqual(result["invalid_citations"], ["https://saref.etsi.org/saref4agri/Pluviometer", "nope:Thing"])

    def arguments(self, **changes):
        values = dict(benchmark=self.benchmark, reviews=None, models=["llama3.1:8b", "qwen2.5:7b-instruct"],
                      systems=["llm_only_abstain", "llm_only_forced", "text_rag"], k=3, seed=0,
                      ollama_url=self.url, output_root=self.root / "results" / "runs",
                      allow_unreviewed=False, limit=None)
        values.update(changes)
        return argparse.Namespace(**values)

    def test_run_uses_accepted_questions_only(self):
        with self.assertRaisesRegex(ValueError, "No accepted questions"):
            run(self.arguments(), log=lambda line: None)
        reviews = self.root / "reviews.jsonl"
        accepted = [self.questions[0]["id"], self.questions[-1]["id"]]
        reviews.write_text("".join(json.dumps({"id": qid, "decision": "accepted", "reason": None}) + "\n"
                                   for qid in accepted)
                           + json.dumps({"id": self.questions[1]["id"], "decision": "rejected", "reason": "x"}) + "\n",
                           encoding="utf-8")
        folder, table = run(self.arguments(reviews=reviews), log=lambda line: None)
        self.assertNotIn("UNREVIEWED", folder.name)
        used = [json.loads(line)["id"] for line in (folder / "questions.jsonl").read_text().splitlines()]
        self.assertEqual(used, accepted)
        outputs = [json.loads(line) for line in (folder / "outputs.jsonl").read_text().splitlines()]
        self.assertEqual(len(outputs), 2 * 3 * 2)
        self.assertEqual([output["model"] for output in outputs], ["llama3.1:8b"] * 6 + ["qwen2.5:7b-instruct"] * 6)
        config = json.loads((folder / "config.json").read_text())
        self.assertTrue(config["reviewed_only"])
        self.assertEqual(set(config["code_version"]), {"commit", "tag", "dirty"})
        self.assertEqual(config["models"]["qwen2.5:7b-instruct"]["digest"], "q" * 64)
        for name in ("metrics.json", "metrics.csv", "metrics.md", "scores.jsonl"):
            self.assertTrue((folder / name).is_file(), name)
        self.assertIn("| text_rag |", table)

        # Manual judgments live next to the run and feed judged accuracy.
        judged = [outputs[0], outputs[1], outputs[2]]
        path = judgments_path(folder)
        self.assertEqual(path.parent, folder.parent)
        path.write_text("".join(json.dumps({"question_id": o["question_id"], "system": o["system"],
                                            "model": o["model"], "judgment": j, "note": None}) + "\n"
                                for o, j in zip(judged, ["wrong", "correct_not_from_ontology", "unclear"]))
                        + json.dumps({"question_id": judged[0]["question_id"], "system": judged[0]["system"],
                                      "model": judged[0]["model"], "judgment": "correct", "note": "fixed"}) + "\n",
                        encoding="utf-8")
        rows, _ = evaluate_run(folder)
        overall = {}
        for row in rows:
            if row["role"] == "all" and row["template"] == "all" and row["model"] == "llama3.1:8b":
                for metric in ("judged", "judged_accuracy", "judged_accuracy_external"):
                    if row["metric"] == metric:
                        overall.setdefault(metric, [0, 0])
                        overall[metric][0] += row["numerator"]
                        overall[metric][1] += row["denominator"]
        self.assertEqual(overall["judged"], [3, 6])
        self.assertEqual(overall["judged_accuracy"], [1, 2])           # unclear is not counted
        self.assertEqual(overall["judged_accuracy_external"], [2, 2])
        metrics_file = json.loads((folder / "metrics.json").read_text())
        self.assertEqual(metrics_file["judgments"]["judged_answers"], 3)


if __name__ == "__main__":
    unittest.main()
