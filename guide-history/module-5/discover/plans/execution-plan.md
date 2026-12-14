# Execution Plan: Module 5

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()` - implement HMAC-SHA256 signature generation
- `make_token()` - build the four-part token string
- `check_token()` - validate token format, signature, and expiry
- `record_decision()` - execute the guarded UPDATE statement

**Order:** Implement in sequence: sign(), make_token(), check_token(), record_decision(). Each function builds on or relates to the previous one.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - the locked test file with 9 tests covering all four functions
2. **`uv run pytest`** - all tests including earlier modules (ensure nothing broke)
3. **`uv run approvals.py list`** - terminal command showing waiting claims with links
4. **`uv run approvals.py decide "<link>"`** - terminal command to test decision recording and duplicate click handling
5. **`uv run check.py`** - project quality checks (formatting, type hints, etc.)

## What we will NOT do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add new files except optionally extra test files
- Modify the token format (it's specified in the docstrings)
- Add logging or error handling beyond what's needed for validation
- Change the database schema or add new tables
- Modify how `approvals.py` manages transactions
- Create web endpoints (they already exist in `approval_pages.py`)

## Implementation notes

**Security focus:** This module's core purpose is security - preventing forgery and race conditions. Every line of code serves one of the guardrails.

**No surprises:** The locked test file defines exact behavior. We implement exactly what the tests expect, no more, no less.

**Single unit of work:** Four simple functions in one file, about 40-50 lines of code total.
