# Chapter 4: Task Scoring Algorithm

Welcome back! In [Chapter 3: Backend API Endpoints](03_backend_api_endpoints_.md), we learned how the frontend and backend of `TaskAnalyzer` communicate using specific web addresses and messages. The frontend sends your tasks to the backend, and the backend sends back processed information. But what exactly happens *inside* the backend when it receives your tasks? How does it figure out which task is most important?

This is where the **Task Scoring Algorithm** comes in. It's the "brain" of our `TaskAnalyzer`, acting like a personal productivity coach. Its job is to look at all your raw tasks and give each one a numerical "priority score." This score helps you quickly understand what to focus on.

## What Problem Does the Task Scoring Algorithm Solve?

Imagine you have a long to-do list:

*   "Buy milk" (due today, takes 15 min, low importance)
*   "Finish project report" (due next week, takes 8 hours, high importance, depends on "Analyze data")
*   "Send thank you notes" (no due date, takes 1 hour, medium importance)
*   "Analyze data" (due in 3 days, takes 4 hours, very high importance)

Which one should you do first? It's not always obvious! The Task Scoring Algorithm solves this by evaluating each task based on several factors and giving it a single, comparable score.

**Use Case: Prioritizing Your Tasks**

1.  You enter all your tasks into `TaskAnalyzer`.
2.  You click "Analyze Tasks".
3.  The backend takes your tasks and, using the Task Scoring Algorithm, assigns a priority score to each.
4.  It then sorts them, showing you the most important tasks at the top.

This algorithm makes smart decisions, helping you cut through the clutter and focus on what truly matters.

## The Ingredients of a Task Score

Our algorithm considers four main "ingredients" from each task (which come from our [Chapter 1: Task Data Structure](01_task_data_structure_.md)):

| Ingredient      | What it Means                                                      | Why it Matters                                            |
| :-------------- | :----------------------------------------------------------------- | :-------------------------------------------------------- |
| **Urgency**     | How soon the task is due.                                          | Tasks due sooner usually need more attention.             |
| **Importance**  | How critical or valuable the task is.                              | High-value tasks often lead to bigger rewards.            |
| **Effort**      | How long it will take to complete (`estimated_hours`).             | Quick wins (low effort) can boost morale and momentum.    |
| **Dependencies**| If other tasks are waiting for this one to be finished.            | Tasks that block others are often critical to complete.   |

The algorithm calculates a partial score for each of these factors and then combines them into one final score.

## Adjusting the Focus: Scoring Strategies

Sometimes, you might care more about deadlines, and other times, you might want to tackle easy tasks first. `TaskAnalyzer` allows you to choose different **strategies** to adjust how these ingredients are weighted:

| Strategy Name     | Focus                                              | Example weights (High number = more focus) |
| :---------------- | :------------------------------------------------- | :----------------------------------------- |
| **Fastest Wins**  | Prioritizes quick, easy tasks.                     | High Effort, Low Urgency/Importance        |
| **High Impact**   | Prioritizes important tasks.                       | High Importance, Medium Urgency            |
| **Deadline Driven** | Prioritizes tasks that are due soon.               | Very High Urgency                          |
| **Smart Balance** | A balanced approach, considering all factors.      | Balanced across all factors                |

This flexibility ensures the scores always align with your current goals.

## How it Works: A Step-by-Step Walkthrough

Let's trace what happens when you click "Analyze Tasks" in the frontend:

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Backend
    participant ScoringAlgorithm as Task Scoring Algorithm

    User->>Frontend: Clicks "Analyze Tasks"
    Frontend->>Backend: Sends tasks and chosen strategy (JSON)
    Backend->>ScoringAlgorithm: "Hey, score these tasks!"
    ScoringAlgorithm->>ScoringAlgorithm: Calculates urgency for each task
    ScoringAlgorithm->>ScoringAlgorithm: Calculates importance for each task
    ScoringAlgorithm->>ScoringAlgorithm: Calculates effort for each task
    ScoringAlgorithm->>ScoringAlgorithm: Checks dependencies and finds critical tasks
    ScoringAlgorithm->>ScoringAlgorithm: Combines scores based on strategy weights
    ScoringAlgorithm->>Backend: Returns scored tasks & any issues (e.g., circular dependencies)
    Backend-->>Frontend: Sends back JSON with scored tasks
    Frontend-->>User: Displays tasks sorted by priority score
```

1.  The **Frontend** (your browser) sends your tasks and the chosen `strategy` (like "Smart Balance") to the **Backend**.
2.  The **Backend** passes these tasks to the `Task Scoring Algorithm` (which lives in `backend/tasks/scoring.py`).
3.  The algorithm goes through each task and calculates its individual "ingredient" scores:
    *   **Urgency**: How close is the `due_date`?
    *   **Importance**: What is the `importance` level?
    *   **Effort**: How high is the `estimated_hours`? (Lower effort means higher "quick win" score).
    *   **Dependency**: How many other tasks are waiting for *this* task to be done? (We'll look at the details of dependencies in [Chapter 5: Dependency Graph & Cycle Detection](05_dependency_graph___cycle_detection_.md), but the algorithm uses its results here).
4.  It also checks for potential issues, like if tasks are stuck in a "circular dependency" (where Task A depends on B, and B depends on A!).
5.  All these individual scores are then combined using the `weights` from the chosen `strategy`.
6.  Finally, the algorithm returns the tasks, now with a new `score`, an `explanation` for that score, and any `issues`, back to the Backend.
7.  The **Backend** sends this enriched task list back to the **Frontend**, which then displays them to you, sorted by priority.

## Diving into the Scoring Code (`backend/tasks/scoring.py`)

The heart of the Task Scoring Algorithm is in the `backend/tasks/scoring.py` file. Let's look at some key functions.

### 1. The Main Scoring Function (`score_tasks`)

This is the central function that orchestrates everything.

```python
# backend/tasks/scoring.py
# ... (imports and helper functions) ...

def score_tasks(
    tasks: List[Dict[str, Any]],
    strategy: str = "smart_balance",
) -> Tuple[List[Dict[str, Any]], List[List[str]]]:
    """
    Main scoring function. Takes a list of tasks and a strategy.
    Returns: (scored_tasks, cycles_detected)
    """
    today = date.today()
    weights = get_strategy_weights(strategy) # Get weights for the chosen strategy

    # Calculate raw scores for all tasks for urgency, effort, importance
    # ... (detailed calculations happen here) ...

    # Build dependency graph and detect cycles (more in Chapter 5)
    graph = build_dependency_graph(tasks)
    cycles = detect_cycles(graph)

    scored_tasks: List[Dict[str, Any]] = []

    for idx, t in enumerate(tasks):
        # Normalize scores to a common scale (0-1)
        # Combine normalized scores with strategy weights
        # Add explanation and issues
        score = (
            weights["urgency"] * normalized_urgency
            + weights["importance"] * normalized_importance
            # ... and so on for effort and dependency ...
        )
        scored_tasks.append(
            {**t, "score": round(score, 4), "explanation": "...", "issues": "..."}
        )

    scored_tasks.sort(key=lambda x: x["score"], reverse=True) # Sort highest score first
    return scored_tasks, cycles
```

The `score_tasks` function takes your list of tasks and the `strategy`. It then:
*   Figures out which weights to use for the strategy.
*   Calculates initial scores for urgency, importance, and effort for *all* tasks.
*   Finds out which tasks depend on others and detects any circular dependencies.
*   Goes through each task, normalizes its individual scores (more on `normalize` below), combines them using the strategy's weights to get a final `score`.
*   Adds an `explanation` and any `issues` (like being part of a cycle).
*   Finally, it sorts all tasks by their new `score` (highest first) and returns them.

### 2. Computing Urgency

This function looks at the `due_date` to determine how urgent a task is.

```python
# backend/tasks/scoring.py
# ...
def compute_urgency_score(due: Optional[date], today: Optional[date] = None) -> float:
    """
    Higher value = more urgent. Past-due tasks get highest urgency.
    """
    if today is None:
        today = date.today()

    if due is None:
        return 0.5  # Neutral urgency if no due date

    days_diff = (due - today).days

    if days_diff < 0:
        return 1.2  # Overdue is very urgent!
    if days_diff == 0:
        return 1.0  # Due today is highly urgent
    # ... (other conditions for 1-3 days, 1 week, 2 weeks, etc.) ...
    return 0.3  # Far away dates have low urgency
```

This code assigns a numerical value. An overdue task gets a high urgency score (1.2), while a task far in the future gets a low score (0.3). If there's no due date, it gets a neutral score (0.5).

### 3. Computing Effort

We want to prioritize "quick wins" if the strategy allows. So, lower `estimated_hours` should lead to a *higher* score for the "effort" component.

```python
# backend/tasks/scoring.py
# ...
def compute_effort_score(hours: Optional[float]) -> float:
    """
    Higher value = more attractive (quick wins). We prefer lower effort.
    """
    if hours is None or hours <= 0:
        return 0.5  # Neutral if no hours specified
    # Using a logarithm ensures that very small efforts get a high score
    # and larger efforts get progressively lower, but not zero.
    return 1.0 / math.log(hours + 2, 10)
```

This function assigns a score where tasks with fewer `estimated_hours` (e.g., 1 hour) will have a higher `effort_score` (meaning they are more attractive as a "quick win"). Tasks with many hours will have a lower `effort_score`.

### 4. Computing Dependency Importance

If many other tasks are waiting for a specific task to finish, that task becomes more important to complete quickly.

```python
# backend/tasks/scoring.py
# ...
def compute_dependency_importance(tasks: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    For each task, count how many other tasks depend on it.
    More dependents => more important to complete early.
    """
    dependents_count: Dict[str, int] = {str(t.get("id")): 0 for t in tasks}
    for t in tasks:
        for dep in t.get("dependencies", []): # Check tasks this task *depends on*
            dep_id = str(dep)
            if dep_id in dependents_count:
                dependents_count[dep_id] += 1 # Increment count for the task being depended on
    return dependents_count
```

This function creates a map where each task ID is linked to how many *other* tasks depend on it. A task with `dependents_count` of 5 is more important than one with 0, as it "unlocks" more work.

### 5. Normalizing Scores

Since `urgency` might range from 0.3 to 1.2, `importance` from 1 to 10, and `effort` from 0.1 to 1.0, we need to bring them all to a common scale (0 to 1) before combining them. This is called **normalization**.

```python
# backend/tasks/scoring.py
# ...
def normalize(value: float, min_val: float, max_val: float) -> float:
    """
    Scales a value to be between 0 and 1, based on the min and max observed values.
    """
    if max_val == min_val:
        return 0.0 # If all values are the same, no difference to normalize
    return (value - min_val) / (max_val - min_val)
```

For example, if the lowest importance across all tasks is 1 and the highest is 10, an importance of 10 would normalize to 1.0, and an importance of 1 would normalize to 0.0. This makes sure all factors contribute fairly when combined.

### 6. Strategy Weights

This function simply provides the multiplication factors (weights) for each strategy.

```python
# backend/tasks/scoring.py
# ...
def get_strategy_weights(strategy: str) -> Dict[str, float]:
    """
    Defines weightings for urgency, importance, effort, and dependency for different strategies.
    """
    strategy = (strategy or "smart_balance").lower()
    if strategy == "fastest_wins":
        return {"urgency": 0.2, "importance": 0.2, "effort": 0.6, "dependency": 0.0}
    if strategy == "high_impact":
        return {"urgency": 0.2, "importance": 0.7, "effort": 0.0, "dependency": 0.1}
    # ... (other strategies) ...
    return {"urgency": 0.35, "importance": 0.35, "effort": 0.15, "dependency": 0.15} # Smart Balance
```
As you can see, for "Fastest Wins," `effort` (meaning quick wins) gets a much higher weight (0.6) compared to other factors, making tasks with low effort score higher. For "High Impact," `importance` gets the highest weight.

## Conclusion

The Task Scoring Algorithm is the intelligence that transforms your simple task list into an organized, prioritized action plan. By carefully evaluating tasks based on urgency, importance, effort, and dependencies, and then adjusting its focus based on your chosen strategy, it helps you conquer your to-do list effectively. It's truly like having a smart productivity assistant!

Now that we understand how tasks get their scores, let's dive deeper into one of the most interesting ingredients: dependencies. How does `TaskAnalyzer` understand relationships between tasks and detect tricky issues like circular dependencies?

[Chapter 5: Dependency Graph & Cycle Detection](05_dependency_graph___cycle_detection_.md)
