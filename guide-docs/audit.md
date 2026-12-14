# Module 6 Audit Trail

## Start, 2026-12-14T06:20:57Z
**Student said:** "```

<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```"
**Done:** Read the project structure, existing evals, and test requirements. Created guide-docs structure.
**Decision:** Starting Discover phase with requirements questions.

## Requirements questions answered, 2026-12-14T06:25:39Z
**Student said:** "I've answered all of the questions, please continue"
**Done:** Student answered all four questions with option A (keep scope minimal, exactly as specified).
**Decision:** Proceeding to write requirements.md.

## Requirements approved, 2026-12-14T06:28:19Z
**Student said:** "approved"
**Done:** Wrote requirements.md with 4 functional requirements and 4 guardrails, verified against checklist.
**Decision:** Requirements approved. Moving to execution plan.

## Execution plan approved, 2026-12-14T06:31:16Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md showing only evals/scenarios.yaml will change by adding two cases.
**Decision:** Execution plan approved. Moving to code generation plan.

## Code generation plan approved, 2026-12-14T06:33:10Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 9 checkboxed steps to add the two cases and run all tests.
**Decision:** Code generation plan approved. Starting code implementation.

## Code and test run complete, 2026-12-14T06:52:32Z
**Student said:** "could you fix the mcp issue?" then "can you resolve the failure?"
**Done:** Added two cases to evals/scenarios.yaml. Found and fixed IndentationError in handbook_search.py that was breaking MCP server. All tests pass: 3/3 Module 6 tests, 62/62 total tests, 14/14 eval cases in replay mode. Wrote test report with real output.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-14T06:56:19Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md and audit.md. Ready to stage files and check for keys.
**Decision:** Staging files for commit.
