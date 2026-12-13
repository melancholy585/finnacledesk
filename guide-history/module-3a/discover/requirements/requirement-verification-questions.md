# Requirement Verification Questions - Module 3a

These questions clarify design choices for the `get_my_expense_claims` tool.

---

## Question 1: Error handling when asker is missing
When a request arrives with no `asker_id` in the metadata, what should happen?

**Options:**
A. Return an empty list (no claims)
B. Raise an exception with a message that mentions "asker"
C. Return a generic error message
D. Log a warning and return empty list
E. Other (please describe)

**Recommended:** B - The test expects an error that mentions "asker", and this is a security-critical check.

[Answer]: B. Raise an exception with a message that mentions "asker"

---

## Question 2: Sorting of expense claims
The requirement says "newest first". Which date field should be used for sorting?

**Options:**
A. `expense_date` (when the expense occurred)
B. `submitted_on` (when the claim was submitted)
C. Either one works
D. Other (please describe)

**Recommended:** B - `submitted_on` is the natural timestamp for a claims list, showing the most recently submitted claims first.

[Answer]: B. `submitted_on` (when the claim was submitted)

---

## Question 3: Return format for each claim
Should the tool return all fields from the CSV, or only some fields?

**Options:**
A. All fields exactly as they appear in the CSV
B. All fields, but rename some for clarity
C. Only essential fields (claim_id, amount, status, date)
D. Other (please describe)

**Recommended:** A - All fields exactly as in the CSV. The test checks for all 8 fields by name, so we must include them all with their exact names.

[Answer]: A. All fields exactly as they appear in the CSV

---

## Question 4: Amount field format
How should the `amount` field be returned?

**Options:**
A. As a string (e.g., "4200")
B. As an integer (e.g., 4200)
C. As a float (e.g., 4200.0)
D. Other (please describe)

**Recommended:** B - Integer, since the CSV shows whole rupee amounts with no decimal points, and the description will note "amounts in rupees".

[Answer]: B. As an integer (e.g., 4200)

---

## Assumptions

1. The CSV file `data/expense_claims.csv` exists and is readable at runtime
2. The CSV has the header row: `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on`
3. An employee with no claims gets an empty list (not an error)
4. The tool will use Python's `csv` module to read the data file
5. No caching is needed - reading the CSV file on each call is acceptable for this learning module
