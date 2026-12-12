# Requirements: Module 2 - Retrieval-Augmented Generation (RAG)

## Goal

Implement three functions that enable FinnacleDesk to answer questions from the company handbook instead of from Gemini's general knowledge. The desk must show only real handbook rules as sources, never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into rule passages
`split_into_rules()` in `build_index.py` splits the handbook text into 12 separate passages, one per rule. Each passage is a dict with:
- `rule_id`: extracted from the heading (e.g., "FIN-001")
- `title`: the rule's name (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the next rule heading (or end of handbook)
- `full_content`: the text that gets embedded, formatted as `"{rule_id} {title}\n\n{text}"`

Sections without a valid rule ID are skipped.

### FR2: Search by meaning with similarity scores
`search()` in `handbook_search.py` finds the TOP_K (5) handbook passages closest in meaning to a question. It returns a list of dicts, best match first, each with:
- `rule_id`, `title`, `text`, `source`: from the passage's Chroma metadata
- `score`: how close the match is, from 0 (unrelated) to 1 (identical meaning), calculated as `1 - cosine_distance` and clamped to [0, 1]

If the search finds nothing, return an empty list. If the index hasn't been built, let `open_collection()` raise its error (don't catch it).

### FR3: Filter to real rule IDs only
`found_rule_ids()` in `handbook_search.py` extracts rule IDs from Gemini's reply that the search actually found. This prevents made-up IDs like FIN-099 from appearing as sources. It returns a list of strings:
- Only IDs matching the pattern `[A-Z]+-\d{3}` that appear in the passages list
- Each ID appears once, in the order the reply first mentions it
- Plain Python implementation with no AI call, so results are deterministic

## Guardrails

**G1: No rule swallows the next one**
When extracting text, each rule's content stops at the next rule's heading. The given RULE_ID_PATTERN finds headings, and text extraction respects these boundaries.

**G2: Scores always reflect similarity**
Higher score always means closer match. The conversion `1 - distance` with clamping to [0, 1] ensures this, since Chroma's cosine distance is lower for closer matches.

**G3: Made-up rule IDs never become sources**
`found_rule_ids()` acts as a filter: even if Gemini invents FIN-099, it won't be in the passages list, so it won't be returned. This is enforced in code, not by trusting the AI.

## Testing

**T1: Handbook splitting (test_the_handbook_splits_into_its_12_rules)**
Run `split_into_rules()` on the saved handbook. Verify it returns 12 passages with distinct rule IDs matching the pattern `[A-Z]+-\d{3}`.

**T2: Text extraction boundaries (test_each_rule_has_its_id_title_and_text)**
Check FIN-001's passage contains "2,500" (from its own text) but not "FIN-003" (which starts the next rule), proving text stops at the right boundary.

**T3: Search returns closest matches (test_the_closest_rule_comes_first)**
With a fake index where FIN-003's vector is [0, 1, 0] and the question embeds to [0.05, 1.0, 0], verify FIN-003 comes first with score > 0.99.

**T4: Passages are best-first with valid scores (test_passages_are_best_first_with_all_their_fields)**
Verify scores decrease monotonically, stay in [0, 1], and each passage has all required fields.

**T5: Filter removes made-up IDs (test_only_rule_ids_the_search_found_are_kept)**
Given passages with FIN-001 and FIN-003, and a reply mentioning "FIN-099 and FIN-001", verify only FIN-001 is returned.

**T6: Handler never shows fake citations (test_a_made_up_rule_is_never_shown_as_a_source)**
In a full flow with handler.py, when Gemini's reply mentions FIN-099 but only FIN-001 was found, verify citations list contains only FIN-001.

**T7: Live search finds correct rule (test_live_the_meal_question_finds_fin_001)**
Real query "What is my meal limit?" should find FIN-001 in the top 3 results (skipped unless RUN_LIVE=1).
