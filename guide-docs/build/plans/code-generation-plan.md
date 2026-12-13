# Code Generation Plan: Module 4

## Steps to Implement `decide_claim()`

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object for comparison
  - Use `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
  
- [x] **Step 2:** Build the duplicate detection set from earlier_claims
  - Create a helper function `normalize_vendor(vendor: str) -> str` that converts to uppercase and collapses multiple spaces to one
  - Build a set of `(normalize_vendor(c["vendor"]), c["expense_date"])` for each claim in `earlier_claims`
  
- [x] **Step 3:** Check FIN-001 (meal limit by grade)
  - Get the limit from `rules["meal_limit"].get(claim["grade"])`
  - If the grade has no limit, mark as failed
  - If `claim["amount"] <= limit`, mark as passed
  - Build the check dict with rule_id="FIN-001", name="Meal limit for grade", checked showing amount and limit, passed=True/False
  
- [x] **Step 4:** Check FIN-003 (30-day deadline)
  - Calculate age: `(today - expense_date).days`
  - If `age <= rules["max_age_days"]`, mark as passed
  - Build the check dict with rule_id="FIN-003", name="Expense within deadline", checked showing the age and limit, passed=True/False
  
- [x] **Step 5:** Check FIN-008 (duplicate)
  - Normalize the claim's vendor
  - If `(normalized_vendor, claim["expense_date"])` is in the set, mark as failed
  - Build the check dict with rule_id="FIN-008", name="Not a duplicate", checked describing the vendor and date, passed=True/False
  
- [x] **Step 6:** Determine the decision and decided_by
  - If FIN-008 failed (duplicate), return decision="refused", decided_by="FIN-008"
  - Else if FIN-003 failed (deadline), return decision="refused", decided_by="FIN-003"
  - Else if FIN-001 failed or grade has no limit, return decision="manager_review", decided_by=""
  - Else (all three passed), return decision="approved", decided_by="AUTO-001"
  
- [x] **Step 7:** Return the result dict with decision, decided_by, and checks

## Implementation Notes

- **Vendor normalization:** Use `" ".join(vendor.strip().upper().split())` to remove leading/trailing spaces, convert to uppercase, and collapse multiple spaces to one.
- **Date parsing:** The expense_date is a string "YYYY-MM-DD", parse it once at the start.
- **Check order:** The checks list must have FIN-001, FIN-003, FIN-008 in that order.
- **Priority logic:** Duplicate wins over deadline (check FIN-008 failure first), deadline wins over meal limit (check FIN-003 failure second).
