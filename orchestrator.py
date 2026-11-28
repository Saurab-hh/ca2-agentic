"""Orchestrator: routing-with-RAG coordination of all agents.

Flow:
  Intake -> Safety Gate (mandatory, first) -> Records Memory check ->
  Triage Router -> Information Agent (RAG) -> Appointment Agent -> final output
"""
from rag import HospitalKnowledgeBase
from intake_agent import IntakeAgent
from safety_gate import SafetyGate, ADVISORY, DISCLAIMER
from triage_router_agent import TriageRouterAgent
from information_agent import InformationAgent
from appointment_agent import AppointmentAgent
from records_memory import RecordsMemory


class Orchestrator:
    def __init__(self, memory_path="patient_records.json"):
        self.kb = HospitalKnowledgeBase()
        self.memory = RecordsMemory(memory_path)
        self.intake = IntakeAgent()
        self.safety = SafetyGate()
        self.router = TriageRouterAgent(self.kb)
        self.info = InformationAgent(self.kb)
        self.appointments = AppointmentAgent(self.kb, self.memory.booked)

    def log(self, agent, msg, say):
        say(f"  [{agent}] {msg}")

    def run(self, input_fn=input, say=print):
        say("\n=== Hospital Patient Intake & Department Routing Assistant ===")
        say("(Routing and information only - not a diagnosis.)\n")

        # 1. Intake
        record = self.intake.collect(input_fn)
        self.log("Intake Agent", f"Record created for {record['name']}, age {record['age']}.", say)

        # 2. Safety Gate (always first check; stops everything if urgent)
        urgent, phrase = self.safety.check(record["concern"])
        if urgent:
            self.log("Safety Gate", f"Urgent-sounding sign detected ('{phrase}'). Routing stopped.", say)
            say("\n" + ADVISORY)
            return {"urgent": True}
        self.log("Safety Gate", "No urgent signs detected. Continuing.", say)

        # 3. Records memory check (returning patient)
        dept, reason = None, None
        visits = self.memory.recall(record)
        if visits:
            last = visits[-1]
            self.log("Records Memory", f"Returning patient. Last visit {last['date']}: "
                     f"routed to {last['department']} ({last['slot']}).", say)
            ans = input_fn(f"Use the same department ({last['department']}) again? (y/n): ").strip().lower()
            if ans.startswith("y"):
                dept, reason = last["department"], "Recalled from your previous visit."
        else:
            self.log("Records Memory", "New patient - no earlier records found.", say)

        # 4. Triage router
        if dept is None:
            dept, reason = self.router.route(record["concern"], record["age"])
            self.log("Triage Router Agent", f"Routed to {dept}. {reason}", say)

        # 5. Information agent (RAG)
        info = self.info.get_info(dept, record["concern"])
        self.log("Information Agent", "Retrieved intake documents for the department.", say)

        # 6. Appointment agent
        first, slots = self.appointments.offer(dept)
        if not first:
            say("No slots available right now. Please call the hospital helpline.")
            return {"urgent": False, "department": dept, "slot": None}
        self.log("Appointment Agent", "Available slots: " +
                 "; ".join(f"{d} {t}" for d, t, _ in slots), say)
        date_s, time_s, key = first
        self.appointments.book(key)
        slot_text = f"{date_s} at {time_s}"
        self.memory.save_visit(record, dept, slot_text)

        # Final output
        say("\n" + "=" * 60)
        say(f"ROUTED DEPARTMENT : {dept}")
        say(f"OFFERED SLOT      : {slot_text}")
        say("INTAKE INSTRUCTIONS:")
        for t in info["instructions"]:
            say(f"  - {t}")
        say("WHAT TO BRING:")
        for t in info["what_to_bring"]:
            say(f"  - {t}")
        say("=" * 60)
        say(DISCLAIMER)
        return {"urgent": False, "department": dept, "slot": slot_text}
