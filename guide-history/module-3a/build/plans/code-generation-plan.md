# Code Generation Plan - Module 3a

## Steps

### Step 1: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It inherits from `BaseModel`
- [x] The class body has only `pass` (no fields)
- [x] This ensures the tool accepts no input parameters

### Step 2: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Function name: `get_my_expense_claims`
- [x] Parameters: `ctx: Context` only (no other parameters)
- [x] Return type: `str` (JSON string)

### Step 3: Write the tool's docstring
- [x] Describe what the tool returns: JSON list of the employee's expense claims
- [x] State it takes no input
- [x] List all 8 fields with their formats:
  - claim_id (string)
  - employee_id (string)
  - expense_date (YYYY-MM-DD)
  - vendor (string)
  - category (string)
  - amount (integer in rupees)
  - status (string)
  - decided_by (string)
  - submitted_on (YYYY-MM-DD)
- [x] State the claims are sorted newest first by submission date

### Step 4: Get and validate the asker ID
- [x] Call `asker_id_from(ctx)` to get the asker_id from metadata
- [x] Check if asker_id is None
- [x] If None, raise `ValueError` with message "No asker ID provided"
- [x] Log who is calling using `logger.info()`

### Step 5: Validate the (empty) input
- [x] Create an instance of `GetMyExpenseClaimsInput` with no arguments
- [x] This validates that no input was provided (Pydantic will reject any fields)

### Step 6: Read the CSV file
- [x] Import `csv` module at the top
- [x] Import `Path` from `pathlib` at the top
- [x] Open `data/expense_claims.csv` using Path relative to the project
- [x] Use `csv.DictReader` to read the file
- [x] Store all rows in a list

### Step 7: Filter claims by employee
- [x] Filter the claims list to include only rows where `employee_id == asker_id`
- [x] Convert `amount` from string to integer for each claim
- [x] Keep all other fields as strings

### Step 8: Sort claims newest first
- [x] Sort the filtered claims by `submitted_on` field
- [x] Use `reverse=True` to get descending order (newest first)

### Step 9: Return JSON
- [x] Use `json.dumps()` to convert the list to JSON
- [x] Use `ensure_ascii=False` to handle any UTF-8 characters
- [x] Return the JSON string

### Step 10: Run tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Run `uv run tools_check.py --as E017`
- [x] Run `uv run tools_check.py --as E012`
- [x] Run `uv run check.py`
