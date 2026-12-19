import unittest
from types import SimpleNamespace
from unittest.mock import patch

from ai_engine.memory import recall


class FakeHindsight:
    def __init__(self, records):
        self.records = records
        self.calls = 0
    def recall(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(results=self.records)


def mem(text, document_id=None, context=None):
    return SimpleNamespace(text=text, document_id=document_id, context=context)


PAYMENT = """Incident ID: INC-101
Service: Payment API
Symptoms: database connection pool exhausted during peak traffic
Root cause: maximum pool size was too small for concurrent requests
Resolution: pool size was adjusted and verified using connection metrics"""
AUTH = """Incident ID: INC-201
Service: Authentication Service
Symptoms: authentication requests return intermittent HTTP 503 during peak traffic
Root cause: upstream worker saturation confirmed by service metrics
Resolution: worker capacity was corrected and recovery was verified"""


class MemoryEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.known = ["Payment API", "Authentication Service"]
        self.patch = patch.object(recall, "_known_services", return_value=self.known)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_payment_history_is_same_service_and_unique(self):
        client = FakeHindsight([
            mem(PAYMENT, "incidentiq-inc-101"),
            mem(PAYMENT.replace("during peak traffic", "during peak traffic."), "incidentiq-inc-101"),
        ])
        result = recall.recall_memory_evidence(client, "Service: Payment API\nDatabase connection pool timeouts under peak traffic")
        self.assertEqual(result["unique_incident_count"], 1)
        self.assertEqual(result["groups"][0]["label"], "SAME-SERVICE")
        self.assertEqual(result["removed"]["duplicates"], 1)

    def test_auth_incident_marks_payment_history_cross_service(self):
        client = FakeHindsight([mem(PAYMENT, "incidentiq-inc-101")])
        result = recall.recall_memory_evidence(client, "Service: Authentication Service\nIntermittent HTTP 503 errors during peak traffic")
        self.assertEqual(result["groups"][0]["label"], "CROSS-SERVICE")
        self.assertEqual(result["current_service"], "Authentication Service")

    def test_distinct_snippets_same_incident_are_preserved(self):
        extra = "Incident ID: INC-101\nService: Payment API\nDiagnostic finding: database pool wait time increased sharply under concurrent payment requests."
        client = FakeHindsight([mem(PAYMENT, "incidentiq-inc-101"), mem(extra, "incidentiq-inc-101")])
        result = recall.recall_memory_evidence(client, "Service: Payment API\nPayment database pool wait timeouts under concurrent requests")
        self.assertEqual(result["unique_incident_count"], 1)
        self.assertEqual(len(result["groups"][0]["snippets"]), 2)

    def test_test_dummy_empty_and_irrelevant_memories_are_filtered(self):
        client = FakeHindsight([
            mem(" "),
            mem("Synthetic validation scenario for test incident 1234 with dummy memory data."),
            mem("Placeholder memory with no useful incident information and no diagnostic evidence."),
            mem("Unrelated printer firmware update caused a paper feed problem in office equipment."),
        ])
        result = recall.recall_memory_evidence(client, "Service: Payment API\nDatabase connection pool timeout during payment requests")
        self.assertEqual(result["groups"], [])
        self.assertGreaterEqual(result["removed"]["invalid_or_test"], 3)
        self.assertGreaterEqual(result["removed"]["irrelevant"], 1)

    def test_no_useful_history_returns_empty_without_writes(self):
        client = FakeHindsight([])
        result = recall.recall_memory_evidence(client, "Service: Authentication Service\nLogin requests intermittently return HTTP 503")
        self.assertEqual(result["groups"], [])
        self.assertEqual(result["unique_incident_count"], 0)
        self.assertEqual(client.calls, 1)

    def test_unidentified_memories_are_pooled_not_counted_as_incidents(self):
        one = "Payment API database pool wait time increased during concurrent checkout requests and caused timeouts."
        two = "Payment API database connection saturation appeared during concurrent checkout requests and caused delays."
        client = FakeHindsight([mem(one, context="service: Payment API"), mem(two, context="service: Payment API")])
        result = recall.recall_memory_evidence(client, "Service: Payment API\nDatabase pool saturation during checkout requests")
        self.assertEqual(result["unique_incident_count"], 0)
        self.assertLessEqual(len(result["groups"]), 1)

    def test_legacy_function_returns_list_of_strings(self):
        client = FakeHindsight([mem(PAYMENT, "incidentiq-inc-101")])
        result = recall.recall_relevant_memories(client, "Service: Payment API\nDatabase pool exhausted during peak traffic")
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(item, str) for item in result))
        self.assertIn("[SAME-SERVICE]", result[0])


    def test_analyzer_no_history_still_calls_groq_and_keeps_response_contract(self):
        import sys
        from unittest.mock import Mock
        sys.modules.setdefault("hindsight_client", SimpleNamespace(Hindsight=Mock()))
        sys.modules.setdefault("groq", SimpleNamespace(Groq=Mock()))
        from ai_engine import incident_analyzer

        class FakeHindsightClient(FakeHindsight):
            def close(self):
                pass

        class FakeGroq:
            def __init__(self):
                self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
                self.closed = False
            def create(self, **kwargs):
                self.messages = kwargs["messages"]
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Useful analysis from current incident."))])
            def close(self):
                self.closed = True

        hindsight_client = FakeHindsightClient([])
        groq_client = FakeGroq()
        with patch.object(incident_analyzer, "get_hindsight_client", return_value=hindsight_client), \
             patch.object(incident_analyzer, "get_groq_client", return_value=groq_client):
            result = incident_analyzer.analyze_incident("Service: Authentication Service\nLogin requests return HTTP 503")

        self.assertEqual(set(result), {"incident", "historical_memories", "analysis"})
        self.assertEqual(result["historical_memories"], [])
        self.assertIn("Useful analysis", result["analysis"])
        self.assertIn("no useful historical evidence", groq_client.messages[1]["content"].lower())
        self.assertIn("Historical similarity alone can never justify HIGH", groq_client.messages[0]["content"])


if __name__ == "__main__":
    unittest.main()
