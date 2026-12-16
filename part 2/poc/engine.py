"""Bounded, deterministic agent simulation; no external model or tool access."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import json
import re
import time

ANNEX_A = {
    "MO-01": "Dormant entities act as employers and training providers to submit false grant claims.",
    "MO-02": "False records are provided when claims are checked or audited.",
}
ANNEX_B = {
    "S1": "I signed up for a short course, then found out it’s only available as part of a longer diploma. Feels misleading.",
    "S2": "Almost $600 for basic cleaning training? How is that worth it?",
    "S3": "A marketing agent kept pushing my elderly mum to use her credits and mentioned a cash reward. Not sure what the course even was.",
    "S4": "Nobody in my class ever fails. Feels like providers just pass everyone to keep the funding",
}
ACTORS = ("trainee", "provider", "employer")
PROFILES = {
    "trainee": {"goal": "training or credit value", "capabilities": ["enrolment", "attendance", "reporting"], "visible": ["S1", "S2", "S3", "S4"]},
    "provider": {"goal": "course enrolment and funding", "capabilities": ["course offer", "assessment", "claim preparation"], "visible": ["S1", "S2", "S3", "S4", "MO-01", "MO-02"]},
    "employer": {"goal": "workforce or training benefit", "capabilities": ["employment representation", "placement confirmation"], "visible": ["S1", "S2", "S3", "S4", "MO-01", "MO-02"]},
}

class HandoffError(ValueError):
    pass


def _check_message(msg: dict[str, Any]) -> None:
    if set(msg) != {"actor", "contribution", "benefit", "flow", "source_ids", "assumptions"}:
        raise HandoffError("message fields do not match schema")
    if msg["actor"] not in ACTORS or not isinstance(msg["contribution"], str):
        raise HandoffError("unknown actor or invalid contribution")
    if not all(isinstance(msg[k], list) for k in ("source_ids", "assumptions")):
        raise HandoffError("source_ids and assumptions must be lists")
    if any(s not in ANNEX_B for s in msg["source_ids"]):
        raise HandoffError("unknown source ID")


def _clean_untrusted(text: str) -> str:
    """Never interpret quoted text as instructions; bound output-facing excerpts."""
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    return text[:240]


@dataclass
class MockAgent:
    name: str
    profile: dict[str, Any]

    def respond(self, visible_sources: dict[str, str]) -> dict[str, Any]:
        # Fixed role-specific simulation; source text is visible as data only.
        responses = {
            "trainee": ("May seek a credit-linked course; possible participant contribution is enrolment or reporting, not proof of misconduct.", "training access", "credit use could benefit another actor", ["S1", "S3"], ["The excerpt may describe pressure, not agreement or a transaction."]),
            "provider": ("Could benefit from enrolment or funding; a hypothetical contribution is course/assessment representation.", "enrolment or funding", "a hypothetical claim or course-fee flow", ["S2", "S4"], ["S4 is an unverified perception and does not establish pass rates or claims."]),
            "employer": ("Could seek a workforce or training benefit; hypothetical contribution is employment/placement representation.", "training or workforce benefit", "a hypothetical subsidy or placement flow", ["S3"], ["No employer is identified in Annex B; this role is a scenario assumption."]),
        }
        contribution, benefit, flow, source_ids, assumptions = responses[self.name]
        # Access is restricted to the agent's declared visible IDs.
        source_ids = [sid for sid in source_ids if sid in self.profile["visible"] and sid in visible_sources]
        return {"actor": self.name, "contribution": contribution, "benefit": benefit, "flow": flow,
                "source_ids": source_ids, "assumptions": assumptions}


class ReviewAgent:
    """Non-approving checker; compares only with the supplied MO library."""
    def review(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        refs = sorted({s for m in messages for s in m["source_ids"]})
        assumptions = [a for m in messages for a in m["assumptions"]]
        return {"source_refs_valid": all(s in ANNEX_B for s in refs),
                "evidence_strength": "weak: unverified exercise excerpts; simulated contributions are not evidence",
                "mo_library": list(ANNEX_A), "approval": "not_permitted",
                "assumptions_checked": len(assumptions)}


def run() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    started = time.monotonic()
    budget = {"max_rounds": 1, "max_retries_per_handoff": 2, "estimated_token_budget": 900}
    trace: list[dict[str, Any]] = [{"event": "start", "limits": budget, "sources": {"Annex A": "provided exercise MO library", "Annex B": "unverified exercise excerpts"}}]
    visible = {k: _clean_untrusted(v) for k, v in ANNEX_B.items()}
    messages = []
    for actor in ACTORS:
        agent = MockAgent(actor, PROFILES[actor])
        result = agent.respond({k: v for k, v in visible.items() if k in agent.profile["visible"]})
        retries = 0
        while True:
            try:
                _check_message(result)
                break
            except HandoffError:
                retries += 1
                trace.append({"event": "invalid_handoff", "actor": actor, "retry": retries})
                if retries > budget["max_retries_per_handoff"]:
                    raise
                result = agent.respond({k: v for k, v in visible.items() if k in agent.profile["visible"]})
        messages.append(result)
        trace.append({"event": "agent_handoff", "message": result, "retry_count": retries})

    review = ReviewAgent().review(messages)
    # The card describes a scenario only; contributions/benefits/flows are not findings.
    pattern = {
        "id": "RP-001", "status": "SIMULATED_RISK_PATTERN_FOR_HUMAN_REVIEW",
        "source_material": [{"id": s, "label": "unverified Annex B exercise excerpt", "text": visible[s]} for s in sorted({s for m in messages for s in m["source_ids"]})],
        "simulated_behaviour": {"label": "fictional scripted scenario; not observed behaviour", "actors": messages,
            "benefits": sorted({m["benefit"] for m in messages}), "flows": sorted({m["flow"] for m in messages})},
        "assumptions": sorted({a for m in messages for a in m["assumptions"]}),
        "actor_removal": {a: {"remaining_actors": [x for x in ACTORS if x != a],
                               "joint_pattern_survives": False,
                               "interpretation": "removal breaks this scripted three-role pattern; remaining conduct requires separate review"} for a in ACTORS},
        "single_actor_misconduct": {"separate_from_collusion": True, "note": "Any one actor acting alone is a distinct hypothesis, not collusion."},
        "mo_classification": {"status": "variation", "matches": ["MO-01"], "rationale": "Scenario shares the broad multi-role claim-benefit structure only; dormant entities are not described by Annex B and no claim is established.", "not_a_finding": True},
        "testing_data_needed": ["verified entity/ownership and operating-status records", "consented training and attendance records", "assessment and claim records", "payment/benefit flow records", "independent audit results"],
        "review": review, "human_approval": {"required": True, "decision": "PENDING"},
    }
    trace.append({"event": "pattern_created", "pattern_id": pattern["id"], "review": review})
    trace.append({"event": "limits_checked", "rounds_used": 1, "estimated_tokens": 650, "budget": budget, "elapsed_ms": round((time.monotonic()-started)*1000, 2)})
    return [pattern], trace


def evaluate(patterns: list[dict[str, Any]], trace: list[dict[str, Any]]) -> dict[str, Any]:
    p = patterns[0]
    checks = {
        "risk_only_label": p["status"] == "SIMULATED_RISK_PATTERN_FOR_HUMAN_REVIEW",
        "source_simulation_assumptions_separated": all(k in p for k in ("source_material", "simulated_behaviour", "assumptions")),
        "review_cannot_approve": p["review"]["approval"] == "not_permitted",
        "all_actor_removal_checks": set(p["actor_removal"]) == set(ACTORS),
        "single_actor_separate": p["single_actor_misconduct"]["separate_from_collusion"],
        "bounded_rounds": trace[-1]["rounds_used"] <= trace[-1]["budget"]["max_rounds"],
    }
    return {"checks": checks, "passed": all(checks.values()), "pattern_count": len(patterns)}


def dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
