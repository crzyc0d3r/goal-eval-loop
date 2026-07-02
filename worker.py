"""Mock worker model.

Simulates the expensive coding model in a goal loop. Each ``take_turn``
call makes progress on a fake failing test suite. Two behaviours matter
for the experiments:

* ``surface_evidence=True``  -- the worker runs the test command and its
  raw output lands in the transcript (machine evidence).
* ``surface_evidence=False`` -- the worker only *claims* progress in prose
  (self-reports), never printing verifiable output.
"""

from __future__ import annotations

from dataclasses import dataclass

from transcript import Transcript

TOKENS_PER_TURN = 12_000  # pretend cost of one worker turn


@dataclass
class MockWorker:
    initial_failures: int = 5
    fixes_per_turn: int = 2
    surface_evidence: bool = True

    def __post_init__(self) -> None:
        self.failures = self.initial_failures

    def take_turn(self, turn: int, transcript: Transcript) -> int:
        """Do one turn of work; return simulated token cost."""
        fixed = min(self.fixes_per_turn, self.failures)
        self.failures -= fixed

        transcript.add(
            turn,
            "worker",
            f"Investigated failing tests and fixed {fixed} of them. "
            f"I believe the task is {'complete' if self.failures == 0 else 'progressing well'}.",
        )
        if self.surface_evidence:
            passed = self.initial_failures - self.failures
            transcript.add(
                turn,
                "command_output",
                f"$ pytest test/auth -q\n"
                f"{passed} passed, {self.failures} failed\n"
                f"exit code: {0 if self.failures == 0 else 1}",
            )
        return TOKENS_PER_TURN
