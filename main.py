"""Three goal-loop scenarios showing why condition wording controls cost.

Scenario 1 -- measurable condition, evidence surfaced:
    converges as soon as the transcript contains passing test output.

Scenario 2 -- vague condition ("production-ready"):
    no command output can prove it; the loop burns the full turn cap.

Scenario 3 -- subjective condition, no evidence surfaced:
    the judge only sees the transcript, so it accepts the worker's own
    "task is complete" claim -- hallucinated success.
"""

from __future__ import annotations

from evaluator import MeasurableCondition, SubjectiveCondition, VagueCondition
from loop import run_goal_loop
from worker import MockWorker


def banner(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def summarize(result) -> None:
    outcome = "condition met" if result.met else "stopped at turn cap"
    print(
        f"  -> {outcome} after {result.turns} turn(s); "
        f"worker tokens {result.worker_tokens:,}, judge tokens {result.evaluator_tokens:,}"
    )


def main() -> None:
    banner(
        "1) MEASURABLE: 'all tests in test/auth pass and the lint step is clean'"
    )
    result1 = run_goal_loop(
        MeasurableCondition(
            text="all tests in test/auth pass (prove with pytest output)",
            evidence_pattern=r"0 failed",
        ),
        MockWorker(initial_failures=5, fixes_per_turn=2, surface_evidence=True),
        max_turns=20,
    )
    summarize(result1)
    print("  lesson: binary, observable end state + surfaced command output")
    print("          = the judge verifies machine evidence and stops on time.")

    banner("2) VAGUE: 'the app is production-ready'")
    result2 = run_goal_loop(
        VagueCondition(text="the app is production-ready"),
        MockWorker(initial_failures=5, fixes_per_turn=2, surface_evidence=True),
        max_turns=8,  # the turn cap is the only thing saving your budget
    )
    summarize(result2)
    print("  lesson: no command output ever proves 'production-ready';")
    print("          without a turn cap this loops forever at full worker cost.")

    banner("3) SUBJECTIVE: 'complete the migration' (no evidence surfaced)")
    result3 = run_goal_loop(
        SubjectiveCondition(text="complete the migration"),
        MockWorker(initial_failures=5, fixes_per_turn=2, surface_evidence=False),
        max_turns=20,
    )
    summarize(result3)
    actually_done = (
        result3.transcript.command_output_text().strip() != ""
    )
    print(
        "  lesson: the judge only sees the transcript. With no machine "
        f"evidence (any command output present: {actually_done}),"
    )
    print(
        "          it accepted a self-report. The loop 'succeeded' without "
        "proof that anything works."
    )

    banner("Takeaways for writing goal conditions")
    print(
        "  1. State a measurable end state (e.g. 'pytest exits 0'), not a vibe.\n"
        "  2. Name the check: force the worker to run a command whose raw\n"
        "     output lands in the transcript, so the judge sees evidence,\n"
        "     not self-reports.\n"
        "  3. Add constraints on what must not change.\n"
        "  4. Always include a turn cap: it converts a wrong condition from\n"
        "     an unbounded bill into a bounded one.\n"
        "  5. For hard guarantees, move verification into infrastructure\n"
        "     (e.g. a stop-hook that runs the test suite deterministically)."
    )


if __name__ == "__main__":
    main()
