import React, { useEffect, useState } from 'react'
import { getHistory, getStats, clearHistory, getMyHistory } from './api'

export default function SentimentDashboard() {
  const [history, setHistory] = useState([])
  const [stats, setStats] = useState({ Positive: 0, Negative: 0, Neutral: 0 })
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const role = localStorage.getItem('role') || 'customer'

      if (role === 'admin') {
        const [h, s] = await Promise.all([getHistory(), getStats()])
        setHistory(h.data)
        setStats(s.data)
      } else {
        const h = await getMyHistory()
        const rows = h.data || []
        setHistory(rows)

        const counts = { Positive: 0, Negative: 0, Neutral: 0 }
        rows.forEach(r => {
          counts[r.sentiment] = (counts[r.sentiment] || 0) + 1
        })
        setStats(counts)
      }
    } catch (e) {
      console.error('SentimentDashboard error:', e?.response || e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleClear = async () => {
    if (!window.confirm('Clear entire history?')) return
    try {
      await clearHistory()
      load()
    } catch (e) {
      console.error('Clear error:', e)
    }
  }

  if (loading) {
    return (
      <div className="dashboard-content">
        <h2>Dashboard</h2>
        <div>Loading...</div>
      </div>
    )
  }

  return (
    <div className="dashboard-content">

      <h2>Dashboard</h2>

      {/* SUMMARY COUNTS */}
      <div style={{
        display: 'flex',
        gap: 20,
        marginBottom: 20
      }}>
        <SummaryCard title="Positive" value={stats.Positive} color="#22c55e" />
        <SummaryCard title="Negative" value={stats.Negative} color="#ef4444" />
        <SummaryCard title="Neutral" value={stats.Neutral} color="#94a3b8" />
      </div>

      {/* ACTION BUTTONS */}
      <div style={{ marginBottom: 25, display: 'flex', gap: 10 }}>
        <button className="btn danger" onClick={handleClear}>
          Clear History
        </button>
        <button className="btn refresh" onClick={load}>
          Refresh
        </button>
      </div>

      {/* SCROLLABLE CONVERSATIONS */}
      <div style={{
        maxHeight: 450,
        overflowY: 'auto',
        paddingRight: 6
      }}>

        {history.map((r) => (
          <div
            key={r.id}
            style={{
              background: 'rgba(255,255,255,0.05)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: 18,
              padding: 20,
              marginBottom: 20
            }}
          >

            {/* CUSTOMER SECTION */}
            <div style={{ marginBottom: 16 }}>
              <div style={{
                fontSize: 13,
                fontWeight: 600,
                color: '#22c55e',
                marginBottom: 6
              }}>
                Customer
              </div>

              <div style={{
                background: 'rgba(100,116,139,0.35)',
                padding: 12,
                borderRadius: 12
              }}>
                {r.message}
              </div>

              <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 6 }}>
                {r.timestamp}
              </div>
            </div>

            {/* ADMIN SECTION */}
            <div style={{ marginBottom: 16 }}>
              <div style={{
                fontSize: 13,
                fontWeight: 600,
                color: '#3b82f6',
                marginBottom: 6
              }}>
                Admin
              </div>

              <div style={{
                background: 'rgba(59,130,246,0.35)',
                padding: 12,
                borderRadius: 12
              }}>
                {r.admin_reply ? r.admin_reply : 'Awaiting response...'}
              </div>

              {r.reply_timestamp && (
                <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 6 }}>
                  {r.reply_timestamp}
                </div>
              )}
            </div>

            {/* STATUS BADGE */}
            <div style={{
              display: 'inline-block',
              padding: '6px 14px',
              borderRadius: 20,
              fontSize: 12,
              fontWeight: 600,
              background:
                r.status === 'Resolved'
                  ? '#22c55e'
                  : '#f59e0b',
              color: 'black'
            }}>
              {r.status}
            </div>

          </div>
        ))}

      </div>

    </div>
  )
}

/* SUMMARY CARD */
function SummaryCard({ title, value, color }) {
  return (
    <div style={{
      flex: 1,
      background: 'rgba(255,255,255,0.04)',
      padding: 18,
      borderRadius: 14,
      textAlign: 'center'
    }}>
      <div style={{
        fontSize: 14,
        fontWeight: 600,
        color: color,
        marginBottom: 6
      }}>
        {title}
      </div>
      <div style={{
        fontSize: 26,
        fontWeight: 700
      }}>
        {value}
      </div>
    </div>
  )
}