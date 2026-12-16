# Architecture

```mermaid
flowchart LR
  A[Annex A: MO library] --> O
  B[Annex B: unverified excerpts] --> S[Input sanitizer / source labels] --> O[Orchestrator]
  O -->|fixed, scoped message| T[Trainee mock]
  O -->|fixed, scoped message| P[Provider mock]
  O -->|fixed, scoped message| E[Employer mock]
  T -->|schema-checked response| O
  P -->|schema-checked response| O
  E -->|schema-checked response| O
  O -->|bounded pattern draft| R[Review mock: source, assumptions, MO match]
  R -->|schema-checked handoff; no approval| O
  O -->|risk cards + actor-removal checks| H[Human review / approval gate]
  O --> TR[JSON trace store]
  TR --> V[Evaluation + regression harness]
```

Control path: one simulation round, fixed in-memory actor profiles and facts, validated JSON handoffs, two retries maximum per invalid response, fixed turn/cost budget. Agents have no tools, network, filesystem, or shared unrestricted state. Only the orchestrator reads the provided Annex fixtures and writes traces. Human review is external to the automated pipeline.
