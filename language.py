"""Reviewed starter Tamil/English interface phrases."""
PHRASES = {
    "en": {
        "welcome": "Welcome to ZYNTARA",
        "describe": "Describe your situation",
        "emergency": "For immediate danger in India, call 112.",
        "saved": "Your report has been saved."
    },
    "ta": {
        "welcome": "ZYNTARA-க்கு வரவேற்கிறோம்",
        "describe": "உங்கள் பிரச்சினையை விவரிக்கவும்",
        "emergency": "இந்தியாவில் உடனடி ஆபத்து ஏற்பட்டால் 112-ஐ அழைக்கவும்.",
        "saved": "உங்கள் புகார் சேமிக்கப்பட்டது."
    }
}

def get_text(key, language="en"):
    language = language if language in PHRASES else "en"
    return PHRASES.get(language, PHRASES["en"]).get(
        key, PHRASES["en"].get(key, key))
