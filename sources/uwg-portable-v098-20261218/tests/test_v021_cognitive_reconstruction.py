import unittest

from worldgraph import RuntimeEngine
from worldgraph.contracts import stable_identifier
from worldgraph.runtime import RuntimeContext


class V021CognitiveReconstructionTests(unittest.TestCase):
    def setUp(self):
        self.engine = RuntimeEngine(":memory:")
        self.ctx = RuntimeContext(self.engine.store, "v021-test")

    def tearDown(self):
        self.engine.close()

    def _prop(self, source, subject, predicate, obj, locator, sid=None, oid=None):
        record = {"id": stable_identifier("test-prop", source, locator), "source_id": source,
                  "subject": subject, "predicate": predicate, "object_value": obj,
                  "subject_concept_id": sid or "", "object_concept_id": oid or "",
                  "language": "en", "source_locator": locator, "conditions": [],
                  "context": {"reference_status": "not_applicable"}, "epistemic_status": "asserted_in_source"}
        self.engine.store.put_node(record, "semantic_proposition")
        return record

    def test_named_noun_phrase_is_not_treated_as_unresolved_reference(self):
        named = self._prop("s", "Earth", "contains", "water", "sentence:1:token:1")
        pronoun = self._prop("s", "It", "contains", "water", "sentence:2:token:1")
        out = self.engine.registry.invoke("semantics.detect_references_v021", self.ctx,
                                          {"proposition_ids": [named["id"], pronoun["id"]]})
        self.assertEqual([x["proposition_id"] for x in out["results"]], [pronoun["id"]])

    def test_loss_becomes_persistent_problem_and_source_is_preserved(self):
        concept = stable_identifier("test-concept", "groundwater")
        self.engine.store.put_node({"id": concept, "label": "groundwater"}, "concept")
        source_prop = self._prop("s", "Groundwater", "flows", "slowly", "sentence:1:token:1", sid=concept)
        unresolved = self._prop("s", "It", "moves", "slowly", "sentence:2:token:1")
        ingested = self.engine.registry.invoke("cognitive.problems.ingest_losses", self.ctx,
            {"loss_register": {"excluded_or_unresolved": [{"proposition_id": unresolved["id"], "reason": "unresolved_reference"}]}})
        issue_id = ingested["created_ids"][0]
        result = self.engine.registry.invoke("cognitive.reconstruct", self.ctx, {"problem_id": issue_id})
        self.assertIn(result["status"], {"CANDIDATE_RECONSTRUCTION", "AMBIGUOUS", "UNRESOLVED"})
        self.assertIsNotNone(self.engine.store.get_node(unresolved["id"]))
        issue = self.engine.store.get_node(issue_id)
        self.assertEqual(issue["state"], result["status"])

    def test_unrelated_candidate_is_hard_filtered(self):
        record = self._prop("s", "It", "flows", "water", "sentence:2:token:1")
        gap = self.engine.registry.invoke("cognitive.problems.ingest_losses", self.ctx,
            {"loss_register": {"excluded_or_unresolved": [{"proposition_id": record["id"], "reason": "unresolved_reference"}]}})
        result = self.engine.registry.invoke("cognitive.reconstruct", self.ctx, {"problem_id": gap["created_ids"][0]})
        self.assertIsNone(result["reconstructed_proposition"])


if __name__ == "__main__":
    unittest.main()
