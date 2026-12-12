# Requirements Verification Questions - Module 2

## Question 1: Whitespace handling in rule text
When extracting a rule's text (from the end of its heading to the start of the next heading), should we:
- **A. Keep all original whitespace and line breaks as they appear in the markdown** (Recommended)
- B. Normalize to single spaces between sentences
- C. Strip all leading/trailing whitespace but preserve internal formatting
- D. Other (please describe)

**Why A is recommended:** The handbook text includes formatted lists and structured content that relies on whitespace. Preserving the original formatting ensures readability and maintains the structure that employees expect when they see these rules.

[Answer]: A. Keep all original whitespace and line breaks as they appear in the markdown

---

## Question 2: Handling empty search results
If the handbook search returns passages but all have very low scores (e.g., all below 0.3), should the system:
- A. Return them anyway and let the handler decide what to do
- **B. Return them anyway; Gemini will say "not covered" if the passages don't answer the question** (Recommended)
- C. Return an empty list to signal no match
- D. Other (please describe)

**Why B is recommended:** The search's job is to find the closest passages by meaning, even if none are very close. The handler and Gemini's instruction already handle weak matches: when the passages don't answer the question, Gemini says the handbook doesn't cover it.

[Answer]: B. Return them anyway; Gemini will say "not covered" if the passages don't answer the question

---

## Question 3: Rule ID extraction from AI reply
When finding rule IDs that the reply mentions, should we:
- A. Only match IDs at word boundaries (e.g., not inside a longer string)
- **B. Match any occurrence of the pattern [A-Z]+-\d{3}, whether standalone or in a phrase** (Recommended)
- C. Only match IDs that appear with specific surrounding text like "per" or "see"
- D. Other (please describe)

**Why B is recommended:** The RULE_ID pattern already defines the format. Finding all occurrences catches IDs in various phrasings ("FIN-001 says...", "per FIN-001", "see also FIN-001"). The function already filters to keep only IDs the search found, so false positives from the pattern won't become fake citations.

[Answer]: B. Match any occurrence of the pattern [A-Z]+-\d{3}, whether standalone or in a phrase

---

## Question 4: Score clamping when distance is negative or > 1
Chroma's cosine distance should be between 0 and 2, so (1 - distance) should give scores from -1 to 1. If we get unexpected values outside this range, should we:
- A. Raise an error to catch data problems
- **B. Clamp to [0, 1] range: max(0, min(1, 1 - distance))** (Recommended)
- C. Log a warning but return the unclamped value
- D. Other (please describe)

**Why B is recommended:** The requirement says "kept between 0 and 1." Clamping ensures we always return valid scores even if Chroma's internal calculations produce edge-case values due to floating-point precision. This makes the system robust without hiding potential issues (we'd see all scores at 0 or 1 if something were very wrong).

[Answer]: B. Clamp to [0, 1] range: max(0, min(1, 1 - distance))

---

## Question 5: Order preservation when multiple IDs appear for the first time in the same sentence
If a reply says "See FIN-001, FIN-003, and FIN-007 for details", all three appear at the same position. Should we:
- **A. Keep them in the order they appear in the sentence (left to right)** (Recommended)
- B. Sort them alphabetically
- C. Order them by their search scores (highest first)
- D. Other (please describe)

**Why A is recommended:** The requirement says "in the order the reply first names them." Left-to-right reading order is the natural interpretation of "order the reply names them."

[Answer]: A. Keep them in the order they appear in the sentence (left to right)

---

## Assumptions

1. **Handbook structure is consistent:** Every rule has a heading that matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` and the text that follows belongs to that rule until the next heading (or end of document).

2. **One passage per rule:** Each rule becomes exactly one passage in the index, with its full_content being "{rule_id} {title}\n\n{text}" for embedding.

3. **Chroma query returns results sorted by distance:** The collection's query() method returns results closest-first, so we can rely on that order and just convert distances to scores.

4. **TOP_K is sufficient:** Returning 5 passages (the current TOP_K constant) gives Gemini enough context to answer most questions without overwhelming the prompt.

5. **Case sensitivity for rule IDs:** Rule IDs are always uppercase (FIN-001, AUTO-001, etc.), never lowercase, so our regex can safely require uppercase letters.

6. **Made-up IDs follow the same pattern:** When Gemini invents a rule ID like FIN-099, it follows the [A-Z]+-\d{3} pattern, so our regex will find it, but `found_rule_ids()` will filter it out because it won't be in the passages list.
