# 🏥 Hospital Patient Intake and Department Routing Assistant — Group 8

An AI-powered **hospital patient intake and department routing assistant** designed to collect basic patient information, identify the appropriate hospital department, provide department-related information using **RAG**, and assist with appointment slot selection.

> ⚠️ **Important:** This system is a **routing and information tool only**.  
> It does **not diagnose diseases, prescribe medicines, or replace a healthcare professional**.

---

# 📌 Project Overview

The **Hospital Patient Intake and Department Routing Assistant** streamlines the initial patient interaction by:

- Collecting basic patient information
- Performing a mandatory safety check
- Remembering previous routing information for returning patients
- Routing patients to the appropriate hospital department
- Retrieving hospital-related information using **RAG**
- Providing department-specific intake instructions
- Displaying available appointment slots

The system follows a structured **multi-agent architecture** where each agent performs a specific task.

---

# 🏗️ Architecture

```text
                    ┌─────────────────────┐
                    │   Patient Intake    │
                    │    intake_agent     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     Safety Gate     │
                    │    safety_gate.py   │
                    └──────────┬──────────┘
                               │
                     ┌─────────┴─────────┐
                     │                   │
                Urgent Case          Normal Case
                     │                   │
                     ▼                   ▼
              Urgent Advisory     Records Memory
                                         │
                                         ▼
                                Triage Router Agent
                                         │
                                         ▼
                                Information Agent
                                     + RAG
                                         │
                                         ▼
                                Appointment Agent
                                         │
                                         ▼
                              Department + Slot
