import { useCallback, useEffect, useRef, useState } from 'react'
import AuthForm from './components/AuthForm'
import ResultView from './components/ResultView'
import {
  clearToken,
  fetchHistory,
  fetchMe,
  fetchResult,
  getToken,
  startResearch,
} from './api'

const POLL_INTERVAL_MS = 2000
const MAX_POLLS = 45

export default function App() {
  const [username, setUsername] = useState(null)
  const [checkingSession, setCheckingSession] = useState(true)
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('idle')
  const [current, setCurrent] = useState(null)
  const [history, setHistory] = useState([])
  const [error, setError] = useState('')
  const pollTimer = useRef(null)

  // Restore an existing session on load.
  useEffect(() => {
    if (!getToken()) {
      setCheckingSession(false)
      return
    }
    fetchMe()
      .then((res) => setUsername(res.data.username))
      .catch(() => clearToken())
      .finally(() => setCheckingSession(false))
  }, [])

  const loadHistory = useCallback(() => {
    fetchHistory()
      .then((res) => setHistory(res.data))
      .catch(() => {})
  }, [])

  useEffect(() => {
    if (username) loadHistory()
  }, [username, loadHistory])

  // Clear any in-flight poll when the component unmounts.
  useEffect(() => () => clearTimeout(pollTimer.current), [])

  const poll = useCallback(
    (taskId, attempt = 0) => {
      if (attempt >= MAX_POLLS) {
        setStatus('idle')
        setError('Timed out waiting for the worker. Is the Celery worker running?')
        return
      }
      fetchResult(taskId)
        .then((res) => {
          const { status: taskStatus, result } = res.data
          if (taskStatus === 'completed') {
            setCurrent({
              query: result.query,
              result: result.result,
              sources: result.sources || [],
            })
            setStatus('idle')
            loadHistory()
          } else if (taskStatus === 'failed') {
            setStatus('idle')
            setError('The research task failed. Check the worker logs.')
          } else {
            pollTimer.current = setTimeout(
              () => poll(taskId, attempt + 1),
              POLL_INTERVAL_MS
            )
          }
        })
        .catch(() => {
          setStatus('idle')
          setError('Lost connection to the API.')
        })
    },
    [loadHistory]
  )

  const handleSubmit = (event) => {
    event.preventDefault()
    if (query.trim().length < 3) return
    setError('')
    setCurrent(null)
    setStatus('researching')
    startResearch(query.trim())
      .then((res) => poll(res.data.task_id))
      .catch((err) => {
        setStatus('idle')
        setError(err.response?.data?.detail || 'Could not start the research task.')
      })
  }

  const handleLogout = () => {
    clearToken()
    setUsername(null)
    setHistory([])
    setCurrent(null)
    setQuery('')
  }

  if (checkingSession) {
    return <div className="auth-shell"><p className="muted">Loading…</p></div>
  }

  if (!username) {
    return <AuthForm onAuthenticated={setUsername} />
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span className="brand-dot" />
          AI Research Agent
        </div>
        <div className="topbar-right">
          <span className="muted">{username}</span>
          <button className="btn btn-ghost" onClick={handleLogout}>
            Log out
          </button>
        </div>
      </header>

      <main className="layout">
        <section className="main-col">
          <form className="card search-card" onSubmit={handleSubmit}>
            <label className="field">
              <span>Research query</span>
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g. What are the main applications of quantum computing?"
                minLength={3}
                maxLength={500}
              />
            </label>
            <button
              className="btn btn-primary"
              type="submit"
              disabled={status === 'researching'}
            >
              {status === 'researching' ? 'Researching…' : 'Research'}
            </button>
          </form>

          {error && <p className="error standalone">{error}</p>}

          {status === 'researching' && (
            <div className="card pending-card">
              <div className="spinner" />
              <div>
                <strong>Searching the web and summarising…</strong>
                <p className="muted">This usually takes 10–30 seconds.</p>
              </div>
            </div>
          )}

          {current && <ResultView {...current} />}

          {!current && status === 'idle' && !error && (
            <div className="card empty-state">
              <p>Ask a research question to get started.</p>
            </div>
          )}
        </section>

        <aside className="side-col">
          <div className="card history-card">
            <h3 className="side-title">Recent research</h3>
            {history.length === 0 ? (
              <p className="muted">Nothing yet.</p>
            ) : (
              <ul className="history-list">
                {history.map((item) => (
                  <li key={item.id}>
                    <button
                      className="history-item"
                      onClick={() =>
                        setCurrent({
                          query: item.query,
                          result: item.result,
                          sources: item.sources,
                        })
                      }
                    >
                      <span className="history-query">{item.query}</span>
                      <span className="history-date">
                        {new Date(item.created_at).toLocaleString()}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </aside>
      </main>
    </div>
  )
}
