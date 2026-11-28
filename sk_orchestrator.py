"""Semantic Kernel version of the orchestrator.

Each agent is registered in a Semantic Kernel `Kernel` as a plugin (kernel_function),
and the orchestrator calls them through `kernel.invoke(...)` in the routing-with-RAG order:

  Intake -> Safety Gate -> Records Memory -> Triage Router -> Information (RAG) -> Appointment

No API key or LLM is needed: routing is rule-based, so the kernel is used as the
agent framework / plugin registry. Install once:  pip install semantic-kernel
Run:  python3 sk_orchestrator.py
"""
import asyncio
import json

from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments, kernel_function

from rag import HospitalKnowledgeBase
from intake_agent import IntakeAgent
from safety_gate import SafetyGate, ADVISORY, DISCLAIMER
from triage_router_agent import TriageRouterAgent
from information_agent import InformationAgent
from appointment_agent import AppointmentAgent
from records_memory import RecordsMemory


# ---------- Plugins: thin Semantic Kernel wrappers around the existing agents ----------

class IntakePlugin:
    def __init__(self):
        self.agent = IntakeAgent()

    @kernel_function(name="collect", description="Collect the patient's details and concern into a record.")
    def collect(self) -> str:
        return json.dumps(self.agent.collect())


class SafetyPlugin:
    def __init__(self):
        self.gate = SafetyGate()

    @kernel_function(name="check", description="Check the concern for urgent signs. Returns JSON {urgent, phrase}.")
    def check(self, concern: str) -> str:
        urgent, phrase = self.gate.check(concern)
        return json.dumps({"urgent": urgent, "phrase": phrase})


class MemoryPlugin:
    def __init__(self, memory):
        self.memory = memory

    @kernel_function(name="recall", description="Recall a returning patient's prior visits.")
    def recall(self, name: str, phone: str) -> str:
        visits = self.memory.recall({"name": name, "phone": phone})
        return json.dumps(visits or [])

    @kernel_function(name="save", description="Save this visit to the patient's records.")
    def save(self, name: str, phone: str, concern: str, department: str, slot: str) -> str:
        self.memory.save_visit({"name": name, "phone": phone, "concern": concern}, department, slot)
        return "saved"


class TriagePlugin:
    def __init__(self, kb):
        self.agent = TriageRouterAgent(kb)

    @kernel_function(name="route", description="Map the concern to a department. Never names a disease.")
    def route(self, concern: str, age: str) -> str:
        dept, reason = self.agent.route(concern, int(age))
        return json.dumps({"department": dept, "reason": reason})


class InformationPlugin:
    def __init__(self, kb):
        self.agent = InformationAgent(kb)

    @kernel_function(name="get_info", description="RAG: retrieve intake instructions and what to bring.")
    def get_info(self, department: str, concern: str) -> str:
        return json.dumps(self.agent.get_info(department, concern))


class AppointmentPlugin:
    def __init__(self, kb, booked):
        self.agent = AppointmentAgent(kb, booked)

    @kernel_function(name="offer", description="Offer available slots for the department and book the first one.")
    def offer(self, department: str) -> str:
        first, slots = self.agent.offer(department)
        if not first:
            return json.dumps({"slot": None, "slots": []})
        self.agent.book(first[2])
        return json.dumps({"slot": f"{first[0]} at {first[1]}",
                           "slots": [f"{d} {t}" for d, t, _ in slots]})


# ---------- Orchestrator ----------

class SKOrchestrator:
    def __init__(self, memory_path="patient_records.json"):
        kb = HospitalKnowledgeBase()
        self.memory = RecordsMemory(memory_path)
        self.kernel = Kernel()
        self.kernel.add_plugin(IntakePlugin(), plugin_name="Intake")
        self.kernel.add_plugin(SafetyPlugin(), plugin_name="Safety")
        self.kernel.add_plugin(MemoryPlugin(self.memory), plugin_name="Memory")
        self.kernel.add_plugin(TriagePlugin(kb), plugin_name="Triage")
        self.kernel.add_plugin(InformationPlugin(kb), plugin_name="Information")
        self.kernel.add_plugin(AppointmentPlugin(kb, self.memory.booked), plugin_name="Appointment")

    async def call(self, plugin, function, **kwargs):
        result = await self.kernel.invoke(plugin_name=plugin, function_name=function,
                                          arguments=KernelArguments(**kwargs))
        return json.loads(str(result)) if str(result).startswith(("{", "[")) else str(result)

    async def run(self):
        print("\n=== Hospital Intake & Routing Assistant (Semantic Kernel) ===")
        print("(Routing and information only - not a diagnosis.)\n")

        record = await self.call("Intake", "collect")
        print(f"  [Intake] Record created for {record['name']}, age {record['age']}.")

        safety = await self.call("Safety", "check", concern=record["concern"])
        if safety["urgent"]:
            print(f"  [Safety Gate] Urgent sign detected ('{safety['phrase']}'). Routing stopped.")
            print("\n" + ADVISORY)
            return
        print("  [Safety Gate] No urgent signs detected.")

        dept = None
        visits = await self.call("Memory", "recall", name=record["name"], phone=record["phone"])
        if visits:
            last = visits[-1]
            print(f"  [Records Memory] Returning patient. Last visit {last['date']}: {last['department']} ({last['slot']}).")
            if input(f"Use the same department ({last['department']}) again? (y/n): ").strip().lower().startswith("y"):
                dept = last["department"]
        else:
            print("  [Records Memory] New patient - no earlier records.")

        if dept is None:
            triage = await self.call("Triage", "route", concern=record["concern"], age=str(record["age"]))
            dept = triage["department"]
            print(f"  [Triage Router] Routed to {dept}. {triage['reason']}")

        info = await self.call("Information", "get_info", department=dept, concern=record["concern"])
        print("  [Information Agent] Retrieved intake documents (RAG).")

        appt = await self.call("Appointment", "offer", department=dept)
        if not appt["slot"]:
            print("No slots available. Please call the hospital helpline.")
            return
        print("  [Appointment Agent] Slots: " + "; ".join(appt["slots"]))
        await self.call("Memory", "save", name=record["name"], phone=record["phone"],
                        concern=record["concern"], department=dept, slot=appt["slot"])

        print("\n" + "=" * 60)
        print(f"ROUTED DEPARTMENT : {dept}")
        print(f"OFFERED SLOT      : {appt['slot']}")
        print("INTAKE INSTRUCTIONS:")
        for t in info["instructions"]:
            print(f"  - {t}")
        print("WHAT TO BRING:")
        for t in info["what_to_bring"]:
            print(f"  - {t}")
        print("=" * 60)
        print(DISCLAIMER)


async def main():
    app = SKOrchestrator()
    while True:
        await app.run()
        if not input("\nRegister another patient? (y/n): ").strip().lower().startswith("y"):
            break


if __name__ == "__main__":
    asyncio.run(main())
