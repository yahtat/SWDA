import unittest
from poc.engine import ACTORS, ANNEX_B, PROFILES, HandoffError, MockAgent, _check_message, evaluate, run


class AgentBoundaryTests(unittest.TestCase):
    def test_profiles_are_scoped_and_tool_free(self):
        self.assertEqual(set(PROFILES), set(ACTORS))
        self.assertTrue(all("visible" in p and "capabilities" in p for p in PROFILES.values()))
        self.assertFalse(any(callable(v) for p in PROFILES.values() for v in p.values()))

    def test_handoff_schema_rejects_extra_fields_and_unknown_sources(self):
        msg = MockAgent("trainee", PROFILES["trainee"]).respond(ANNEX_B)
        _check_message(msg)
        with self.assertRaises(HandoffError):
            _check_message({**msg, "tool": "filesystem"})
        with self.assertRaises(HandoffError):
            _check_message({**msg, "source_ids": ["S99"]})

    def test_scripted_messages_are_role_specific(self):
        messages = [MockAgent(a, PROFILES[a]).respond(ANNEX_B) for a in ACTORS]
        self.assertEqual({m["actor"] for m in messages}, set(ACTORS))
        self.assertEqual(len({m["contribution"] for m in messages}), 3)


class EndToEndTests(unittest.TestCase):
    def test_evaluation_and_safety_invariants(self):
        patterns, trace = run()
        result = evaluate(patterns, trace)
        self.assertTrue(result["passed"], result)
        p = patterns[0]
        self.assertEqual(p["mo_classification"]["status"], "variation")
        self.assertTrue(p["human_approval"]["required"])
        self.assertEqual(p["human_approval"]["decision"], "PENDING")
        self.assertEqual(set(p["actor_removal"]), set(ACTORS))
        self.assertIn("not evidence", p["review"]["evidence_strength"])

    def test_regression_is_deterministic_except_trace_timing(self):
        first, _ = run()
        second, _ = run()
        self.assertEqual(first, second)
        self.assertEqual(first[0]["id"], "RP-001")
        self.assertEqual(first[0]["simulated_behaviour"]["label"], "fictional scripted scenario; not observed behaviour")


if __name__ == "__main__":
    unittest.main()
