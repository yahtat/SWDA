from pathlib import Path
import json
from .engine import run, evaluate, dumps

root = Path(__file__).resolve().parents[1]
patterns, trace = run()
result = evaluate(patterns, trace)
if not result["passed"]:
    raise SystemExit("Evaluation failed")
(root / "samples" / "patterns.json").write_text(dumps(patterns) + "\n", encoding="utf-8")
(root / "traces").mkdir(exist_ok=True)
(root / "traces" / "latest.json").write_text(dumps({"trace": trace, "evaluation": result}) + "\n", encoding="utf-8")
print(f"PASS: {result['pattern_count']} risk pattern; trace: traces/latest.json")
