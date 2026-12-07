"""Simple citizen assistant using ZYNTARA's NLP modules."""
from complaint_ai import analyze_complaint

GUIDANCE = {
    "Vehicle Breakdown": "Move to a safe place if possible, use hazard lights, and contact a verified mechanic.",
    "Medical Emergency": "For an immediate medical emergency in India, call 112 or seek emergency care.",
    "Police Safety": "Move to a safe location and contact police. In immediate danger in India, call 112.",
    "Civic Issue": "Submit the issue with a clear description and the correct location.",
    "Food": "Open Nearby Services and search for restaurants.",
    "Accommodation": "Open Nearby Services and search for hotels.",
    "Other": "Please explain the issue in more detail so the right service can be suggested."
}

def get_assistant_response(message: str) -> dict:
    analysis = analyze_complaint(message)
    return {"reply": GUIDANCE.get(analysis["category"], GUIDANCE["Other"]),
            "analysis": analysis}
