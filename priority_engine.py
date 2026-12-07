"""Keyword-based urgency hint; not an emergency dispatch or risk assessment."""
HIGH_PRIORITY_TERMS = (
    "accident", "bleeding", "unconscious", "not breathing", "fire",
    "heart attack", "trapped", "assault", "urgent", "emergency"
)

def assess_priority(message: str) -> dict:
    text = str(message).lower()
    matched = [term for term in HIGH_PRIORITY_TERMS if term in text]
    if matched:
        return {"priority": "High", "matched_terms": matched,
                "explanation": "Urgency-related words detected. Verify the situation immediately."}
    return {"priority": "Normal", "matched_terms": [],
            "explanation": "No configured urgency terms detected."}
