# Module 1: Code Generation Plan

This plan implements the `call_gemini()` function body in `gemini_client.py`.

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of the function to record when the call started

### Step 2: Create the retry-decorated inner function
- [x] Define an inner function `_make_call()` that will handle the actual API call
- [x] Add tenacity's `@retry` decorator with:
  - `stop=stop_after_attempt(3)` for maximum 3 attempts
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` for exponential backoff (1s, 2s, 4s waits)
  - `reraise=True` to let exceptions through after all retries exhausted

### Step 3: Implement the API call inside the inner function
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Add try/except to log failures: catch `Exception`, log the error message at WARNING level, then re-raise for retry
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

### Step 4: Call the inner function with error handling
- [x] Wrap the call to `_make_call()` in try/except to catch `Exception` (which includes tenacity's `RetryError` after 3 failed attempts)
- [x] On exception, raise `GeminiAPIError` with a descriptive message like "Failed to get response from Gemini after 3 attempts"
- [x] Note: Tenacity raises `RetryError` after exhausting retries (because of `reraise=True` with `stop_after_attempt(3)`), which we convert to `GeminiAPIError`

### Step 5: Extract the reply text
- [x] Get the reply text from `response.text`
- [x] Handle the case where text might not exist by using `getattr(response, "text", "")` to default to empty string

### Step 6: Extract token counts from usage_metadata
- [x] Read `response.usage_metadata.prompt_token_count` as input_tokens
- [x] Read `response.usage_metadata.candidates_token_count` as output_tokens
- [x] Read `response.usage_metadata.total_token_count` as total_tokens
- [x] Build the usage_metadata dict with these three values

### Step 7: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict with keys: `reply`, `usage_metadata`, `duration`

## Why This Approach

**Inner function with decorator:** Putting the retry logic on an inner function keeps the timing measurement outside the retry loop (so duration includes retry waits) while letting tenacity handle the retry mechanics cleanly.

**Logging in the inner function:** Each failure attempt logs before re-raising the exception. This gives us visibility into what's failing without interfering with the retry logic.

**GeminiAPIError wrapper:** When all retries fail, we catch the exception and wrap it in our custom `GeminiAPIError` type, which handler.py knows how to turn into a friendly employee-facing message.

**Direct field access:** We read `response.text` and `response.usage_metadata.*` directly because Gemini's response objects have these as attributes, not dict keys.
