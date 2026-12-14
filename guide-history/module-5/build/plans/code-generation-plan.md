# Code Generation Plan: Module 5

## Step 1: Import required modules
- [x] Add imports for `hmac`, `hashlib`, and `re` at the top of `links.py`

**Why:** We need `hmac` and `hashlib` for HMAC-SHA256 signatures, and `re` for validating token format with regular expressions.

---

## Step 2: Implement sign()
- [x] Remove the `NotImplementedError` from `sign()`
- [x] Encode payload as UTF-8 bytes
- [x] Create HMAC-SHA256 signature using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the signature as lowercase hexadecimal string using `.hexdigest()`

**Why:** This creates the cryptographic signature that prevents forgery. HMAC-SHA256 is a standard algorithm that requires both the payload and the secret key to produce the signature.

---

## Step 3: Implement make_token()
- [x] Remove the `NotImplementedError` from `make_token()`
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

**Why:** This assembles the four-part token (claim_id.decision.expiry.signature) where the signature covers the first three parts joined by dots.

---

## Step 4: Implement check_token() - Part A: Format validation
- [x] Remove the `NotImplementedError` from `check_token()`
- [x] Use a regular expression to parse the token: `^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$`
- [x] If the regex doesn't match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and provided_signature from the regex groups

**Why:** The token must have exactly the right format: EXP-digits, approve or reject, up to 12 digits for expiry (Unix timestamps fit), and exactly 64 hex characters for the signature. Rejecting malformed tokens early prevents processing invalid data.

---

## Step 5: Implement check_token() - Part B: Signature validation
- [x] Build the expected payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Call `sign(payload, key)` to compute the expected signature
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If they don't match, return `("invalid", "", "")`

**Why:** We must verify the signature matches what we would have created with our key. Using `hmac.compare_digest()` instead of `==` prevents timing attacks - the comparison takes the same time regardless of where signatures differ.

---

## Step 6: Implement check_token() - Part C: Expiry check
- [x] Convert expiry_str to integer: `expiry = int(expiry_str)`
- [x] Check if `now >= expiry` (at or after expiry means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

**Why:** Links expire after 48 hours. If the current time equals or exceeds the expiry timestamp, the link is no longer valid. We return the claim_id and decision even for expired tokens because the caller might want to show a helpful message.

---

## Step 7: Implement record_decision()
- [x] Remove the `NotImplementedError` from `record_decision()`
- [x] Execute a guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Check `cursor.rowcount` to see how many rows were updated
- [x] Return `True` if rowcount is 1 (this click was first), `False` if rowcount is 0 (already decided)`

**Why:** The WHERE clause with `status = 'manager_review'` ensures we only update claims still waiting for a decision. If two clicks arrive simultaneously, only one can find a row with that status. The rowcount tells us whether we changed anything. We don't commit because approvals.py manages the transaction boundaries.

---

## Step 8: Verify implementation
- [x] Run `uv run pytest tests/test_module5.py` to verify all tests pass
- [x] Run `uv run pytest` to ensure earlier modules' tests still pass
- [x] Run `uv run check.py` to verify code quality

**Why:** Tests confirm the implementation matches requirements. Running all tests ensures we didn't break existing functionality. The check.py script verifies formatting, type hints, and other quality standards.
