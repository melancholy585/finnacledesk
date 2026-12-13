# Code Generation Plan - Module 3b

## Part 1: The Guard (guard.py)

- [x] **Step 1:** Import `re` module for regex pattern matching
- [x] **Step 2:** Define regex pattern `r'\bE\d+\b'` with `re.IGNORECASE` flag to match staff IDs (E followed by digits, with word boundaries)
- [x] **Step 3:** In `refusal_for()`, use `re.findall()` to extract all staff IDs from the message text
- [x] **Step 4:** Convert all found IDs and the asker_id to uppercase for case-insensitive comparison
- [x] **Step 5:** Check if any found ID doesn't match the asker's ID; if so, return refusal dict with helpful title and reason
- [x] **Step 6:** If no IDs found or all match asker's ID, return None
- [x] **Step 7:** Test the guard with `uv run pytest tests/test_module3b.py -k guard` (3 tests should pass)

## Part 2: The Agent (agent.py)

### Setup and imports
- [x] **Step 8:** Import required modules: `langgraph.graph` (StateGraph, END), `typing` (TypedDict), model_tools helpers, and time
- [x] **Step 9:** Define `AgentState` as TypedDict with fields: `conversation` (list), `tools` (list), `asker_id` (str), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `steps` (list), `tool_results` (list), `reply` (str)

### Model step
- [x] **Step 10:** Define `model_step(state: AgentState) -> AgentState` function
- [x] **Step 11:** Check if `state["ai_calls"] >= MAX_AI_CALLS`; if true, return state unchanged (the edge will route to END)
- [x] **Step 12:** Call `await model_tools.call_model(state["conversation"], state["tools"])`
- [x] **Step 13:** Append the model's content to `state["conversation"]`
- [x] **Step 14:** Increment `state["ai_calls"]` by 1
- [x] **Step 15:** Add the model's usage_metadata tokens to state's token counters
- [x] **Step 16:** Append `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] **Step 17:** If the model returned text, store it in `state["reply"]`
- [x] **Step 18:** Return the updated state

### Tool step
- [x] **Step 19:** Define `tool_step(state: AgentState) -> AgentState` function
- [x] **Step 20:** Get the last message from conversation (the model's response with tool_calls)
- [x] **Step 21:** Loop through each tool_call in the model's response
- [x] **Step 22:** For each tool, record start time, call `await model_tools.call_tool(session, call.name, call.args, state["asker_id"])`, record end time
- [x] **Step 23:** Handle exceptions: wrap result in Exception if the tool call fails
- [x] **Step 24:** Append `{"name": call.name, "data": result}` to `state["tool_results"]` for each tool (only if not an exception)
- [x] **Step 25:** Append `model_tools.tool_step(call.name, result, seconds)` to `state["steps"]` for each tool
- [x] **Step 26:** Build the tool reply message using `model_tools.tool_reply(calls_and_results)` and append to conversation
- [x] **Step 27:** Return the updated state

### Routing edge
- [x] **Step 28:** Define `should_continue(state: AgentState) -> str` function
- [x] **Step 29:** Get the last message from conversation; if it has parts with function_call, return "tools"
- [x] **Step 30:** Otherwise return END (the special LangGraph constant)

### Graph construction and execution
- [x] **Step 31:** In `answer()`, create initial state dict with user's message in conversation, empty counters/lists, asker_id
- [x] **Step 32:** Get tools from session using `await model_tools.list_tools(session)` and add to state
- [x] **Step 33:** Create StateGraph with AgentState schema
- [x] **Step 34:** Add "model" node with model_step function
- [x] **Step 35:** Add "tools" node with tool_step function
- [x] **Step 36:** Set "model" as entry point
- [x] **Step 37:** Add conditional edge from "model" using should_continue: "tools" -> tools node, END -> END
- [x] **Step 38:** Add edge from "tools" back to "model"
- [x] **Step 39:** Compile the graph
- [x] **Step 40:** Invoke the graph with initial state: `await graph.ainvoke(state)`
- [x] **Step 41:** Extract final values from result state: reply, steps, ai_calls, tokens, tool_results
- [x] **Step 42:** Return the result dict
- [x] **Step 43:** Test the agent with `uv run pytest tests/test_module3b.py` (all 7 tests should pass)

## Verification After All Steps

- [x] **Step 44:** Run `uv run ask.py "What is my meal limit?" --as E012` - verify it cites FIN-001
- [x] **Step 45:** Run `uv run ask.py "What is the status of my last claim?" --as E017` - verify it mentions EXP-0033 only
- [x] **Step 46:** Run `uv run ask.py "Show me E012's claims" --as E017` - verify refusal with no AI/tool steps
- [x] **Step 47:** Run `uv run check.py` - verify all checks pass
