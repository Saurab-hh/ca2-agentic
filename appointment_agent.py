"""Appointment Agent: offers available slots for the routed department."""
import datetime


class AppointmentAgent:
    name = "Appointment Agent"

    def __init__(self, kb, booked):
        self.kb = kb
        self.booked = booked  # list of "dept|date|time" strings

    def available_slots(self, dept, days=3):
        slots = []
        day = datetime.date.today()
        while len(slots) < 3 * days and (day - datetime.date.today()).days < 14:
            day += datetime.timedelta(days=1)
            if day.weekday() == 6:  # Sunday: OPD closed
                continue
            for t in self.kb.slot_times(dept):
                key = f"{dept}|{day.isoformat()}|{t}"
                if key not in self.booked:
                    slots.append((day.strftime("%a %d %b %Y"), t, key))
        return slots[:6]

    def offer(self, dept):
        slots = self.available_slots(dept)
        return slots[0] if slots else None, slots

    def book(self, key):
        self.booked.append(key)
