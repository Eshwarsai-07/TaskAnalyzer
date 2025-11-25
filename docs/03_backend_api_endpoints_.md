# Chapter 3: Backend API Endpoints

Welcome back! In [Chapter 1: Task Data Structure](01_task_data_structure_.md), we defined the blueprint for our tasks, and in [Chapter 2: Frontend Main Application](02_frontend_main_application_.md), we explored the part of `TaskAnalyzer` you interact with – the user interface that gathers your input. Now, it's time to bridge the gap between what you see (the frontend) and what happens behind the scenes (the backend).

## What are Backend API Endpoints?

Imagine you're at a very efficient post office. You don't walk into the back room to sort mail yourself. Instead, you go to specific service windows: one for "sending a package," another for "buying stamps," and so on. Each window has a clear purpose, you hand over certain information (your package, money), and you get something back (a receipt, stamps).

In the world of `TaskAnalyzer`, **Backend API Endpoints** are these "service windows." They are specific web addresses (URLs) that the frontend uses to talk to the backend. When you click "Analyze Tasks" or "Get Today's Suggestions" in the frontend, it's like you're sending a message to a specific service window at our backend post office.

The core problem they solve is **communication**: How does the frontend tell the backend what to do, and how does the backend send information back?

### Use Case: Getting Task Analysis and Suggestions

Let's look at the key actions you perform in `TaskAnalyzer` that involve talking to the backend:

1.  **Analyze All Tasks:** You've entered a bunch of tasks, chosen a sorting strategy (like "Smart Balance"), and now you want the backend to calculate priority scores and sort them.
2.  **Get Today's Suggestions:** You want the backend to look at all your tasks and tell you the top 3 most important ones to work on *today*.

For each of these, the frontend needs a specific "address" and "instruction" to send to the backend.

## The Building Blocks of an API Endpoint

An API Endpoint is more than just a URL. It involves a few key pieces of information for effective communication:

| Component       | What it Means                                                               | Example for `TaskAnalyzer`                                   |
| :-------------- | :-------------------------------------------------------------------------- | :----------------------------------------------------------- |
| **URL (Address)** | The specific web address to send the request to.                            | `http://127.0.0.1:8000/api/tasks/analyze/`                   |
| **HTTP Method** | The "type" of request, indicating the action you want to perform.           | `POST` (to send new data for processing), `GET` (to ask for information) |
| **Request Body** | The data you're sending to the backend (like the task details).             | A JSON object containing your tasks and selected strategy.   |
| **Response**    | The data the backend sends back after processing your request.              | A JSON object with scored tasks, suggestions, or error messages. |

## How `TaskAnalyzer` Uses API Endpoints

Let's trace how the frontend uses API endpoints for our "Analyze Tasks" use case.

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend

    User->>Frontend: Clicks "Analyze Tasks" button
    Frontend->>Frontend: Gathers current tasks & strategy
    Note over Frontend: Prepares data in JSON format
    Frontend->>Backend: Sends POST request to /api/tasks/analyze/
    Backend->>Backend: Receives tasks and strategy
    Note over Backend: Triggers task scoring logic ([Chapter 4: Task Scoring Algorithm](04_task_scoring_algorithm_.md))
    Backend-->>Frontend: Sends back JSON response (scored tasks)
    Frontend->>Frontend: Displays analyzed tasks to user
    Frontend-->>User: Shows sorted, scored tasks
```

1.  **User Action:** You click the "Analyze Tasks" button on the `TaskAnalyzer` webpage.
2.  **Frontend Prepares Request:** The frontend collects all the tasks you've entered and the strategy you selected. It packages this information into a neatly formatted JSON object.
3.  **Frontend Sends Request:** It then sends this JSON data to the backend using a `POST` method to the specific API endpoint: `/api/tasks/analyze/`.
4.  **Backend Processes Request:** The backend receives the request, reads the JSON data, performs the task scoring and sorting (which we'll explore in [Chapter 4: Task Scoring Algorithm](04_task_scoring_algorithm_.md)).
5.  **Backend Sends Response:** Once processing is done, the backend sends back a JSON response containing the newly scored and prioritized tasks.
6.  **Frontend Displays Response:** The frontend receives this response and updates the "Analyzed Tasks" section of the page for you to see.

## Frontend Code: Making the Call (`App.jsx`)

The `TaskAnalyzer` frontend (built with React) uses a built-in browser feature called `fetch` to send requests to API endpoints.

First, the frontend knows the base address of our backend:

```javascript
// frontend/src/App.jsx
const API_BASE = 'http://127.0.0.1:8000/api/tasks' // The starting point for all our task-related endpoints
// ...
```
This `API_BASE` variable is like knowing the main address of the post office. All our specific "windows" (endpoints) will be extensions of this.

### Calling the "Analyze Tasks" Endpoint (`POST`)

When you click "Analyze Tasks," the `callAnalyze` function is triggered:

```javascript
// frontend/src/App.jsx
// ...
const callAnalyze = async () => {
  // ... (validation and status updates) ...

  try {
    const res = await fetch(`${API_BASE}/analyze/`, { // The full URL: http://127.0.0.1:8000/api/tasks/analyze/
      method: 'POST', // We are sending data to be processed
      headers: { 'Content-Type': 'application/json' }, // Telling the backend we're sending JSON
      body: JSON.stringify({ strategy, tasks }), // Our tasks and strategy, converted to a JSON string
    })
    // ... (error handling) ...
    const data = await res.json() // Parse the JSON response from the backend
    setResults(data.tasks || []) // Update the frontend to display the scored tasks
    // ... (status updates) ...
  } catch (err) {
    console.error(err)
    // ... (error display) ...
  }
}
// ...
```
Here's what's happening:
*   `fetch(`${API_BASE}/analyze/`)`: This constructs the full URL for the "analyze" endpoint.
*   `method: 'POST'`: This tells the backend we're *sending* data to be processed, rather than just asking for data.
*   `body: JSON.stringify({ strategy, tasks })`: This takes the `strategy` (e.g., "smart\_balance") and the list of `tasks` (which follow our [Task Data Structure](01_task_data_structure_.md)) and converts them into a text format (JSON string) that the backend can understand.
*   `await res.json()`: After the backend responds, this line takes the backend's response and converts it from a JSON string back into a JavaScript object so the frontend can easily work with it.

### Calling the "Suggest Tasks" Endpoint (`GET`)

Similarly, when you click "Get Today's Suggestions," the `callSuggest` function is used:

```javascript
// frontend/src/App.jsx
// ...
const callSuggest = async () => {
  // ... (validation and status updates) ...

  try {
    const res = await fetch(`${API_BASE}/suggest/`, { // The full URL: http://127.0.0.1:8000/api/tasks/suggest/
      method: 'GET', // We are requesting data (suggestions)
      headers: { 'Content-Type': 'application/json' }, // Still sending JSON, even for GET
      body: JSON.stringify({ strategy, tasks }), // Tasks and strategy sent as JSON
    })
    // ... (error handling) ...
    const data = await res.json() // Parse the JSON response
    setSuggestions(data.suggested_tasks || []) // Update the frontend to display suggestions
    // ... (status updates) ...
  } catch (err) {
    console.error(err)
    // ... (error display) ...
  }
}
// ...
```
For `suggest_tasks`, we use `method: 'GET'` because we are primarily *retrieving* information (the suggestions) based on the tasks we provide. Even though `GET` requests usually don't have a `body`, the assignment specifically requests it for this endpoint, so we send the `strategy` and `tasks` in the `body` just like with `POST`.

## Backend Code: Receiving and Responding

Now, let's see how the backend sets up these "service windows" and handles the incoming requests. Our backend uses Django, a Python web framework, and Django REST Framework for building APIs.

### 1. Mapping URLs to Functions (`urls.py`)

Just like a post office has signs pointing to each window, the backend needs to know which function to run for each URL. This is handled by `urls.py` files.

First, the main `task_analyzer/urls.py` directs traffic to the `tasks` application:

```python
# backend/task_analyzer/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/tasks/', include('tasks.urls')), # All URLs starting with /api/tasks/ go to tasks.urls
]
```
This line `path('api/tasks/', include('tasks.urls'))` means any request to `http://127.0.0.1:8000/api/tasks/...` will be handled by the `tasks` application's URL configuration.

Next, `tasks/urls.py` defines the specific endpoints for analyzing and suggesting tasks:

```python
# backend/tasks/urls.py
from django.urls import path
from . import views # Import our view functions

urlpatterns = [
    path('analyze/', views.analyze_tasks, name='analyze_tasks'), # Handles /api/tasks/analyze/
    path('suggest/', views.suggest_tasks, name='suggest_tasks'), # Handles /api/tasks/suggest/
]
```
Here:
*   `path('analyze/', views.analyze_tasks, ...)` links the URL `/analyze/` (which becomes `http://127.0.0.1:8000/api/tasks/analyze/`) to a Python function called `analyze_tasks` inside the `views.py` file.
*   Similarly, `/suggest/` is linked to `suggest_tasks`.

### 2. The Backend "Service Windows" (`views.py`)

The `analyze_tasks` and `suggest_tasks` functions in `backend/tasks/views.py` are the actual "service windows" that receive the requests and perform the logic.

#### The `analyze_tasks` Endpoint

```python
# backend/tasks/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import json # Used for GET body parsing

# ... (Helper functions like _prepare_tasks_from_request and score_tasks are in other files) ...

@api_view(["POST"]) # This decorator makes it an API view and only allows POST requests
def analyze_tasks(request):
    """
    POST /api/tasks/analyze/
    Receives tasks and a strategy, returns scored tasks.
    """
    strategy = request.data.get("strategy", "smart_balance") # Get strategy from request body
    raw_tasks = request.data.get("tasks") # Get the list of tasks from request body

    if raw_tasks is None:
        return Response({"error": "`tasks` field is required."}, status=status.HTTP_400_BAD_REQUEST)

    # ... (Error handling and data preparation using _prepare_tasks_from_request) ...

    scored_tasks, cycles = score_tasks(tasks, strategy=strategy) # Call the scoring logic
    return Response( # Send back a JSON response
        {
            "strategy": strategy,
            "cycles_detected": cycles,
            "tasks": scored_tasks,
        },
        status=status.HTTP_200_OK, # HTTP 200 OK means success
    )
```
*   `@api_view(["POST"])`: This is a special decorator from Django REST Framework. It tells Django that this `analyze_tasks` function is an API endpoint and that it should **only accept `POST` requests**. If you tried to send a `GET` request to this endpoint, the backend would reject it.
*   `request`: This object contains all the details of the incoming request, including the data sent by the frontend.
*   `request.data.get("strategy", "smart_balance")`: This line safely extracts the `strategy` value from the JSON body sent by the frontend. If `strategy` isn't provided, it defaults to "smart\_balance."
*   `score_tasks(...)`: This calls the main logic for scoring the tasks (covered in [Chapter 4: Task Scoring Algorithm](04_task_scoring_algorithm_.md)).
*   `return Response(...)`: This creates the JSON response that is sent back to the frontend. `status=status.HTTP_200_OK` indicates that the request was successful.

#### The `suggest_tasks` Endpoint

```python
# backend/tasks/views.py
# ... (imports and helper functions) ...

@api_view(["GET"]) # This endpoint only accepts GET requests
def suggest_tasks(request):
    """
    GET /api/tasks/suggest/
    Returns top 3 tasks for today.
    """
    try:
        raw_body = request.body.decode("utf-8") or "{}"
        data = json.loads(raw_body) # Manually parse JSON from GET body
    except json.JSONDecodeError:
        return Response({"error": "Invalid JSON body."}, status=status.HTTP_400_BAD_REQUEST)

    strategy = data.get("strategy", "smart_balance")
    raw_tasks = data.get("tasks")

    if raw_tasks is None:
        return Response({"error": "`tasks` field is required in request body."}, status=status.HTTP_400_BAD_REQUEST)

    # ... (Error handling and data preparation) ...

    scored_tasks, cycles = score_tasks(tasks, strategy=strategy)
    top_three = scored_tasks[:3] # Get only the top 3 tasks

    return Response( # Send back a JSON response with suggestions
        {
            "strategy": strategy,
            "cycles_detected": cycles,
            "suggested_tasks": top_three,
        },
        status=status.HTTP_200_OK,
    )
```
*   `@api_view(["GET"])`: This ensures that only `GET` requests are allowed for this endpoint.
*   `json.loads(raw_body)`: For `GET` requests, Django REST Framework doesn't automatically parse the body into `request.data`. So, we manually decode the raw request body and parse it as JSON. This is why the frontend still sends a `body` with `GET` for this specific endpoint, as specified in the assignment.
*   `top_three = scored_tasks[:3]`: After scoring all tasks, this line simply takes the first three (highest priority) tasks to return as suggestions.

## Conclusion

Backend API Endpoints are the backbone of communication in `TaskAnalyzer`. They provide structured "service windows" for the frontend to request specific operations from the backend, such as analyzing tasks or getting suggestions. By agreeing on URLs, HTTP methods, and the format of request and response bodies (using our [Task Data Structure](01_task_data_structure_.md)), the frontend and backend can work together seamlessly to deliver a powerful task management experience.

Now that we understand how the frontend and backend talk to each other, let's dive into the exciting part: how `TaskAnalyzer` actually calculates those priority scores!

[Chapter 4: Task Scoring Algorithm](04_task_scoring_algorithm_.md)
