# Requirement Verification Questions: Module 5

## Question 1: Token expiry timing
When a token's expiry timestamp equals the current time (now == expires_at), should the token be:

A. **Accepted as valid (not yet expired)** ✓ Recommended  
B. Rejected as expired  
C. Other (please describe)

**Why:** The test file shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which means "at or after" the expiry means expired. This clarifies the boundary condition.

[Answer]: A

---

## Question 2: Invalid token return values
When a token is invalid (wrong signature, bad format, etc.), what should check_token() return for claim_id and decision?

A. **Empty strings ("", "") for both** ✓ Recommended  
B. The parsed values even though the signature failed  
C. None for both  
D. Other (please describe)

**Why:** The docstring says "For 'invalid', return '' for claim_id and decision" and the test confirms this behavior.

[Answer]: A

---

## Question 3: Claim ID format validation
Should check_token() validate that claim_id matches the pattern "EXP-" followed by digits?

A. **Yes, reject tokens with invalid claim ID format** ✓ Recommended  
B. No, accept any claim_id as long as the signature is valid  
C. Other (please describe)

**Why:** The docstring says "wrong form: claim IDs look like EXP-0035", suggesting format validation is part of the contract.

[Answer]: A

---

## Question 4: Race condition protection
If two manager clicks arrive at exactly the same moment, how does record_decision() ensure only one succeeds?

A. **SQLite's BEGIN IMMEDIATE transaction lock prevents simultaneous writes** ✓ Recommended  
B. Use a database-level UNIQUE constraint  
C. Add application-level locking with threading primitives  
D. Other (please describe)

**Why:** The given approvals.py uses `BEGIN IMMEDIATE` which acquires a write lock immediately, preventing other transactions from writing. The WHERE clause with `status = 'manager_review'` ensures only one UPDATE can change a row.

[Answer]: A

---

## Assumptions

1. **Token format is strict**: The token must have exactly three dots separating four parts: claim_id, decision, expiry, and signature.

2. **Decision values are limited**: Only "approve" and "reject" are valid decision values.

3. **Expiry is in seconds**: The expiry timestamp is Unix time (seconds since 1970-01-01 00:00:00 UTC).

4. **Signature is lowercase hex**: The signature must be exactly 64 lowercase hexadecimal characters (0-9, a-f).

5. **UTF-8 encoding**: The payload for HMAC signing uses UTF-8 encoding.

6. **No logging of secrets**: The functions in links.py never log, print, or store the secret key.
