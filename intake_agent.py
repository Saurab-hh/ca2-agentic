"""Intake Agent: collects the patient's described concern and basic details into a record."""


class IntakeAgent:
    name = "Intake Agent"

    def collect(self, input_fn=input):
        record = {
            "name": input_fn("Patient name: ").strip(),
            "age": self._ask_age(input_fn),
            "phone": input_fn("Phone number: ").strip(),
            "concern": input_fn("Describe your concern in your own words: ").strip(),
        }
        return record

    @staticmethod
    def _ask_age(input_fn):
        while True:
            raw = input_fn("Age: ").strip()
            if raw.isdigit() and 0 <= int(raw) <= 120:
                return int(raw)
            print("Please enter a valid age (0-120).")
