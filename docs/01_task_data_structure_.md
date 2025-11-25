# Chapter 1: Task Data Structure

Imagine you're planning your day, writing down all the things you need to do. For each task, you probably think about its name, when it's due, how long it might take, and how important it is. Sometimes, one task even depends on another being finished first!

In our `TaskAnalyzer` project, we need a way for both the part of the application you see (the "frontend") and the part that does the heavy lifting behind the scenes (the "backend") to agree on how to describe a task. Without this agreement, it would be like two people speaking different languages – they wouldn't understand each other!

This common way of describing a task is called the **Task Data Structure**. It's like a blueprint or a shared dictionary that both sides of our application use.

## Why Do We Need a Task Data Structure?

Let's use a simple example: You want to add a new task using the `TaskAnalyzer`.

**Use Case: Adding a New Task**

1.  You type in the task's details into a form on the `TaskAnalyzer` website (the **frontend**).
2.  You click "Add Task".
3.  The frontend then needs to send this information to the **backend** so it can process, score, and prioritize your task.

If the frontend sends the task's "importance" as a word (like "very important") but the backend expects a number (like "8"), they'll get confused! The Task Data Structure solves this by setting clear rules for what information each task must contain and what format that information should be in.

## The Properties of a Task

Our Task Data Structure defines several key properties for every task. Think of these as the essential pieces of information that make up a task:

| Property Name     | What it Means                                           | Example Value     |
| :---------------- | :------------------------------------------------------ | :---------------- |
| `id`              | A unique identifier for the task.                       | `"1"`             |
| `title`           | The main name or description of the task.               | `"Fix login bug"` |
| `due_date`        | When the task needs to be completed.                    | `"2025-11-30"`    |
| `estimated_hours` | How many hours you think it will take to finish.        | `3`               |
| `importance`      | How critical or valuable the task is (on a scale of 1-10). | `8`               |
| `dependencies`    | A list of other tasks that must be completed first.     | `["task-id-2"]`   |

These properties create a standard "contract." When the frontend sends a task to the backend, it promises to include these details in the agreed-upon format.

## How a Task Looks (The JSON Format)

In web applications, data is often exchanged using a format called **JSON** (JavaScript Object Notation). It's a human-readable way to represent structured data.

Here's an example of a task represented in our data structure using JSON:

```json
{
  "id": "1",
  "title": "Fix login bug",
  "due_date": "2025-11-30",
  "estimated_hours": 3,
  "importance": 8,
  "dependencies": []
}
```

This JSON snippet perfectly describes a task: "Fix login bug," due on November 30, 2025, estimated to take 3 hours, with an importance of 8, and no dependencies.

## Inside the `TaskAnalyzer`: How the Structure is Used

Let's trace how this data structure helps when you add a task.

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend

    User->>Frontend: Enters "Fix login bug" and task details
    Frontend->>Frontend: Creates a JSON object for the task
    Note over Frontend: Uses the Task Data Structure properties
    Frontend->>Backend: Sends the JSON task data via API
    Backend->>Backend: "Understands" the JSON structure
    Backend-->>Frontend: Confirms task received
    Frontend-->>User: Shows "Task added successfully!"
```

1.  **User Input:** You type details into the form in your browser (the `Frontend`).
2.  **Frontend Creates Task Object:** The frontend collects all your input (title, due date, etc.) and assembles it into a JavaScript object that matches our Task Data Structure.
3.  **Frontend Sends Data:** This JavaScript object is then converted into a JSON string and sent to the `Backend` through a special web address (an API endpoint).
4.  **Backend Receives and Interprets:** The backend receives the JSON string. Because it also "knows" the Task Data Structure, it can easily read and understand each piece of information (title, due date, etc.).
5.  **Backend Processes and Responds:** The backend performs its operations (like saving the task or preparing it for scoring) and sends a response back to the frontend.

### Frontend Side: Creating the Task Object

When you fill out the "Add Task" form in the `TaskAnalyzer` frontend (which is built with React), the application gathers your input and constructs a JavaScript object that looks exactly like our defined Task Data Structure.

You can see this happening in the `frontend/src/App.jsx` file:

```javascript
// ... inside the handleAddTask function in App.jsx ...
const newTask = {
  id: String(tasks.length + 1), // Assign a temporary ID
  title, // The title you typed in
  due_date: form.due_date || null, // The due date, or null if empty
  estimated_hours: estimatedHours, // The hours, or null if empty
  importance, // The importance level (1-10)
  dependencies: parseDependencies(form.dependencies), // A list of task IDs
};
setTasks((prev) => [...prev, newTask]); // Add the new task to the list
// ...
```

In this code, `newTask` is a JavaScript object. Notice how its "keys" (like `title`, `due_date`, `importance`) perfectly match the properties we defined in our Task Data Structure. This ensures that the data is ready to be sent to the backend in a consistent way.

### Backend Side: Expecting the Task Object

On the backend, our application (built with Django and Django REST Framework) uses something called a "serializer" to define what kind of data it *expects* to receive for a task. This serializer acts as a validator and a parser for the incoming JSON data.

Look at the `backend/tasks/serializers.py` file:

```python
from rest_framework import serializers

class TaskInputSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    title = serializers.CharField()
    due_date = serializers.CharField(required=False)
    estimated_hours = serializers.FloatField(required=False)
    importance = serializers.IntegerField(required=False)
    dependencies = serializers.ListField(child=serializers.CharField(), required=False)
```

This `TaskInputSerializer` class explicitly lists each property of our Task Data Structure: `id`, `title`, `due_date`, `estimated_hours`, `importance`, and `dependencies`. It also specifies what *type* of data each property should be (e.g., `CharField` for text, `IntegerField` for whole numbers, `FloatField` for numbers with decimals, `ListField` for a list).

*   `required=False` means that this piece of information is optional when creating or updating a task. For example, you don't *have* to provide a `due_date`.
*   `child=serializers.CharField()` for `dependencies` tells the serializer that the list will contain text values (which will be task IDs).

When the backend receives JSON data from the frontend, it uses this serializer to check if the data matches the expected structure. If it does, the backend can confidently process the task!

## Conclusion

The Task Data Structure is the fundamental building block of the `TaskAnalyzer` project. It ensures that no matter where a task originates (from a user's input, loaded from a file, or generated internally), everyone in the system understands what a "task" is and what information it contains. This consistency is crucial for the frontend and backend to communicate effectively and for the application to function reliably.

Now that we understand how tasks are structured, let's dive into how the frontend application allows users to create and manage them.

[Chapter 2: Frontend Main Application](02_frontend_main_application_.md)
