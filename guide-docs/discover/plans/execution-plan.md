# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What changes:** Replace the `raise NotImplementedError` with the implementation of `decide_claim()`.

**Why:** This is the only file we're changing for this module. The function's contract (inputs, outputs, the three rules) is already defined in the docstring.

**Order:** This is the single unit of work.

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module4.py` — the 11 locked tests that define the behavior
- `uv run pytest` — confirms the change doesn't break earlier modules

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` — reads the receipt for employee E012
- `uv run ask.py "Yes, file it" --as E012` — files it and should show "Approved automatically (AUTO-001)"

### Code quality
- `uv run check.py` — style and type checks

## What We Will Not Do

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or `tests/test_module4.py` are given and locked.
- **No new data files:** The rule card in `data/rule_card.csv` already has the limits we need.
- **No AI calls or external dependencies:** Everything happens in pure Python using only the arguments passed to `decide_claim()`.
- **No optimization beyond the duplicate set:** The requirements ask for a set-based duplicate check; other optimizations are out of scope.
