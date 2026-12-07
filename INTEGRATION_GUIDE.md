# ZYNTARA AI add-on modules

## Add these files
Copy `ai_engine.py`, `priority_engine.py`, `complaint_ai.py`, `chatbot.py`,
`recommendation.py`, and `language.py` into the same folder as your existing
`app.py`.

Keep your existing files. Do not replace `app.py`, `config.py`, `db.py`,
`location.py`, `nearby_places.py`, `notification.py`, or `voice.py`.

## Install dependencies
Merge `requirements_additions.txt` into your existing `requirements.txt`.
Do not remove existing packages. Then run:

```bash
pip install -r requirements.txt
```

## Connect the AI assistant in app.py

```python
from chatbot import get_assistant_response

result = get_assistant_response(user_message)
st.write(result["reply"])
st.json(result["analysis"])
```

## Connect complaint analysis

```python
from complaint_ai import analyze_complaint

analysis = analyze_complaint(description)
# Suggested values to pass to your existing DB save function:
category = analysis["category"]
priority = analysis["priority"]
department = analysis["suggested_department"]
```

Check your actual `db.py` function signature before passing these values.

## Connect Tamil / English labels

```python
from language import get_text

st.title(get_text("welcome", selected_language))  # "en" or "ta"
```

## Connect place recommendations

Your existing nearby-place function must return a list of dictionaries.
Then:

```python
from recommendation import rank_places

sorted_places = rank_places(place_list, preferred_category="mechanic")
```

Adjust `category` and `distance_km` field names in `recommendation.py` to
match the actual dictionaries returned by your existing service.

## GitHub upload
1. Add the new Python files and this guide to your repository.
2. Merge `requirements_additions.txt` into your current `requirements.txt`.
3. Commit with message: `Add AI citizen assistance modules`.
4. Push to your `main` branch.

## Compatibility and safety
The screenshot showed filenames but not source code or function signatures.
These are standalone add-on modules; compatibility with your existing app
has not been verified. Test imports and integrations locally before pushing.

The classifier is a small sample model and may misclassify messages.
Priority detection is keyword-based, not a medical or emergency assessment.
These modules do not contact police, hospitals, mechanics or government offices.
In immediate danger in India, call 112 directly. Before public deployment,
add secure password hashing, admin authorization, HTTPS, privacy controls,
rate limiting, audit logs and secure database hosting.
