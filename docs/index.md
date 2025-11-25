# Tutorial: TaskAnalyzer

The `Smart Task Analyzer` is a mini-application designed to act as your *personal productivity coach*. It helps you **prioritize your tasks** by scoring them based on urgency, importance, estimated effort, and dependencies. This allows you to easily understand what to focus on next, ensuring you tackle the most critical items first.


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

## Chapters

1. [Task Data Structure
](01_task_data_structure_.md)
2. [Frontend Main Application
](02_frontend_main_application_.md)
3. [Backend API Endpoints
](03_backend_api_endpoints_.md)
4. [Task Scoring Algorithm
](04_task_scoring_algorithm_.md)
5. [Dependency Graph & Cycle Detection
](05_dependency_graph___cycle_detection_.md)
6. [Data Validation & Serialization
](06_data_validation___serialization_.md)