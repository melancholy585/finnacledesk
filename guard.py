"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern matches E followed by digits, with word boundaries (case-insensitive)
STAFF_ID_PATTERN = re.compile(r'\bE\d+\b', re.IGNORECASE)


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    # Convert to uppercase for case-insensitive comparison
    found_ids_upper = [id.upper() for id in found_ids]
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID is not the asker's own
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Access to other employees' data not permitted",
                "reason": "For privacy reasons, I can only show your own expense claims and information. "
                         "To see another employee's claims, they should ask directly or contact the Finance team."
            }
    
    # No IDs found, or all IDs are the asker's own
    return None
