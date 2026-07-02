"""Conversation transcript shared between worker and evaluator.

The central design constraint of goal-driven agent loops: the evaluator
never runs commands or reads files itself. It only sees the transcript.
If evidence isn't printed into the transcript, it doesn't exist as far as
the judge is concerned.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Entry:
    turn: int
    role: str  # "worker" | "command_output" | "evaluator"
    text: str


@dataclass
class Transcript:
    entries: list[Entry] = field(default_factory=list)

    def add(self, turn: int, role: str, text: str) -> None:
        self.entries.append(Entry(turn, role, text))

    def full_text(self) -> str:
        return "\n".join(f"[{e.role}] {e.text}" for e in self.entries)

    def command_output_text(self) -> str:
        """Only machine evidence: raw command output the worker surfaced."""
        return "\n".join(
            e.text for e in self.entries if e.role == "command_output"
        )

    def worker_claims_text(self) -> str:
        """Only the worker's own prose (self-reports)."""
        return "\n".join(e.text for e in self.entries if e.role == "worker")
