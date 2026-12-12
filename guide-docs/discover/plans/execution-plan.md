# Module 1 Execution Plan

## Goal
Implement the `call_gemini()` function body in `gemini_client.py` to integrate with Google's Gemini API, handle retries, and return structured results with accurate token counts.

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Fill in the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**What stays the same:** Everything else in the file - the imports, `MODEL_NAME`, `GeminiAPIError` class, logger setup, and the `@traceable` decorator line above the function.

**Implementation approach:**
1. Record the start time for duration measurement
2. Create a retry-decorated inner function that:
   - Creates a Gemini client with the API key from environment
   - Calls `client.models.generate_content()` with the model name, message, and system instruction config
   - Logs any exceptions before they're re-raised for retry
   - Returns the response object
3. Call the inner function (which handles retries automatically via decorator)
4. Extract the reply text (or empty string if none)
5. Read the three token counts from `response.usage_metadata`
6. Calculate the duration
7. Return the structured dict with reply, usage_metadata, and duration

**Retry strategy:** Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. This gives us automatic retry behavior with exponential backoff (wait 1s, 2s, 4s between attempts).

**Error handling:** Any exception raised by the Gemini call will be retried up to 3 times. After 3 failures, tenacity will let the exception through, which we catch and re-raise as `GeminiAPIError`.

## Tests That Prove It Works

### Existing tests (must pass)
Run `uv run pytest tests/test_module1.py` - all tests should pass:
- Returns the answer text
- Returns real token counts from the response
- Sends the question and system instruction correctly
- Reports call duration
- Retries on failure (1 failure + success = 2 calls)
- Gives up after 3 attempts and raises GeminiAPIError

### Manual verification
Run `uv run ask.py "What is FinnacleDesk?" --as E012` - should print:
- A reply from Gemini
- Usage section showing input_tokens, output_tokens, total_tokens (all > 0)

### Setup check
Run `uv run check.py` - should pass all checks including the Gemini API key presence.

## What We Will NOT Do

- Change any other files (handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py)
- Modify the `@traceable` decorator or its parameters
- Add conversation history handling (that's Module 2)
- Add image handling
- Implement streaming responses
- Change the MODEL_NAME or library versions in pyproject.toml
- Create custom retry logic beyond what tenacity provides
- Add any extra functionality not specified in the requirements
