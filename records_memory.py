"""Records memory: remembers returning patients' prior routing (shared memory, JSON file)."""
import datetime
import json
import os

MEMORY_FILE = "patient_records.json"


class RecordsMemory:
    name = "Records Memory"

    def __init__(self, path=MEMORY_FILE):
        self.path = path
        self.data = {"patients": {}, "booked": []}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.data = json.load(f)

    @staticmethod
    def _key(record):
        return f"{record['name'].strip().lower()}|{record['phone'].strip()}"

    def recall(self, record):
        """Return the patient's previous visits (list) or None if new patient."""
        entry = self.data["patients"].get(self._key(record))
        return entry["visits"] if entry else None

    def save_visit(self, record, dept, slot_text):
        entry = self.data["patients"].setdefault(self._key(record), {"visits": []})
        entry["visits"].append({
            "date": datetime.date.today().isoformat(),
            "concern": record["concern"],
            "department": dept,
            "slot": slot_text,
        })
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)

    @property
    def booked(self):
        return self.data["booked"]
