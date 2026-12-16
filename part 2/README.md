# Collusion-risk PoC

A deterministic, standard-library-only multi-agent simulation. It produces hypothetical risk patterns for human review—not allegations, findings, or approvals. Annex B excerpts are unverified and treated only as weak source cues.

## Run

Python 3.11+; no dependency installation is needed. One-command setup/check/sample generation: `make setup`. Regression only: `python -m unittest discover -s tests -v`. The simulation writes JSON trace(s) under `traces/`.

Human approval is a separate explicit CLI step: `python -m poc.approve <pattern-id> --decision <approve|reject> --reviewer <name>`. Approval records a human decision only; it does not turn a simulation into a factual finding.

See [Design note](DESIGN.md), [architecture](ARCHITECTURE.md), and [sample output](samples/patterns.json).
