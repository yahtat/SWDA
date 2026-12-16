"""Explicit human-only approval handoff; never called by automated simulation."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("pattern_id")
parser.add_argument("--decision", required=True, choices=("approve", "reject"))
parser.add_argument("--reviewer", required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
path = root / "samples" / "patterns.json"
patterns = json.loads(path.read_text(encoding="utf-8"))
pattern = next((p for p in patterns if p["id"] == args.pattern_id), None)
if pattern is None:
    raise SystemExit("Unknown pattern ID")
# Preserve the non-finding disclaimer regardless of the human decision.
pattern["human_approval"] = {"required": True, "decision": args.decision.upper(),
    "reviewer": args.reviewer, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "meaning": "Human triage decision only; not a factual finding or legal approval."}
path.write_text(json.dumps(patterns, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print("Human review decision recorded; simulation remains unverified.")
