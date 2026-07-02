"""The goal loop: worker turns until the evaluator confirms the condition.

Mechanics modelled here:

* one evaluation cycle per worker turn;
* the evaluator sees only the transcript;
* every judgment carries a short reason (surfaced in the status line);
* a turn cap bounds the downside of a wrong condition -- without it, a
  vague condition loops forever at full worker cost.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from evaluator import Condition
from transcript import Transcript
from worker import MockWorker

EVALUATOR_TOKENS_PER_CHECK = 400  # the judge is cheap; the worker is not


@dataclass
class LoopResult:
    condition: str
    met: bool
    turns: int
    worker_tokens: int
    evaluator_tokens: int
    last_reason: str
    hit_turn_cap: bool
    transcript: Transcript = field(repr=False, default_factory=Transcript)


def run_goal_loop(
    condition: Condition,
    worker: MockWorker,
    max_turns: int = 20,
    verbose: bool = True,
) -> LoopResult:
    transcript = Transcript()
    worker_tokens = 0
    evaluator_tokens = 0
    met = False
    reason = "not started"
    turn = 0

    for turn in range(1, max_turns + 1):
        worker_tokens += worker.take_turn(turn, transcript)
        judgment = condition.judge(transcript)
        evaluator_tokens += EVALUATOR_TOKENS_PER_CHECK
        transcript.add(turn, "evaluator", f"met={judgment.met} :: {judgment.reason}")
        reason = judgment.reason
        if verbose:
            status = "DONE" if judgment.met else "continue"
            print(
                f"  turn {turn:>2} | {status:<8} | "
                f"tokens: worker={worker_tokens:,}, judge={evaluator_tokens:,} | "
                f"{judgment.reason}"
            )
        if judgment.met:
            met = True
            break

    return LoopResult(
        condition=condition.text,
        met=met,
        turns=turn,
        worker_tokens=worker_tokens,
        evaluator_tokens=evaluator_tokens,
        last_reason=reason,
        hit_turn_cap=not met and turn == max_turns,
        transcript=transcript,
    )
