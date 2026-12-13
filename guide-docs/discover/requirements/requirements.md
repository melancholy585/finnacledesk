# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON, sorted newest first. This tool enforces a critical security rule: an employee must never see another employee's claims.

## Functional Requirements

### FR1: Return only the asking employee's claims
The tool returns expense claims for the employee identified by `asker_id` in the request metadata. Each claim includes all 8 fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

**Test:** Call the tool as E017 and verify only claim EXP-0033 is returned. Call as E012 and verify only claims EXP-0031 and EXP-0027 are returned.

### FR2: Sort claims newest first
Claims are sorted by their `submitted_on` date in descending order (most recent submission first).

**Test:** Call the tool as E012 and verify the claims appear in order: EXP-0031 (submitted 2026-12-02), then EXP-0027 (submitted 2026-11-21).

### FR3: Return empty list for employees with no claims
An employee who has no claims receives an empty JSON list, not an error.

**Test:** Call the tool as E999 (unknown employee) and verify an empty list is returned.

### FR4: Tool accepts no input parameters
The tool's input schema has no fields. The AI model cannot name an employee; only the system provides the asker identity.

**Test:** Inspect the tool's `inputSchema` via MCP and verify it has no properties.

## Guardrails

### G1: Asker identity comes from system metadata only
The `asker_id` is read from `ctx.request_context.meta.asker_id` using `getattr()`. This value is set by `mcp_runtime.py` from the desk's trusted context, never from the AI model's arguments.

**How code enforces this:** The tool uses a Pydantic model with no fields to validate input, making it impossible for the model to pass an employee ID. The asker is read with `getattr(ctx.request_context.meta, "asker_id", None)` inside the tool function.

**Test:** The tool's input schema has zero properties.

### G2: Requests without an asker are rejected
If a request arrives with no `asker_id` in the metadata, the tool raises an exception mentioning "asker". This prevents any scenario where the tool might return all claims or behave unpredictably.

**How code enforces this:** The tool checks if `asker_id` is `None` and raises an error immediately if so.

**Test:** Call the tool without setting metadata and verify it returns an error containing the word "asker".

### G3: No logging to standard output
The MCP server communicates over stdout, so the tool logs only to stderr using Python's `logging` module. Any print to stdout would break the MCP connection.

**How code enforces this:** Use `logger.info()` for logging, never `print()`.

**Test:** Code review confirms no `print()` statements; MCP connection stays open during test runs.

## Data Format

Each claim is returned as a JSON object with these fields:
- `claim_id`: string (e.g., "EXP-0033")
- `employee_id`: string (e.g., "E017")
- `expense_date`: string in YYYY-MM-DD format (e.g., "2026-12-07")
- `vendor`: string (e.g., "The Bay Leaf")
- `category`: string (e.g., "client_entertainment")
- `amount`: integer in rupees (e.g., 4200)
- `status`: string (e.g., "pending", "approved")
- `decided_by`: string (e.g., "AUTO-001" or empty string)
- `submitted_on`: string in YYYY-MM-DD format (e.g., "2026-12-08")

The tool returns a JSON list of these objects: `[{claim1}, {claim2}, ...]`

## Testing Approach

All tests run through the real MCP server via `mcp_runtime.py`:
1. `test_module3a.py` verifies functional requirements and guardrails
2. `tools_check.py --as E017` manually verifies E017 sees only EXP-0033
3. `tools_check.py --as E012` manually verifies E012 sees only their two claims
4. `check.py` runs all project checks including linting
