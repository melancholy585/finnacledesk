# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Enable the manager to approve or reject claims that need manual review by clicking secure, signed links. Each link can only be used once: if a manager clicks twice (or someone tries to forge a link), only the first valid click records a decision.

## Functional Requirements

### FR1: Create cryptographic signatures
The `sign()` function creates an HMAC-SHA256 signature of a payload using a secret key. The signature is returned as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature format, that different inputs produce different signatures, and that changing the key changes the signature.

### FR2: Build signed tokens
The `make_token()` function creates a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots. The decision is "approve" or "reject", and expires_at is Unix time in seconds.

**How tested:** `test_a_good_link_works()` creates a token and verifies its format (three dots, starts with the claim_id).

### FR3: Validate tokens strictly
The `check_token()` function validates a token and returns `(outcome, claim_id, decision)`:
- **outcome = "invalid"** if the token has the wrong format (claim IDs must be EXP- followed by digits, decision must be "approve" or "reject", expiry must be digits, signature must be 64 hex characters) or if the signature doesn't match. Return `("invalid", "", "")`.
- **outcome = "expired"** if the current time is at or after the expiry. Return `("expired", claim_id, decision)`.
- **outcome = "ok"** if all checks pass. Return `("ok", claim_id, decision)`.

Signatures are compared using `hmac.compare_digest()` to prevent timing attacks (the time taken to compare shouldn't reveal how many characters matched).

**How tested:** 
- `test_a_changed_letter_is_refused()` changes one character in various parts and expects "invalid"
- `test_a_link_signed_with_another_key_is_refused()` uses a different key
- `test_a_badly_formed_token_is_refused()` tries various malformed inputs
- `test_an_expired_link_is_refused()` checks expiry at and before the boundary

### FR4: Record decisions exactly once
The `record_decision()` function updates the claim's status and decided_by only if the claim is still in `manager_review` status. It uses one SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The function returns True if a row was updated (this click was first) or False if no row changed (someone already decided). The function doesn't commit; `approvals.py` manages the transaction.

**How tested:**
- `test_the_first_click_records_the_decision()` verifies the first click updates status to "approved" and decided_by to "manager"
- `test_a_second_click_changes_nothing()` tries approve then reject, verifies only the first decision sticks
- `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims not in manager_review status are never modified

## Guardrails

### G1: Links cannot be forged or altered
**What must never happen:** An attacker cannot create a valid link without the secret key, and changing any part of a valid link (claim ID, decision, expiry, or even one character of the signature) makes it invalid.

**How enforced:** HMAC-SHA256 is a cryptographic signature. The secret key (32 random bytes in `data/approval.key`) never leaves `approvals.py`. The signature covers the entire payload (claim_id.decision.expires_at), so any change breaks the signature. `check_token()` rejects tokens with mismatched signatures.

### G2: Only the first click counts
**What must never happen:** Two simultaneous clicks (Approve and Reject, or the same decision twice) cannot both record a decision. The database must show exactly one decision, even under race conditions.

**How enforced:** The UPDATE uses `WHERE claim_id = ? AND status = 'manager_review'`. When two clicks arrive at the same moment, `approvals.py` wraps each in `BEGIN IMMEDIATE`, which acquires a write lock immediately. The first transaction updates the row and changes status away from "manager_review"; the second transaction finds no matching row (status is no longer "manager_review") and returns False. The row count from `cursor.rowcount` tells `record_decision()` whether this click was first.

### G3: Timing attacks cannot reveal signature information
**What must never happen:** An attacker cannot learn parts of a valid signature by measuring how long signature comparison takes.

**How enforced:** `hmac.compare_digest()` compares signatures in constant time (it checks every byte regardless of where a mismatch occurs). Using `==` would stop at the first difference, revealing information through timing.

### G4: The secret key never leaks
**What must never happen:** The secret key must not appear in logs, error messages, function return values, or version control.

**How enforced:** The functions in `links.py` receive the key as a parameter and never store, log, or print it. The key file `data/approval.key` is already in `.gitignore`. The Finish checklist includes a grep check on staged files to ensure the key was never committed.
