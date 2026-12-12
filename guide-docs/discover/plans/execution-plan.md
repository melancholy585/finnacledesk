# Execution Plan: Module 2 - RAG over the handbook

## Files to Change

### 1. build_index.py
**Function:** `split_into_rules(text: str) -> list[dict]`
**What:** Parse the cleaned handbook text to extract 12 rule passages
**Why:** The handbook needs to be broken into searchable chunks, one per rule, before embedding

### 2. handbook_search.py
**Function:** `search(question: str) -> List[dict]`
**What:** Embed the question, query Chroma for the TOP_K closest passages, convert distances to scores
**Why:** This is the core RAG retrieval step that finds relevant handbook rules

**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`
**What:** Extract rule IDs from the reply, filter to only those in the passages list, preserve order
**Why:** Prevents made-up rule IDs from appearing as sources in the UI

## Order of Implementation

1. **split_into_rules()** - Must work first so we can build the index
2. **search()** - Needs a built index to test against
3. **found_rule_ids()** - Can be tested independently with mock data

## Tests to Run

After implementing all three functions:
- `uv run pytest tests/test_module2.py` - All 6 non-live tests must pass
- `uv run build_index.py` - Should end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099
- `uv run check.py` - All checks must pass

## What Will NOT Be Done

- No changes to the given helpers: `open_collection()`, `embed_question()`, the download, cleaning, or embedding logic in build_index.py
- No changes to handler.py, main.py, ui/, or the locked test file
- No modification of the handbook content or format
- No changes to Chroma configuration (cosine distance metric is already set)
- No additional features beyond the three required functions
