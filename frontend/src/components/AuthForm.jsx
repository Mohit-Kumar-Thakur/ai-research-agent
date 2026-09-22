import { useState } from 'react'
import { login, signup, setToken } from '../api'

export default function AuthForm({ onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const isSignup = mode === 'signup'

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const response = isSignup
        ? await signup(username, email, password)
        : await login(username, password)
      setToken(response.data.access_token)
      onAuthenticated(response.data.username)
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(
        typeof detail === 'string'
          ? detail
          : detail?.[0]?.msg || 'Something went wrong. Is the API running?'
      )
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-shell">
      <form className="card auth-card" onSubmit={handleSubmit}>
        <h1 className="auth-title">AI Research Agent</h1>
        <p className="auth-subtitle">
          Autonomous web research, summarised with sources.
        </p>

        <div className="tabs">
          <button
            type="button"
            className={!isSignup ? 'tab tab-active' : 'tab'}
            onClick={() => setMode('login')}
          >
            Log in
          </button>
          <button
            type="button"
            className={isSignup ? 'tab tab-active' : 'tab'}
            onClick={() => setMode('signup')}
          >
            Sign up
          </button>
        </div>

        <label className="field">
          <span>Username</span>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            required
            minLength={3}
          />
        </label>

        {isSignup && (
          <label className="field">
            <span>Email</span>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
          </label>
        )}

        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isSignup ? 'new-password' : 'current-password'}
            required
            minLength={isSignup ? 8 : undefined}
          />
        </label>

        {isSignup && (
          <p className="hint">Minimum 8 characters.</p>
        )}

        {error && <p className="error">{error}</p>}

        <button className="btn btn-primary" type="submit" disabled={busy}>
          {busy ? 'Working…' : isSignup ? 'Create account' : 'Log in'}
        </button>
      </form>
    </div>
  )
}
