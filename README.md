# Task Analyzer – Documentation

Welcome to the **Task Analyzer** documentation.  
This system intelligently scores, sorts, and prioritizes tasks based on urgency, importance, effort, and dependencies. It also detects circular dependencies and provides recommendations for what the user should work on today.

This documentation covers all major components of the system:

## Visual Overview

```mermaid
flowchart TD
    A0["Task Scoring Algorithm
"]
    A1["Backend API Endpoints
"]
    A2["Task Data Structure
"]
    A3["Frontend Main Application
"]
    A4["Data Validation & Serialization
"]
    A5["Dependency Graph & Cycle Detection
"]
    A3 -- "Sends requests to" --> A1
    A1 -- "Utilizes for validation" --> A4
    A4 -- "Defines & validates format for" --> A2
    A1 -- "Invokes for processing" --> A0
    A0 -- "Uses for dependency analysis" --> A5
    A5 -- "Analyzes relationships in" --> A2
    A0 -- "Processes tasks in" --> A2
    A3 -- "Generates & displays tasks of" --> A2
```

## 📄 Table of Contents

- [01 — Task Data Structure](/docs/01_task_data_structure_.md)
- [02 — Frontend Application (React)](/docs/02_frontend_main_application_.md)
- [03 — Backend API Endpoints](/docs/03_backend_api_endpoints_.md)
- [04 — Task Scoring Algorithm](/docs/04_task_scoring_algorithm_.md)
- [05 — Dependency Graph & Cycle Detection](/docs/05_dependency_graph___cycle_detection_.md)
- [06 — Data Validation & Serialization](/docs/06_data_validation___serialization_.md)


---

## 📦 Overview

The system provides:

- A **Django REST API** for task analysis  
- A **React frontend** that allows adding tasks and analyzing them  
- Multiple **sorting strategies**  
- A robust **priority scoring engine**  
- Cycle detection for dependency graphs  
- Clean architecture, scalable design, and well-structured code  

Use this documentation as a reference when exploring or extending the system.
