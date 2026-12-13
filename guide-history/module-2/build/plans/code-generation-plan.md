# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Find all rule headings using RULE_ID_PATTERN.finditer() on the text
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Extract text from end of heading to start of next heading (or end of text)
- [x] Strip whitespace from the extracted text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Test: Run split_into_rules() on a small sample to verify structure

## Step 2: Implement search() in handbook_search.py
- [x] Call embed_question(question) to get the question vector
- [x] Call open_collection() to get the Chroma collection
- [x] Query the collection with n_results=TOP_K, using the question embedding
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] Handle empty results case: if no results, return empty list
- [x] For each result, build a dict with rule_id, title, text, source from metadata
- [x] Calculate score as max(0, min(1, 1 - distance)) for each result
- [x] Return the list of passage dicts with scores
- [x] Test: Mock open_collection and embed_question to verify score calculation

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use RULE_ID.findall(reply) to extract all IDs from the reply text
- [x] Build a set of passage_ids from [p["rule_id"] for p in passages]
- [x] Filter extracted IDs to keep only those in passage_ids
- [x] Remove duplicates while preserving order (use dict.fromkeys() trick)
- [x] Return the filtered list
- [x] Test: Verify with sample reply containing both real and fake IDs

## Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all non-live tests pass
- [x] Check output for "6 passed, 1 skipped" or similar

## Step 5: Build the index
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test live queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

## Step 7: Run final checks
- [x] Run `uv run check.py` and verify all checks pass
- [x] Review output for any warnings or errors
