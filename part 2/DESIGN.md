# Design note

## Scope and profiles

- Trainee: incentives—accessible training/credit value; capabilities—enrolment, attendance, reporting; sees S1–S4 only.
- Provider: incentives—enrolment and funding; capabilities—course offer, assessment, claim preparation; sees same excerpt fixture and MO labels.
- Employer: incentives—workforce/training benefit; capabilities—employment/placement representation; sees same fixture and MO labels.
- Review: checks source labels, assumptions, evidence strength, actor-removal, and similarity to MO-01/02. It cannot approve or access outside references.

Profiles are role-level prompts for fictional scripted mocks, not claims about people or organizations. Messages pass through fixed schemas; no agent can call tools or access arbitrary data. Untrusted excerpts are quoted as source text and cannot change code, policy, roles, or instructions.

## Output and controls

Pattern cards separate source cues, simulated contributions, and assumptions; state actors, benefits/flows, actor-removal results, single-actor alternatives, evidence strength, MO status, and data needed for real testing. Annex B is unverified and weak; no excerpt is treated as evidence. Annex A contains only two observed MO descriptions. A match is “variation” or “new,” not a confirmed event. Human review is mandatory; the CLI decision is an administrative handoff, never automated approval.

Schemas reject extra fields, unknown actors, and missing labels. Orchestrator imposes one round, bounded retries, fixed scripted responses, and a tiny estimated-token budget. Trace entries record inputs by source ID, messages, validation/retry events, patterns, evaluation, and limits; no personal identifiers are introduced.

## Evaluation and trade-offs

Agent tests verify role scope, fixed response shapes, and safe treatment of untrusted text. End-to-end tests verify schema, source/simulation/assumption separation, actor-removal, MO classification, limits, and stable regression IDs. Standard-library-only mocks make tests repeatable; they do not measure real model accuracy.

Actor roles make distinct incentives and contribution/removal checks inspectable, unlike a single agent’s blended rationale. The cost is coordination overhead and the risk that scripted messages create artificial agreement. Mitigations: fixed prompts/messages, no emergent model calls, weak-evidence labels, counterfactual removal, and human review. Outputs are risk patterns for triage only—not accusations, facts, or legal conclusions.
