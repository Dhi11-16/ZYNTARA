"""ZYNTARA NLP classifier. Demo baseline; expand TRAINING with reviewed examples."""
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

TRAINING = [
    ("car engine stopped need mechanic", "Vehicle Breakdown"),
    ("bike tyre puncture repair shop", "Vehicle Breakdown"),
    ("need a mechanic for my vehicle", "Vehicle Breakdown"),
    ("person injured need ambulance hospital", "Medical Emergency"),
    ("bleeding accident urgent medical help", "Medical Emergency"),
    ("fire theft unsafe need police", "Police Safety"),
    ("harassment someone threatening me", "Police Safety"),
    ("garbage not collected pothole streetlight broken", "Civic Issue"),
    ("water leakage drainage problem", "Civic Issue"),
    ("need restaurant food nearby", "Food"),
    ("need hotel room accommodation", "Accommodation"),
]
VECTORIZER = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
X = VECTORIZER.fit_transform([x[0] for x in TRAINING])
MODEL = LogisticRegression(max_iter=500)
MODEL.fit(X, [x[1] for x in TRAINING])

def classify_message(message: str) -> dict:
    text = re.sub(r"\\s+", " ", str(message)).strip()
    if not text:
        return {"category": "Other", "confidence": 0.0}
    matrix = VECTORIZER.transform([text])
    category = MODEL.predict(matrix)[0]
    confidence = float(max(MODEL.predict_proba(matrix)[0]))
    return {"category": category, "confidence": round(confidence, 3)}
