"""Safety Gate: mandatory. Stops routing if the concern sounds urgent."""
import re

URGENT_PATTERNS = [
    r"chest (pain|pressure|tightness)", r"(can'?t|cannot|unable to) breathe", r"difficulty breathing",
    r"short(ness)? of breath", r"not breathing", r"severe bleeding", r"heavy bleeding",
    r"bleeding (a lot|heavily|won'?t stop)", r"unconscious", r"passed out", r"fainted",
    r"stroke", r"slurred speech", r"face (is )?droop", r"one side (of (my|the) body )?(weak|numb)",
    r"seizure", r"convulsion", r"suicid", r"want to die", r"kill myself", r"overdose", r"poison",
    r"severe head injury", r"head injury", r"choking", r"vomiting blood", r"coughing (up )?blood",
    r"severe allergic", r"swelling of (the )?(face|throat|tongue)", r"severe (burn|pain)",
]

ADVISORY = (
    "URGENT: What you describe may need immediate attention.\n"
    "Routing has been stopped. Please go to the nearest Emergency Department now or call "
    "your local emergency number (India: 112 / ambulance 108). If possible, ask someone to go with you.\n"
    "This tool is only for routing and information. It does not give medical advice or diagnosis. "
    "Please consult a medical professional in person."
)

DISCLAIMER = ("Note: This assistant only routes and informs; it is not a diagnosis. "
              "Always consult a qualified medical professional.")


class SafetyGate:
    name = "Safety Gate"

    def check(self, concern):
        """Return (is_urgent, matched_phrase)."""
        text = concern.lower()
        for pattern in URGENT_PATTERNS:
            m = re.search(pattern, text)
            if m:
                return True, m.group(0)
        return False, None
