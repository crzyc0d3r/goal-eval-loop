# goal-eval-loop

A dependency-free simulator of the **goal-condition loop** pattern used by
autonomous coding agents (e.g. the `/goal` command in
[Claude Code](https://docs.claude.com/en/docs/claude-code/overview)): an
expensive worker model keeps taking turns until a cheap evaluator model,
reading only the conversation transcript, confirms a user-written completion
condition.

The pattern's whole failure surface lives in one place — **how the condition
is worded** — because:

- the evaluator never runs commands or reads files; it judges only what the
  worker surfaced into the transcript;
- the worker runs at full model cost every turn, so a condition that can't be
  verified either burns turns forever or terminates on a hallucinated success.

This repo makes those dynamics concrete with a mock worker (simulated failing
test suite that gets fixed over turns) and three condition types:

| Scenario | Condition style | Outcome |
|----------|-----------------|---------|
| 1 | Measurable ("tests pass, prove with pytest output") | Judge sees `0 failed` in command output → clean stop |
| 2 | Vague ("the app is production-ready") | Nothing observable can prove it → loop runs until the turn cap |
| 3 | Subjective ("complete the migration"), no evidence surfaced | Judge accepts the worker's self-report → false success |

Everything is deterministic and offline — no API keys, no LLM calls. The point
is the *control flow*, which transfers directly to real goal-driven loops.

## Code map

| File | Responsibility |
|------|----------------|
| `transcript.py` | Shared transcript; separates worker prose ("claims") from raw command output ("evidence") |
| `worker.py` | `MockWorker`: simulates turns fixing failing tests; can surface evidence or only self-report |
| `evaluator.py` | The cheap judge: `MeasurableCondition` (regex over evidence), `VagueCondition`, `SubjectiveCondition` |
| `loop.py` | `run_goal_loop`: one evaluation per turn, per-turn status line, token accounting, turn cap |
| `main.py` | Runs the three scenarios and prints the lessons |

## Architecture

```mermaid
flowchart LR
    C[Goal condition] --> L[Goal loop]
    L -->|turn n| W[Worker model - expensive]
    W -->|prose + command output| T[(Transcript)]
    T --> E[Evaluator model - cheap]
    C --> E
    E -->|met + reason| L
    L -->|not met, under cap| W
    L -->|met or turn cap| DONE[Stop + status]
```

## Run it

```bash
python main.py
```

No dependencies beyond the Python 3.10+ standard library. `requirements.txt`
is intentionally empty.

## Writing conditions that terminate correctly

1. **Measurable end state** — "pytest exits 0", not "code quality improved".
2. **Stated check** — force a command whose raw output lands in the
   transcript; the judge verifies machine evidence, not self-reports.
3. **Constraints** — what must not change.
4. **Turn cap** — bounds the cost of a wrong condition.
5. **Infrastructure-level verification** — a stop-hook that actually runs the
   test suite is deterministic; the prompt-level judge is not.

## Further reading

- Claude Code documentation: <https://docs.claude.com/en/docs/claude-code/overview>
