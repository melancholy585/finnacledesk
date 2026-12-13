# Module 3b Audit Trail

## Start, 2026-12-13T07:00:27Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the G.U.I.D.E. workflow, module checklist, existing handler.py that calls both functions we'll implement, model_tools.py helpers, and locked test file. Examined LangGraph version pinned to 1.2.16.
**Decision:** Starting Module 3b. This module adds a guard that blocks privacy violations before any AI call, and an agent loop that lets the model decide which tools to call, with a 4-call limit to prevent runaway costs.


## Requirements - Questions Answered, 2026-12-13T07:06:39Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Student answered all 6 questions, choosing all recommended options (A for all).
**Decision:** Proceeding to write requirements.md with the confirmed choices: case-insensitive staff ID matching with word boundaries, helpful refusal messages, edge routing to tool step or end, calling all tools in sequence, and conversation state as a list of Content objects.


## Requirements - Approval, 2026-12-13T07:08:31Z
**Student said:** "approved"
**Done:** Wrote requirements.md with 6 functional requirements (FR1-FR6) covering guard pattern matching, refusal logic, agent loop structure, 4-call limit, and return format, plus 3 code-enforced guardrails (G1-G3).
**Decision:** Requirements approved. Moving to Execution Plan stage.


## Execution Plan - Approval, 2026-12-13T07:11:09Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md specifying changes to guard.py and agent.py only, testing approach (pytest, manual ask.py commands, check.py), and what we won't build (conversation memory, questions back, allow-list).
**Decision:** Execution plan approved. Moving to Code Generation Plan stage.


## Code Generation Plan - Approval, 2026-12-13T07:15:21Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 47 steps: Part 1 implements the guard with regex pattern matching (steps 1-7), Part 2 implements the agent with StateGraph, model step, tool step, routing edge, and graph execution (steps 8-43), plus verification steps (44-47).
**Decision:** Code generation plan approved. Moving to Code and Test Run stage.


## Code and Test Run, 2026-12-13T07:29:47Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."
**Done:** Implemented guard.py with regex pattern matching (steps 1-7) and agent.py with LangGraph StateGraph (steps 8-43). All pytest tests passed (12/12). Manual verification: E012 meal limit query cites FIN-001, E017 claim status mentions only EXP-0033, E017 asking about E012's claims is refused with no AI/tool steps. check.py shows 8/8 passed.
**Decision:** Code and test run complete. Proceeding to Finish stage with git operations.


## Finish, 2026-12-13T07:30:58Z
**Student said:** (commit request approved)
**Done:** Updated guide-state.md and audit.md. Key check on staged files found no API keys. Committed 8 files with message "Module 3b: the guard and the agent".
**Decision:** Module 3b complete. The guard blocks privacy violations before any AI call, and the agent loops between model and tools with a 4-call limit to prevent runaway costs.
