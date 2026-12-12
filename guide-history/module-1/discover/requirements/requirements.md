# Module 1 Requirements: The Gemini Call

## Goal
Complete the `call_gemini()` function so FinnacleDesk can send employee questions to Google's Gemini AI model and display answers with accurate token usage information. This is the core piece that makes the help desk intelligent.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function takes a message and a system instruction, calls the Gemini API using the `google-genai` library, and returns the AI's reply text.

**Test:** Call `call_gemini("What is my meal limit?", "Be brief.")` and verify it returns a dict with a "reply" key containing Gemini's response text.

### FR2: Return real token counts from the API response
The function reads three token counts from Gemini's `usage_metadata` field (prompt_token_count, candidates_token_count, total_token_count) and returns them in the dict under "usage_metadata" with keys "input_tokens", "output_tokens", "total_tokens". These numbers come from Gemini's response, never estimated or invented.

**Test:** Call the function and verify `result["usage_metadata"]["total_tokens"]` equals the sum of input and output tokens, and all three values match what Gemini reported.

### FR3: Return call duration including any retries
The function measures how long the call takes (wall-clock time) and returns it in seconds as the "duration" key. If the call is retried, the duration includes the wait times.

**Test:** Call the function and verify `result["duration"]` is a number >= 0.

### FR4: Retry up to 3 times on any failure
If the API call raises an exception (network timeout, 503 overload, etc.), the function waits and tries again. It makes at most 3 attempts total, with exponentially growing waits (1 to 4 seconds). After 3 failures, it raises `GeminiAPIError`.

**Test:** Simulate two failures followed by success; verify the function returns the successful result. Simulate three failures; verify it raises `GeminiAPIError`.

### FR5: Log each retry attempt
When a call fails and is retried, the function logs the error at INFO or WARNING level so we can track issues in production.

**Test:** Simulate a failure followed by success and check the log output contains information about the retry.

## Guardrails

### G1: API key must never be exposed
The key is read from the environment variable `GEMINI_API_KEY` (which comes from `.env`). The key must never be printed to console, written to files, or logged.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. No print, logging, or file write statements touch the key. The Finish checklist includes a grep that searches staged files for key patterns.

### G2: Token counts must be real, never estimated
LangSmith uses these counts to calculate cost. Inventing numbers would give false pricing data.

**How enforced:** The function reads `response.usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count` directly from Gemini's response object and returns them. There are no fallback values or calculations.

### G3: The @traceable decorator and given code stay unchanged
The LangSmith tracing depends on the decorator and the dict structure. Changing the decorator or the given imports would break cost tracking.

**How enforced:** Only the body of `call_gemini()` is written. The `@traceable` line, imports, `MODEL_NAME`, and `GeminiAPIError` class remain exactly as given.

## Out of Scope
- Conversation history (Module 2)
- Image handling
- Streaming responses
- Custom retry strategies beyond the specified exponential backoff
