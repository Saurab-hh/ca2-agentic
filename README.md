# Hospital Patient Intake and Department Routing Assistant (Group 8)

Routing and information tool only. It never diagnoses.

## Run
    python main.py        # Python 3.9+, no packages needed

## Architecture: Routing with RAG
Intake -> Safety Gate (mandatory) -> Records Memory -> Triage Router -> Information Agent (RAG) -> Appointment Agent

| Module | Role |
|---|---|
| intake_agent.py | Collects name, age, phone, concern into a record |
| safety_gate.py | Urgent signs stop routing and show an urgent-care advisory |
| records_memory.py | Recalls a returning patient's prior routing (patient_records.json) |
| triage_router_agent.py | Maps concern to a department; never names a disease |
| information_agent.py + rag.py | TF-IDF retrieval over hospital_info.json for intake instructions and what to bring |
| appointment_agent.py | Offers free slots for the department |
| orchestrator.py | Coordinates all agents |

## Demo inputs
1. New patient: "my knee hurts and is swollen" -> Orthopaedics + slot + instructions
2. Urgent: "chest pain and cannot breathe" -> routing stopped, urgent advisory
3. Returning: run the same name and phone again -> prior department is recalled and offered

## Framework: Semantic Kernel
sk_orchestrator.py registers every agent as a Semantic Kernel plugin (kernel_function) and calls them
through kernel.invoke() in the same routing-with-RAG order. No API key needed.

    pip install semantic-kernel
    python3 sk_orchestrator.py

main.py runs the same agents without the framework.
