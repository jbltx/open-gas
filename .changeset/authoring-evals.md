---
'ugas': patch
---

[Added] `evals/authoring/`: thirteen tasks that measure whether an agent can author entities that are valid and behave as asked. Each task has the prompt the agent is given, a hand-written reference solution, and checks written in the core conformance format, so an engine runtime can grade the same output with the same expectations. `scripts/run_authoring_evals.py` grades a set of working directories in five stages (files, schema, references, required entities, behaviour) without calling a model; `scripts/test_authoring_evals.py` re-authors each reference the way its task is easy to get wrong and requires the grader to reject it. No agent result is recorded yet.
