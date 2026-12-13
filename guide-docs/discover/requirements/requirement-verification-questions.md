# Requirement Verification Questions: Module 4

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare the vendor and date from the new claim against:

A. Only claims with status "approved"  
B. Only claims with status "approved" or "pending"  
C. All claims in earlier_claims regardless of status **(Recommended)**  
D. Other (please describe)

**Why recommended:** The function receives `earlier_claims` as input, which `claim_decision.py` has already filtered to this employee's claims. The function should check against all of them because a duplicate filing attempt matters regardless of whether the first claim was approved or refused.

[Answer]: C. All claims in earlier_claims regardless of status

---

## Question 2: Check structure for "checked" field
The "checked" field in each check should describe what was actually compared. For the meal limit check (FIN-001), which format is clearest?

A. "₹1,800 against limit ₹2,500 for grade 3"  
B. "amount: ₹1,800, limit for grade 3: ₹2,500" **(Recommended)**  
C. "grade 3 meal limit: ₹2,500"  
D. Other (please describe)

**Why recommended:** Shows both values being compared and the grade, making the check traceable without being verbose.

[Answer]: B. "amount: ₹1,800, limit for grade 3: ₹2,500"

---

## Question 3: Date comparison for the deadline
For FIN-003 (30-day deadline), when comparing the expense_date against today:

A. 30 days means (today - expense_date) <= 30 days **(Recommended)**  
B. 30 days means (today - expense_date) < 30 days  
C. Other (please describe)

**Why recommended:** The docstring says "at most max_age_days old passes (30 days passes, 31 fails)", and the test confirms expense_date of 2026-11-09 passes when today is 2026-12-09, which is exactly 30 days. So <= is correct.

[Answer]: A. 30 days means (today - expense_date) <= 30 days

---

## Question 4: Multiple failures
If a claim fails both the deadline (FIN-003) and is a duplicate (FIN-008), which decided_by should be returned?

A. FIN-003 (deadline, checked first)  
B. FIN-008 (duplicate) **(Recommended)**  
C. Both as a list  
D. Other (please describe)

**Why recommended:** The docstring says the duplicate "wins over the deadline" and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 is returned when both fail.

[Answer]: B. FIN-008 (duplicate)

---

## Assumptions

1. **Vendor normalization:** "Ignoring capitals and extra spaces" means we convert to uppercase and collapse multiple spaces to one before comparing (e.g., "Cafe  Aroma " becomes "CAFE AROMA").

2. **Date parsing:** The expense_date in the claim dict arrives as a string in "YYYY-MM-DD" format and needs to be parsed to datetime.date for comparison.

3. **Grade not in rules:** If the employee's grade is empty or not in the rules["meal_limit"] dict, the claim goes to manager_review with decided_by "".

4. **Check order:** The three checks appear in checks[] in the order FIN-001, FIN-003, FIN-008, as shown in the test.

5. **Pure function:** decide_claim returns a new dict; it doesn't modify its inputs.
