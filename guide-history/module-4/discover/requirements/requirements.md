# Requirements: Module 4 — Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag for manager review a confirmed expense claim using three business rules applied in pure Python. The function receives all the data it needs as arguments, making it easy to test and impossible to fool with prompt injection.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
The claim amount must be at or under the meal limit for the employee's grade (grade 1: ₹1,500, grade 2: ₹2,000, grade 3: ₹2,500). A claim exactly at the limit passes; one rupee over goes to manager review. If the employee's grade is empty or not in the rule card, the claim goes to manager review (decided_by ""), never to approval.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: FIN-003 Deadline (30 Days)
The expense date must be at most 30 calendar days old. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates are compared as `datetime.date` objects, never as text.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: FIN-008 Duplicate Detection
If the employee has an earlier claim with the same vendor and expense date, the new claim is refused with decided_by "FIN-008". Vendors match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". The function builds a set of (normalized_vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single set lookup regardless of how many earlier claims exist.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Decision Priority
The three checks run in order (FIN-001, FIN-003, FIN-008), but refusals follow this priority: a duplicate (FIN-008) is refused even if the claim is also past the deadline; a past-deadline claim (FIN-003) is refused if it's not a duplicate. A claim passing all three rules is approved with decided_by "AUTO-001". Anything not clearly fine (over the limit, unknown grade) goes to manager review with decided_by "", never to approval.

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`.

### FR5: Check Details
Each check returns `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. The "checked" field shows the actual values compared, making the decision traceable. For example, FIN-001 shows "amount: ₹1,800, limit for grade 3: ₹2,500".

**Test:** `test_each_check_says_what_was_compared`.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` makes no AI call, reads no file, queries no database, checks no clock. Everything it needs arrives as arguments. This makes the function impossible to fool with prompt injection or malicious receipt text, and trivial to test.

**How enforced:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as arguments. All logic uses only these inputs and built-in Python operations.

**G2: Conservative approval.** A claim is approved only if all three checks pass and the grade's limit is known. Any uncertainty (unknown grade, over the limit) sends the claim to manager review, never to approval. A refusal is a refusal; a doubt is a review.

**How enforced:** The decision logic checks that `grade in rules["meal_limit"]` before considering approval. If the check fails or returns False, the path is manager_review or refused, never approved.

**G3: Duplicate check efficiency.** With hundreds of earlier claims, checking each one individually would be slow. The function builds a set of (vendor, date) pairs once, so each duplicate check is O(1), not O(n).

**How enforced:** Use a set comprehension to build `{(normalize(claim["vendor"]), claim["expense_date"]) for claim in earlier_claims}` before the duplicate check. The lookup is `(normalized_vendor, expense_date) in seen_claims`.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`**: All 11 locked tests pass, covering each rule, edge cases (exactly at limit, exactly 30 days old), priorities (duplicate wins over deadline), and unknown grades.

2. **Integration test with RC-14.png**: `uv run ask.py --receipt receipts/RC-14.png --as E012` reads the receipt, then `uv run ask.py "Yes, file it" --as E012` files it and shows "Approved automatically (AUTO-001)".

3. **All earlier tests still pass**: `uv run pytest` confirms the change doesn't break Modules 1-3.

4. **Code quality**: `uv run check.py` passes every line (no style violations, no type errors).
