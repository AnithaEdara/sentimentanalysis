import React, { useState } from 'react'
import { login, register } from './api'

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('customer')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [mode, setMode] = useState('login') // or 'signup'

  const submit = async () => {
    setError(null)
    if (!username || !password) return setError('Username and password required')
    setLoading(true)
    try {
      if (mode === 'login') {
        const res = await login(username, password)
        const { token, role: r, username: u } = res.data
        onLogin({ token, role: r, username: u })
      } else {
        const res = await register(username, password, role)
        const { token, role: r, username: u } = res.data
        onLogin({ token, role: r, username: u })
      }
    } catch (e) {
      setError(e?.response?.data?.error || e.message)
    } finally {
      setLoading(false)
    }
  }

 return (
  <div
    className="card"
    style={{
      width: 480,
      padding: '50px 45px',
      margin: '70px auto',   // moved slightly up
      borderRadius: '20px'
    }}
  >
    <h2 style={{ marginBottom: 25, fontSize: 26 }}>
      {mode === 'login' ? 'Sign In' : 'Sign Up'}
    </h2>

    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <input
        value={username}
        onChange={e => setUsername(e.target.value)}
        placeholder="Username"
        style={{ height: 45 }}
      />

      <input
        value={password}
        onChange={e => setPassword(e.target.value)}
        placeholder="Password"
        type="password"
        style={{ height: 45 }}
      />

      {mode === 'signup' && (
        <select
          value={role}
          onChange={e => setRole(e.target.value)}
          style={{ height: 45 }}
        >
          <option value="customer">Customer</option>
          <option value="admin">Admin</option>
        </select>
      )}

      <div style={{ display: 'flex', gap: 12 }}>
        <button
          className="btn primary"
          onClick={submit}
          disabled={loading}
          style={{ height: 45, flex: 1 }}
        >
          {loading
            ? (mode === 'login' ? 'Signing...' : 'Signing up...')
            : (mode === 'login' ? 'Sign In' : 'Sign Up')}
        </button>

        <button
          onClick={() => setMode(mode === 'login' ? 'signup' : 'login')}
          style={{
            height: 45,
            padding: '0 18px',
            background: '#e2e8f0',
            color: '#0f172a',   // ✅ FIXED TEXT COLOR
            border: 'none',
            borderRadius: 10,
            fontWeight: 500,
            cursor: 'pointer'
          }}
        >
          {mode === 'login' ? 'Create Account' : 'Have an account?'}
        </button>
      </div>

      {error && <div style={{ color: '#fecaca' }}>{error}</div>}
    </div>
  </div>
)
}