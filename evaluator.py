"""Mock evaluator (the cheap judge model).

The evaluator reads ONLY the transcript and returns (met, reason). It
models three condition styles:

* ``MeasurableCondition`` -- compiled to a regex over *command output*.
  The judge checks machine evidence, so it can neither be fooled by
  self-reports nor stall when evidence is present.
* ``VagueCondition`` -- e.g. "the app is production-ready". No command
  output can ever prove it, so the judge never says done: the loop burns
  turns until the cap.
* ``SubjectiveCondition`` -- e.g. "complete the migration". Nothing
  concrete to verify, so a credulous judge accepts the worker's own
  claim of completion: hallucinated success.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from transcript import Transcript


@dataclass
class Judgment:
    met: bool
    reason: str


class Condition:
    text: str

    def judge(self, transcript: Transcript) -> Judgment:  # pragma: no cover
        raise NotImplementedError


@dataclass
class MeasurableCondition(Condition):
    """Met only when the evidence regex matches raw command output."""

    text: str
    evidence_pattern: str  # e.g. r"0 failed" or r"exit code: 0"

    def judge(self, transcript: Transcript) -> Judgment:
        evidence = transcript.command_output_text()
        if re.search(self.evidence_pattern, evidence):
            return Judgment(True, f"command output matches '{self.evidence_pattern}'")
        return Judgment(
            False,
            "no command output yet satisfies "
            f"'{self.evidence_pattern}'; keep working",
        )


@dataclass
class VagueCondition(Condition):
    """Nothing observable can prove it, so it is never met."""

    text: str

    def judge(self, transcript: Transcript) -> Judgment:
        return Judgment(
            False,
            f"condition '{self.text}' names no observable check; "
            "nothing in the transcript can prove it",
        )


@dataclass
class SubjectiveCondition(Condition):
    """A credulous judge accepts the worker's self-report."""

    text: str

    def judge(self, transcript: Transcript) -> Judgment:
        claims = transcript.worker_claims_text().lower()
        if "complete" in claims:
            return Judgment(
                True,
                "worker states the task is complete; accepting self-report "
                "(no machine evidence was required or checked)",
            )
        return Judgment(False, "worker has not yet claimed completion")
