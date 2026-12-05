"""Predefined question bank. type: yesno | text. group: symptom | warning."""
QUESTIONS = [
    {"key": "fever", "text": "Do you have a fever or unusual body heat?", "type": "yesno", "group": "symptom"},
    {"key": "chills", "text": "Do you have chills or shivering?", "type": "yesno", "group": "symptom"},
    {"key": "headache", "text": "Do you have a headache?", "type": "yesno", "group": "symptom"},
    {"key": "weakness", "text": "Do you feel weak or unusually tired?", "type": "yesno", "group": "symptom"},
    {"key": "body_pain", "text": "Do you have body or muscle pain?", "type": "yesno", "group": "symptom"},
    {"key": "sweating", "text": "Are you sweating unusually?", "type": "yesno", "group": "symptom"},
    {"key": "nausea", "text": "Do you feel nauseous?", "type": "yesno", "group": "symptom"},
    {"key": "vomiting", "text": "Have you been vomiting?", "type": "yesno", "group": "symptom"},
    {"key": "appetite_loss", "text": "Have you lost your appetite?", "type": "yesno", "group": "symptom"},
    {"key": "confusion", "text": "Are you confused, very drowsy or hard to wake?", "type": "yesno", "group": "warning"},
    {"key": "convulsions", "text": "Have you had a fit or convulsion?", "type": "yesno", "group": "warning"},
    {"key": "breathing", "text": "Are you having difficulty breathing?", "type": "yesno", "group": "warning"},
    {"key": "yellow_eyes", "text": "Are your eyes or skin turning yellow?", "type": "yesno", "group": "warning"},
    {"key": "dark_urine", "text": "Is your urine very dark or reduced?", "type": "yesno", "group": "warning"},
    {"key": "duration", "text": "How many days have you had these symptoms? (e.g. 2)", "type": "text", "group": "symptom"},
]
QUESTION_MAP = {q["key"]: q for q in QUESTIONS}
