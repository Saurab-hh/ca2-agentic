"""Triage Router Agent: maps the concern to a department. Never names a disease."""
import re


class TriageRouterAgent:
    name = "Triage Router Agent"

    def __init__(self, kb):
        self.keywords = kb.department_keywords()

    def route(self, concern, age):
        # Children go to Paediatrics regardless of concern.
        if age < 14:
            return "Paediatrics", "Patient is under 14 years old."
        text = concern.lower()
        scores = {}
        for dept, words in self.keywords.items():
            hits = [w for w in words if re.search(r"\b" + re.escape(w), text)]
            if hits:
                scores[dept] = hits
        if not scores:
            return "General Medicine", "No specific body area mentioned; general medicine is the starting point."
        best = max(scores, key=lambda d: len(scores[d]))
        return best, "Matched words in your description: " + ", ".join(scores[best])
