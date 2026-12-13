# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Why:** This is the MCP server file where tools are registered. The new tool follows the same pattern as `search_handbook`.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes a `ctx: Context` parameter only
  - Has a comprehensive docstring describing what it returns and the data format
  - Reads the asker ID from metadata using `asker_id_from(ctx)`
  - Validates input using the empty Pydantic model
  - Reads and parses `data/expense_claims.csv`
  - Filters claims by employee_id matching asker_id
  - Sorts by submitted_on descending
  - Returns JSON string of the claims list

## Tests to Run

### Automated tests (via pytest)
- `uv run pytest tests/test_module3a.py` - all 7 tests in the locked test file

### Manual verification commands
- `uv run tools_check.py --as E017` - should show only EXP-0033
- `uv run tools_check.py --as E012` - should show EXP-0031 and EXP-0027 in that order
- `uv run check.py` - all project checks must pass

## What We Will Not Do

- **Not changing** `mcp_runtime.py` - it already passes `asker_id` in metadata correctly
- **Not changing** `tests/test_module3a.py` - this file is locked
- **Not adding** caching or optimization - simple CSV reading is sufficient for this learning module
- **Not adding** data validation for the CSV file format - assuming it exists and is well-formed
- **Not building** the agent that decides when to call this tool - that's module 3b
- **Not testing** through the chat page - the agent doesn't exist yet, so we test via `tools_check.py` and pytest

## Order of Work

1. Write the Pydantic input model (empty)
2. Write the tool function with its docstring
3. Implement the CSV reading and filtering logic
4. Run the pytest suite
5. Run manual verification with `tools_check.py`
6. Run `check.py` for final validation
