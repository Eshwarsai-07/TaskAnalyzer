# Smart Task Analyzer

Mini-application that scores and prioritizes tasks based on urgency, importance,
effort, and dependencies. Backend is built with Django + Django REST Framework,
and frontend with React (Vite).

## Project Structure

```text
task-analyzer/
  backend/
    manage.py
    requirements.txt
    task_analyzer/
      __init__.py
      settings.py
      urls.py
      wsgi.py
    tasks/
      __init__.py
      models.py
      serializers.py
      scoring.py
      views.py
      urls.py
      tests.py
      migrations/
        __init__.py
  frontend/
    index.html
    package.json
    vite.config.js
    src/
      main.jsx
      App.jsx
      App.css
  README.md
```

## Backend Setup

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

### API Endpoints

- `POST /api/tasks/analyze/`  
  Request body:
  ```json
  {
    "strategy": "smart_balance",
    "tasks": [
      {
        "title": "Fix login bug",
        "due_date": "2025-11-30",
        "estimated_hours": 3,
        "importance": 8,
        "dependencies": []
      }
    ]
  }
  ```

- `GET /api/tasks/suggest/`  
  Request body (JSON in GET, as per assignment):
  ```json
  {
    "strategy": "smart_balance",
    "tasks": [ ... ]
  }
  ```

Returns the top 3 tasks for today with explanations.

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open the URL shown in your terminal (usually `http://127.0.0.1:5173`).

The frontend allows you to:
- Add individual tasks via a form
- Paste a JSON array of tasks for bulk input
- Choose a strategy: Fastest Wins / High Impact / Deadline Driven / Smart Balance
- Analyze tasks and see sorted results with scores and explanations
- Get today's suggested top 3 tasks

## Running Tests

```bash
cd backend
source venv/bin/activate
python manage.py test
```

This runs unit tests for the scoring algorithm in `tasks/tests.py`.

## Notes

- Database: SQLite (Django default).
- No authentication implemented, as per assignment.
- CORS is enabled for all origins to simplify frontend-backend communication in development.
