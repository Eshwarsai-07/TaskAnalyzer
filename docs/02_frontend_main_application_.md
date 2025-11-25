# Chapter 2: Frontend Main Application

Welcome back! In [Chapter 1: Task Data Structure](01_task_data_structure_.md), we learned about the shared blueprint for describing tasks in `TaskAnalyzer`. This blueprint ensures that everyone (different parts of our application) understands what a task is. Now, let's explore the part of `TaskAnalyzer` you actually *see* and *interact* with every day: the **Frontend Main Application**.

## What is the Frontend Main Application?

Imagine `TaskAnalyzer` is a complex machine designed to help you manage tasks. The **Frontend Main Application** is like the machine's control panel. It's the primary user interface component that lives in your web browser. Everything you click, type, or see on the `TaskAnalyzer` website is part of this frontend application.

It's the brain behind your interaction:
*   It provides the forms where you add new tasks.
*   It offers buttons to trigger actions like analyzing your tasks or getting suggestions.
*   It displays all the results, showing you task scores, dependencies, and more.

The main problem it solves is simple: **how do you, the user, tell the `TaskAnalyzer` what to do?** You can't just talk to the computer and expect it to understand "add a task called 'Buy milk' due tomorrow." The frontend gives you a friendly way to input this information and see the results.

### Use Case: Adding a New Task (Revisited)

Let's revisit our core use case from Chapter 1. You want to add a new task: "Fix login bug."

1.  You open `TaskAnalyzer` in your browser.
2.  You see a form with fields for "Title," "Due Date," "Estimated Hours," and so on.
3.  You type "Fix login bug" into the Title field.
4.  You fill in other details like "2025-11-30" for Due Date.
5.  You click the "Add Task" button.

The Frontend Main Application is what makes all these steps possible. It takes your input, packages it up according to the [Task Data Structure](01_task_data_structure_.md), and then sends it off to the "behind-the-scenes" part of the application for processing.

## The Control Panel: Your Interaction Point

Think of the frontend as having a few key responsibilities:

| Responsibility       | What it Means                                                                | Example in `TaskAnalyzer`                                   |
| :------------------- | :--------------------------------------------------------------------------- | :---------------------------------------------------------- |
| **Input Forms**      | Provides fields for you to type in information.                              | The "Add Task" form where you enter task details.           |
| **Action Buttons**   | Gives you buttons to trigger specific actions.                               | "Add Task," "Analyze Tasks," "Get Today's Suggestions."     |
| **Display Results**  | Shows you the output of the application's processing.                        | The list of `Analyzed Tasks` with their priority scores.    |
| **Orchestrator**     | Manages the flow of what you see and when.                                   | After adding a task, it updates the "Current Tasks" list.   |
| **The Bridge**       | Translates your actions into requests that the backend can understand.       | When you click "Analyze Tasks," it sends your tasks to the backend. |

It's like the translator between you and the rest of the `TaskAnalyzer` system.

## How the Frontend Works: A Step-by-Step Example

Let's trace how the Frontend Main Application handles adding a task.

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend

    User->>Frontend: Types task details into form
    Note over Frontend: Collects input (title, due_date, etc.)
    User->>Frontend: Clicks "Add Task" button
    Frontend->>Frontend: Creates a JavaScript object (Task Data Structure)
    Frontend->>Backend: Sends task data (JSON) to process
    Note over Backend: Backend receives and saves the task
    Backend-->>Frontend: Confirms task saved
    Frontend-->>Frontend: Updates current task list
    Frontend-->>User: Shows "Task added successfully!"
```

1.  **You Enter Data:** You type values into the input fields provided by the frontend.
2.  **Frontend Collects Input:** The frontend application listens for your typing and updates its internal memory (state) with what you've entered.
3.  **You Trigger Action:** You click the "Add Task" button.
4.  **Frontend Prepares Data:** The frontend takes all the details you typed and packages them into a single JavaScript object. This object strictly follows our agreed-upon [Task Data Structure](01_task_data_structure_.md).
5.  **Frontend Communicates with Backend:** The frontend then sends this neatly packaged task data to the [Backend API Endpoints](03_backend_api_endpoints_.md).
6.  **Backend Processes:** The backend receives the data, processes it (e.g., saves it), and sends a confirmation back.
7.  **Frontend Updates Display:** The frontend receives the confirmation, updates the list of tasks you see on the screen, and shows you a success message.

## Diving into the Frontend Code (`App.jsx`)

The `TaskAnalyzer` frontend is built using React, a popular JavaScript library for building user interfaces. The core of our frontend application lives in `frontend/src/App.jsx`. Let's look at key parts related to adding a task.

### 1. Managing Form Input

When you type into a form field, the frontend needs to remember what you typed. React uses something called "state" for this.

In `frontend/src/App.jsx`, you'll see this:

```javascript
// frontend/src/App.jsx
// ...
const [form, setForm] = useState({
  title: '',
  due_date: '',
  estimated_hours: '',
  importance: '5',
  dependencies: '',
})

const handleFormChange = (e) => {
  const { name, value } = e.target
  setForm((prev) => ({ ...prev, [name]: value }))
}
// ...
```

*   `useState` is a special React tool that lets our component "remember" information. Here, `form` holds all the current values you've typed into the task-adding form (like `title`, `due_date`, etc.). `setForm` is a function used to update these values.
*   `handleFormChange` is a function that gets called every time you type something into an input field. It takes the new value (`e.target.value`) and updates the `form` state, ensuring the component always knows what's in the input fields.

### 2. The Task Input Form

This is the actual visual part of the form that takes your input.

```javascript
// frontend/src/App.jsx
// ...
<form onSubmit={handleAddTask}>
  <div className="field">
    <label htmlFor="title">Title</label>
    <input
      id="title"
      name="title" // Matches the 'title' in our form state
      type="text"
      value={form.title} // Displays the current 'title' from state
      onChange={handleFormChange} // Calls handleFormChange when you type
      required
    />
  </div>
  {/* ... other input fields for due_date, estimated_hours, etc. ... */}
  <button type="submit">Add Task</button>
</form>
// ...
```

*   The `<form>` tag has `onSubmit={handleAddTask}`. This means when you click the "Add Task" button, the `handleAddTask` function will run.
*   Each `<input>` field has a `name` attribute (like `name="title"`), which helps `handleFormChange` know *which* part of the `form` state to update.
*   The `value={form.title}` part means the input field always shows what's currently stored in our `form` state.
*   `onChange={handleFormChange}` is the connection: whenever you type, `handleFormChange` updates the state, and the input field then displays the *new* state.

### 3. Adding the Task (The Bridge to Data Structure)

When you hit "Add Task," the `handleAddTask` function springs into action. This is where the frontend takes your form input and turns it into our standard [Task Data Structure](01_task_data_structure_.md).

```javascript
// frontend/src/App.jsx
// ...
const handleAddTask = (e) => {
  e.preventDefault() // Prevents the browser from reloading

  // ... (Input validation logic for title, hours, importance) ...

  const newTask = {
    id: String(tasks.length + 1), // Assigns a unique ID
    title, // The title you typed
    due_date: form.due_date || null, // Your due date
    estimated_hours: estimatedHours, // Your estimated hours
    importance, // Your importance level
    dependencies: parseDependencies(form.dependencies), // List of task IDs
  }

  setTasks((prev) => [...prev, newTask]) // Adds the new task to the list
  // ... (Code to clear the form and show status message) ...
}
// ...
```

*   `e.preventDefault()` stops the browser from doing its default form submission, which would refresh the page.
*   The `newTask` object is created here. Notice how its "keys" (`id`, `title`, `due_date`, etc.) perfectly match the properties defined in our [Task Data Structure](01_task_data_structure_.md). This ensures consistency.
*   `setTasks((prev) => [...prev, newTask])` updates the list of tasks displayed on the screen, adding your newly created task. `tasks` is another `useState` variable that holds all the tasks currently in the frontend.

### 4. Displaying Current and Analyzed Tasks

The frontend also takes care of showing you the tasks you've added and the results of the analysis.

```javascript
// frontend/src/App.jsx
// ...
<h2>Current Tasks</h2>
<ul className="task-list">
  {tasks.map((t) => ( // Loop through each task in the 'tasks' state
    <li key={t.id}>
      ID={t.id} | {t.title} | due={t.due_date || 'N/A'} | hours=
      {t.estimated_hours ?? 'N/A'} | importance={t.importance}
    </li>
  ))}
</ul>

<h2>Analyzed Tasks</h2>
<div>
  {results.map((t) => ( // Loop through tasks received from analysis
    <div
      key={t.id}
      className={`task-card ${priorityClass(t.score)}`} // Add styling based on score
    >
      <div className="title">
        ID={t.id} — {t.title}
      </div>
      <div className="score">
        Priority score: {t.score.toFixed(3)}
      </div>
      {/* ... other details like meta, explanation, issues ... */}
    </div>
  ))}
</div>
// ...
```

*   The `tasks.map(...)` part iterates over the `tasks` array (which holds all the tasks you've added) and creates an `<li>` element for each one, displaying its details.
*   Similarly, `results.map(...)` displays the tasks after they've been sent to the backend for analysis and returned with a score. The `priorityClass(t.score)` function dynamically adds a CSS class to visually highlight the task's priority (red for high, orange for medium, green for low).

### 5. Communicating with the Backend

While the detailed explanation of how the frontend sends data to the backend will be covered in [Chapter 3: Backend API Endpoints](03_backend_api_endpoints_.md), it's important to understand that the frontend uses standard web communication methods to do this.

For example, when you click "Analyze Tasks," the `callAnalyze` function runs:

```javascript
// frontend/src/App.jsx
// ...
const callAnalyze = async () => {
  // ... (validation if tasks are present) ...
  showStatus('Analyzing tasks...')
  setResults([])

  try {
    const res = await fetch(`${API_BASE}/analyze/`, { // Makes a request to the backend
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ strategy, tasks }), // Sends tasks in JSON format
    })
    // ... (error handling and processing the response) ...
    const data = await res.json()
    setResults(data.tasks || []) // Updates results state with data from backend
    showStatus('Analysis complete.')
  } catch (err) {
    console.error(err)
    showStatus(err.message, 'error')
  }
}
// ...
```

*   The `fetch` function is a built-in browser tool used to send network requests.
*   `method: 'POST'` indicates we're sending data to create or update something.
*   `body: JSON.stringify({ strategy, tasks })` takes our current `strategy` and the list of `tasks` (all structured according to our [Task Data Structure](01_task_data_structure_.md)) and converts them into a JSON string, which is the "language" the backend expects.
*   Once the backend responds, `data = await res.json()` reads the JSON response, and `setResults(data.tasks || [])` updates the display with the analyzed tasks.

## Conclusion

The Frontend Main Application is your window into the `TaskAnalyzer` world. It's the user-friendly control panel that translates your intentions (like "add task" or "analyze tasks") into structured data (using our [Task Data Structure](01_task_data_structure_.md)) and sends it to the deeper parts of the application. It then takes the results from the backend and presents them back to you in an easy-to-understand way.

Now that we understand how the frontend gathers your input and prepares data, let's explore how it actually communicates with the "behind-the-scenes" part of `TaskAnalyzer`.

[Chapter 3: Backend API Endpoints](03_backend_api_endpoints_.md)