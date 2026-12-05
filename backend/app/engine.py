"""Rule-based screening engine.

NOT a diagnostic tool. The rules below are simple, transparent guidance rules
(IF-THEN) aligned with the principle that suspected malaria must be confirmed
by an RDT or microscopy. They are NOT clinically validated and must be
reviewed by qualified health professionals before any real-world use.
"""
from .questions import QUESTIONS

VALIDATION_STATUS = "not_clinically_validated"
DISCLAIMER = ("This is a preliminary guidance tool, not a diagnosis. Only a malaria test "
              "(RDT or microscopy) done by a health professional can confirm malaria. "
              "Do not start antimalarial drugs without testing and medical advice.")


def screen(answers: dict) -> dict:
    yes = lambda k: str(answers.get(k, "")).lower() == "yes"
    symptoms = [q["key"] for q in QUESTIONS if q["group"] == "symptom" and q["type"] == "yesno" and yes(q["key"])]
    warnings = [q["key"] for q in QUESTIONS if q["group"] == "warning" and yes(q["key"])]
    try:
        days = int(str(answers.get("duration", "0")).strip().split()[0])
    except (ValueError, IndexError):
        days = 0

    if warnings:
        outcome, level = "urgent_referral", "urgent"
        message = ("You reported warning signs. Go to the nearest hospital or the LASU Medical Centre "
                   "immediately, or ask someone to take you. Do not wait or self-medicate.")
    elif yes("fever") or len(symptoms) >= 3 or days >= 3:
        outcome, level = "testing_recommended", "high"
        message = ("Your symptoms mean you should get tested. Visit the LASU Medical Centre or a clinic "
                   "for a malaria test (RDT or microscopy) as soon as possible, and rest and drink fluids.")
    elif symptoms:
        outcome, level = "monitor_and_consult", "moderate"
        message = ("You reported mild symptoms. Rest, drink fluids and monitor. If they last more than "
                   "2 days, get worse, or fever develops, get tested at a health facility.")
    else:
        outcome, level = "no_symptoms_reported", "low"
        message = "You reported no symptoms. If you start feeling unwell, take this screening again."

    return {
        "outcome": outcome,
        "level": level,
        "warning_detected": bool(warnings),
        "reported_symptoms": symptoms,
        "warning_signs": warnings,
        "message": message,
        "disclaimer": DISCLAIMER,
        "clinical_validation_status": VALIDATION_STATUS,
    }
