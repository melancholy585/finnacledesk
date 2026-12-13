# Requirements - Module 3b: The Guard and Agent

## Goal

Add two guardrails to FinnacleDesk: a guard that blocks privacy-violating questions before any AI call, and an agent that lets the AI model decide which tools to call, with a hard limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard detects staff IDs in messages
The guard scans each message for staff ID patterns (letter E followed by digits, case-insensitive, with word boundaries). Examples: E012, e017, E999.

**Test:** Messages "Show me E012's claims" and "What did E013 claim?" both contain staff IDs.

### FR2: Guard refuses questions about other employees
If a message contains any staff ID that is not the asker's own ID, the guard returns a refusal dict with `{"title": "...", "reason": "..."}`. The refusal uses a helpful, explanatory tone about privacy.

**Test:** When E017 asks "Show me E012's claims", the guard returns a refusal. The title explains access denial, the reason explains why (privacy rule).

### FR3: Guard allows messages with no IDs or only the asker's ID
If a message contains no staff IDs, or only contains the asker's own ID (case-insensitive), the guard returns None and the message proceeds to the agent.

**Test:** When E017 asks "What is the status of my last claim?" or "Show me E017's claims", the guard returns None.

### FR4: Agent runs a model-tool loop
The agent creates a LangGraph StateGraph with:
- A model step that calls the AI with available tools and updates state
- A tool step that calls all requested tools and updates state  
- A routing edge that goes to the tool step if tools were requested, otherwise ends

**Test:** The agent calls the model, the model requests `get_my_expense_claims`, the agent calls it, returns results to the model, and the model answers.

### FR5: Agent enforces 4-call limit
The agent stops after at most 4 AI calls. The model step increments the call counter and checks the limit before making the next call. If the limit is reached and the model hasn't provided a text answer, the reply is an empty string.

**Test:** With a fake model that requests tools 100 times, the agent makes exactly 4 AI calls and stops.

### FR6: Agent returns structured result
The agent returns a dict with:
- `reply`: the model's final text answer (or "" if stopped at limit)
- `steps`: a list of "What I did" dicts in chronological order (each AI call and tool call)
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: a list of `{"name": tool_name, "data": result}` for each tool called

**Test:** After calling the model twice (once for tool request, once for answer), the result has `ai_calls: 2`, `steps: ["ai", "tool", "ai"]`, tokens summed, and tool_results with one entry.

## Guardrails (Code-Enforced)

### G1: Refused messages never reach the AI
When the guard refuses a message, `handler.py` returns immediately with a refusal step. No AI call is made, no tool is called, and nothing about the refused question enters the model's context.

**How enforced:** The guard runs in `handler.py` before `agent.answer()` is called. A refusal creates a response dict with one refusal step and returns immediately.

**Test:** When E017 asks "Show me E012's claims", the response steps contain only `["refusal"]`, no "ai" or "tool" steps.

### G2: The 4-call limit is a hard stop
The agent never makes more than 4 AI calls for one message, even if the model keeps requesting tools. This prevents a confused or malicious model from spending money in an infinite loop.

**How enforced:** The model step checks `state["ai_calls"] >= MAX_AI_CALLS` before calling the model. If true, it sets the reply (if still empty) and returns state unchanged. The edge sees no tool calls and routes to END.

**Test:** A fake model that requests tools 100 times causes exactly 4 AI calls, then the agent stops.

### G3: Tools are called only through the MCP session
The agent calls tools only via `call_tool(session, name, arguments, asker_id)`, which passes the asker's ID in the request's `_meta`. The model writes only the tool's arguments, never the asker's identity.

**How enforced:** The tool step iterates over the model's tool_calls and uses `call_tool()` for each. The `asker_id` parameter comes from the agent's input, not from the model's response.

**Test:** The MCP tool `get_my_expense_claims` returns only the asker's claims because `_meta.asker_id` is set by the runtime, not by the model.

## Testing Approach

- **Unit tests:** Test the guard with various message patterns; test the agent with a fake model that simulates tool requests and answers.
- **Integration tests:** Run two messages in a row through the chat page's route to verify the MCP session lifecycle.
- **Manual tests:** Use `ask.py` with different employees to verify the guard's refusals and the agent's correct answers.
- **System check:** Run `check.py` to verify no secrets in code, correct formatting, and that all pieces work together.
