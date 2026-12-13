# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - The privacy guard
**What:** Implement `refusal_for(text, asker_id)` to detect and block questions about other employees' data.

**How:** Use a regex pattern `r'\bE\d+\b'` (case-insensitive) to find all staff IDs in the message. If any found ID (uppercased) doesn't match the asker's ID (uppercased), return a refusal dict with helpful title and reason. Otherwise return None.

**Why first:** The guard is simpler than the agent, and testing it doesn't require understanding LangGraph or the model loop.

### 2. `agent.py` - The agent loop
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph with model step, tool step, and routing edge.

**How:** 
- Define state schema with conversation (list of Content), counters (ai_calls), accumulators (tokens, steps, tool_results)
- Model step: list tools, call model, check limit, update state
- Tool step: call each requested tool, build tool_reply, update state
- Edge: route to tool step if tools requested, else END
- Invoke graph and extract final state into return dict

**Why second:** This is the core deliverable and depends on understanding the guard's behavior. It's more complex because it orchestrates the model-tool loop.

## Testing Approach

### Unit tests (pytest)
Run `uv run pytest tests/test_module3b.py` after each file:
1. After `guard.py`: 3 guard tests pass (refuses other IDs, allows own/none)
2. After `agent.py`: All 7 tests pass (agent calls tools, orders steps, enforces limit, works through chat route)

### Manual verification (ask.py)
After both files are done:
1. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001 from handbook
2. `uv run ask.py "What is the status of my last claim?" --as E017` - Should mention only EXP-0033
3. `uv run ask.py "Show me E012's claims" --as E017` - Should refuse with no AI/tool steps

### System check
Run `uv run check.py` to verify:
- No API keys in code
- All imports work
- Code formatting is clean
- The desk can start and answer questions

## What We Will Not Do

- **Conversation memory across messages**: Each call to `answer()` starts fresh with just the current message. The full build maintains conversation history.

- **Questions back to the user**: If the model needs clarification, it answers with what it knows or suggests contacting Finance. No interactive back-and-forth.

- **Allow-list for safe questions**: The guard blocks all questions naming other employees' IDs, even innocent ones like "How many people have E012 as their manager?". A YAML allow-list for safe patterns is in the full build.

- **Retry logic for tool failures**: If a tool fails, the error goes to the model and it decides how to respond. No automatic retries.

- **Cost tracking per employee**: Usage tokens are summed and returned, but not stored per employee for budget enforcement.

## Order of Work

1. Implement `guard.refusal_for()` with regex pattern matching
2. Test the guard (3 tests should pass)
3. Implement `agent.answer()` with LangGraph StateGraph
4. Test the agent (all 7 tests should pass)
5. Run manual verification commands
6. Run `check.py` for final verification
