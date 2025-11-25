import { useState } from 'react'
import './App.css'

const API_BASE = 'http://127.0.0.1:8000/api/tasks'

function priorityClass(score) {
  if (score >= 0.7) return 'priority-high'
  if (score >= 0.4) return 'priority-medium'
  return 'priority-low'
}

function App() {
  const [tasks, setTasks] = useState([])
  const [strategy, setStrategy] = useState('smart_balance')
  const [statusMsg, setStatusMsg] = useState('')
  const [statusType, setStatusType] = useState('ok')
  const [bulkJson, setBulkJson] = useState('')
  const [results, setResults] = useState([])
  const [suggestions, setSuggestions] = useState([])

  const [form, setForm] = useState({
    title: '',
    due_date: '',
    estimated_hours: '',
    importance: '5',
    dependencies: '',
  })

  const showStatus = (msg, type = 'ok') => {
    setStatusMsg(msg)
    setStatusType(type)
  }

  const handleFormChange = (e) => {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  const parseDependencies = (depStr) => {
    if (!depStr.trim()) return []
    return depStr
      .split(',')
      .map((s) => s.trim())
      .filter((s) => s.length > 0)
      .map((s) => s)
  }

  const handleAddTask = (e) => {
    e.preventDefault()
    const title = form.title.trim()
    if (!title) {
      showStatus('Title is required.', 'error')
      return
    }

    let estimatedHours = null
    if (form.estimated_hours.trim()) {
      const val = Number(form.estimated_hours)
      if (Number.isNaN(val) || val < 0) {
        showStatus('Estimated hours must be a non-negative number.', 'error')
        return
      }
      estimatedHours = val
    }

    let importance = 5
    if (form.importance.trim()) {
      const val = Number(form.importance)
      if (Number.isNaN(val) || val < 1 || val > 10) {
        showStatus('Importance must be between 1 and 10.', 'error')
        return
      }
      importance = val
    }

    const newTask = {
      id: String(tasks.length + 1),
      title,
      due_date: form.due_date || null,
      estimated_hours: estimatedHours,
      importance,
      dependencies: parseDependencies(form.dependencies),
    }

    setTasks((prev) => [...prev, newTask])
    setForm({
      title: '',
      due_date: '',
      estimated_hours: '',
      importance: '5',
      dependencies: '',
    })
    showStatus('Task added successfully.')
  }

  const handleLoadJson = () => {
    if (!bulkJson.trim()) {
      showStatus('Please paste JSON first.', 'error')
      return
    }
    try {
      const parsed = JSON.parse(bulkJson)
      if (!Array.isArray(parsed)) {
        showStatus('JSON must be an array of tasks.', 'error')
        return
      }
      const withIds = parsed.map((t, index) => ({
        id: t.id != null ? String(t.id) : String(index + 1),
        title: t.title ?? 'Untitled',
        due_date: t.due_date ?? null,
        estimated_hours:
          t.estimated_hours != null ? Number(t.estimated_hours) : null,
        importance: t.importance != null ? Number(t.importance) : 5,
        dependencies: t.dependencies ?? [],
      }))
      setTasks(withIds)
      showStatus('Tasks loaded from JSON.')
    } catch (err) {
      console.error(err)
      showStatus('Invalid JSON format.', 'error')
    }
  }

  const callAnalyze = async () => {
    if (tasks.length === 0) {
      showStatus('Add at least one task before analyzing.', 'error')
      return
    }
    showStatus('Analyzing tasks...')
    setResults([])

    try {
      const res = await fetch(`${API_BASE}/analyze/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ strategy, tasks }),
      })
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.error || `Server error (${res.status})`)
      }
      const data = await res.json()
      setResults(data.tasks || [])
      showStatus('Analysis complete.')
    } catch (err) {
      console.error(err)
      showStatus(err.message, 'error')
    }
  }

  const callSuggest = async () => {
    if (tasks.length === 0) {
      showStatus('Add at least one task before getting suggestions.', 'error')
      return
    }
    showStatus('Fetching suggestions...')
    setSuggestions([])

    try {
      const res = await fetch(`${API_BASE}/suggest/`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ strategy, tasks }),
      })
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.error || `Server error (${res.status})`)
      }
      const data = await res.json()
      setSuggestions(data.suggested_tasks || [])
      showStatus('Suggestions loaded.')
    } catch (err) {
      console.error(err)
      showStatus(err.message, 'error')
    }
  }

  return (
    <div className="app-root">
      <div className="container">
        <h1>Smart Task Analyzer</h1>

        <div className="sections-row">
          <section className="input-section">
            <h2>Input Tasks</h2>

            <form onSubmit={handleAddTask}>
              <div className="field">
                <label htmlFor="title">Title</label>
                <input
                  id="title"
                  name="title"
                  type="text"
                  value={form.title}
                  onChange={handleFormChange}
                  required
                />
              </div>

              <div className="field">
                <label htmlFor="due_date">Due Date</label>
                <input
                  id="due_date"
                  name="due_date"
                  type="date"
                  value={form.due_date}
                  onChange={handleFormChange}
                />
              </div>

              <div className="field">
                <label htmlFor="estimated_hours">Estimated Hours</label>
                <input
                  id="estimated_hours"
                  name="estimated_hours"
                  type="number"
                  min="0"
                  step="0.25"
                  value={form.estimated_hours}
                  onChange={handleFormChange}
                />
              </div>

              <div className="field">
                <label htmlFor="importance">Importance (1–10)</label>
                <input
                  id="importance"
                  name="importance"
                  type="number"
                  min="1"
                  max="10"
                  value={form.importance}
                  onChange={handleFormChange}
                />
              </div>

              <div className="field">
                <label htmlFor="dependencies">
                  Dependencies (IDs, comma-separated)
                </label>
                <input
                  id="dependencies"
                  name="dependencies"
                  type="text"
                  placeholder="e.g. 1,2"
                  value={form.dependencies}
                  onChange={handleFormChange}
                />
              </div>

              <button type="submit">Add Task</button>
            </form>

            <h2>Bulk JSON Input</h2>
            <textarea
              rows={6}
              value={bulkJson}
              onChange={(e) => setBulkJson(e.target.value)}
              placeholder='[{"id":1,"title":"Fix login bug","due_date":"2025-11-30","estimated_hours":3,"importance":8,"dependencies":[]}]
              '
            />
            <button onClick={handleLoadJson}>Load JSON Tasks</button>
          </section>

          <section className="controls-section">
            <h2>Analysis Settings</h2>

            <div className="field">
              <label htmlFor="strategy">Sorting Strategy</label>
              <select
                id="strategy"
                value={strategy}
                onChange={(e) => setStrategy(e.target.value)}
              >
                <option value="smart_balance">Smart Balance</option>
                <option value="fastest_wins">Fastest Wins (Low Effort)</option>
                <option value="high_impact">High Impact</option>
                <option value="deadline_driven">Deadline Driven</option>
              </select>
            </div>

            <div className="buttons">
              <button type="button" onClick={callAnalyze}>
                Analyze Tasks
              </button>
              <button type="button" onClick={callSuggest}>
                Get Today&apos;s Suggestions
              </button>
            </div>

            <div
              id="status"
              className={statusType === 'error' ? 'status-error' : 'status-ok'}
            >
              {statusMsg}
            </div>

            <h2>Current Tasks</h2>
            <ul className="task-list">
              {tasks.map((t) => (
                <li key={t.id}>
                  ID={t.id} | {t.title} | due={t.due_date || 'N/A'} | hours=
                  {t.estimated_hours ?? 'N/A'} | importance={t.importance}
                </li>
              ))}
            </ul>
          </section>
        </div>

        <section>
          <h2>Analyzed Tasks</h2>
          <div>
            {results.map((t) => (
              <div
                key={t.id}
                className={`task-card ${priorityClass(t.score)}`}
              >
                <div className="title">
                  ID={t.id} — {t.title}
                </div>
                <div className="score">
                  Priority score: {t.score.toFixed(3)}
                </div>
                <div className="meta">
                  Due: {t.due_date || 'N/A'} | Hours:{' '}
                  {t.estimated_hours ?? 'N/A'} | Importance: {t.importance}
                </div>
                <div className="meta">{t.explanation}</div>
                {t.issues && t.issues.length > 0 && (
                  <div className="issues">
                    Issues: {t.issues.join(' | ')}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>

        <section>
          <h2>Suggestions for Today</h2>
          <div>
            {suggestions.map((t) => (
              <div key={t.id} className="suggestion-card">
                <div className="title">
                  ID={t.id} — {t.title}
                </div>
                <div className="score">
                  Priority score: {t.score.toFixed(3)}
                </div>
                <div className="meta">
                  Due: {t.due_date || 'N/A'} | Hours:{' '}
                  {t.estimated_hours ?? 'N/A'} | Importance: {t.importance}
                </div>
                <div className="meta">{t.explanation}</div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}

export default App
