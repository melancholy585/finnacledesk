# Requirements Verification Questions - Module 3b

## Assumptions

1. **Staff ID format**: Staff IDs follow the pattern E### (letter E followed by digits), and can appear in any case (E012 or e012).
2. **Multiple IDs in one message**: If a message contains multiple staff IDs, we refuse if ANY of them is not the asker's own.
3. **LangGraph state structure**: The state dict will track the conversation (list of Content objects), counters (ai_calls), and accumulated results (tokens, tool_results, steps).
4. **Tool call ordering**: When the model requests multiple tools in one response, we call them all before returning to the model.
5. **Empty reply at limit**: If we hit 4 AI calls and the model hasn't given a text answer yet, we return an empty string for the reply (as the test expects).

## Questions

### Q1: Staff ID pattern matching
When detecting staff IDs in the message, should we match only the exact pattern E### (letter E + digits), or should we also catch variations?

**Options:**
A. Match only `E` followed by digits (case-insensitive): E012, e012, E1, e999  
B. Match only `E` followed by exactly 3 digits: E012, e012  
C. Match `E` followed by 2 or more digits: E12, e012, E9999  
D. Other (please describe)

**Recommended:** A - The CSV data shows E### format, but the number of digits might vary. Case-insensitive covers how people type (e012).

**Reasoning:** The test cases use E012, E013, E017 (all 3 digits), but being flexible with digit count is safer. The important part is the E prefix.

[Answer]: A. Match only `E` followed by digits (case-insensitive): E012, e012, E1, e999  

---

### Q2: Partial ID matches
Should the guard check for staff IDs appearing within other words, or only as separate tokens?

**Options:**
A. Only match IDs with word boundaries (spaces/punctuation around them): "Show E012" matches, "SALE012" doesn't  
B. Match anywhere in the text: "SALE012" would match  
C. Match only when followed by possessive or article: "E012's claims"  
D. Other (please describe)

**Recommended:** A - Use word boundaries so we don't false-positive on codes that happen to contain the pattern.

**Reasoning:** The test case "Show me E012's claims" needs to work, but we shouldn't trigger on random text like "FILE012" or "CODE012".

[Answer]: A. Only match IDs with word boundaries (spaces/punctuation around them): "Show E012" matches, "SALE012" doesn't  

---

### Q3: Refusal message tone
What tone should the refusal messages use?

**Options:**
A. Professional and brief: "Access denied", "You can only view your own claims"  
B. Helpful and explanatory: "For privacy reasons, I can only show your own expense claims. To see another employee's claims, they should ask directly or contact Finance."  
C. Technical: "Authorization failed: asker_id mismatch"  
D. Other (please describe)

**Recommended:** B - The user is an employee, not a developer, so a helpful explanation is better than a terse error.

**Reasoning:** The module emphasizes this is a privacy rule that employees should understand, not just a technical barrier.

[Answer]: B. Helpful and explanatory: "For privacy reasons, I can only show your own expense claims. To see another employee's claims, they should ask directly or contact Finance."  

---

### Q4: LangGraph routing after tool calls
After tools are called, should we always return to the model, or check the AI call limit first?

**Options:**
A. Always route back to model after tools, let the model step enforce the limit  
B. Check the limit in the edge, end immediately if we've hit 4 calls  
C. Continue past 4 calls if tools were requested on the 4th call  
D. Other (please describe)

**Recommended:** A - The edge chooses the next node, the model step increments and checks the limit.

**Reasoning:** This keeps the routing logic simple: "did we get tools? go to tool step. otherwise, end." The model step is responsible for the count.

[Answer]: A. Always route back to model after tools, let the model step enforce the limit

---

### Q5: Multiple tool calls in one response
If the model requests multiple tools in a single response, how should we handle them?

**Options:**
A. Call all tools in sequence, then send all results back to the model in one message  
B. Call only the first tool, ignore the rest  
C. Call tools in parallel (if possible), then combine results  
D. Other (please describe)

**Recommended:** A - Call all requested tools in sequence, return all results together.

**Reasoning:** The model might need multiple pieces of information to answer (e.g., search handbook + get claims). The model_tools.py `tool_reply()` function takes a list of (call, result) tuples, suggesting this is the expected pattern.

[Answer]: A. Call all tools in sequence, then send all results back to the model in one message

---

### Q6: State structure for conversation history
How should we structure the conversation state for LangGraph?

**Options:**
A. Store a list of Content objects, appending each model and tool response  
B. Keep only the most recent user message and model response  
C. Store separate lists for user messages, model responses, and tool results  
D. Other (please describe)

**Recommended:** A - A single list of Content objects that grows with the conversation.

**Reasoning:** This matches Gemini's API pattern (call_model takes `contents: list[types.Content]`), and LangGraph can handle growing lists in state.

[Answer]: A. Store a list of Content objects, appending each model and tool response 
