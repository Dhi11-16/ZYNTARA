"""Combines category classification and urgency hints for complaints."""
from ai_engine import classify_message
from priority_engine import assess_priority

DEPARTMENT_MAP = {
    "Vehicle Breakdown": "Roadside Assistance / Local Mechanic",
    "Medical Emergency": "Emergency Medical Services",
    "Police Safety": "Police Department",
    "Civic Issue": "Municipal Corporation",
    "Food": "Food Services",
    "Accommodation": "Accommodation Services",
    "Other": "Citizen Support",
}

def analyze_complaint(message: str) -> dict:
    category_result = classify_message(message)
    priority_result = assess_priority(message)
    category = category_result["category"]
    return {
        "category": category,
        "confidence": category_result["confidence"],
        "priority": priority_result["priority"],
        "matched_terms": priority_result["matched_terms"],
        "suggested_department": DEPARTMENT_MAP.get(category, "Citizen Support"),
        "note": "AI-generated suggestion. Review before assigning or forwarding."
    }
