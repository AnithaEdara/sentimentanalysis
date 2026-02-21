import React, { useEffect, useState, useRef } from 'react'
import { getMyHistory } from './api'

export default function CustomerDashboard() {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const pollRef = useRef(null)

  const normalize = (r) => ({
    id: r.id ?? r.message_id ?? null,
    message: r.message ?? r.message_text ?? '',
    sentiment: r.sentiment ?? 'Neutral',
    status: r.status ?? 'Pending',
    timestamp: r.timestamp ?? r.created_at ?? '',
    admin_reply: r.admin_reply ?? r.reply ?? null,
    reply_timestamp: r.reply_timestamp ?? r.reply_time ?? ''
  })

  const load = async () => {
    setLoading(true)
    try {
      const res = await getMyHistory()
      const rows = res.data || []
      setHistory(rows.map(normalize))
    } catch (e) {
      console.error('CustomerDashboard load error:', e?.response || e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    // poll every 10s
    pollRef.current = setInterval(() => { load() }, 10000)

    const onSent = () => { load() }
    window.addEventListener('message-sent', onSent)

    return () => {
      clearInterval(pollRef.current)
      window.removeEventListener('message-sent', onSent)
    }
  }, [])

  const colorFor = (sentiment) => {
    if (sentiment === 'Positive') return 'var(--positive)'
    if (sentiment === 'Negative') return 'var(--negative)'
    return 'var(--neutral)'
  }

  const badgeStyle = (status) => ({
    padding: '6px 8px', borderRadius: 8, fontWeight:700, fontSize:12,
    background: status && String(status).toLowerCase() === 'resolved' ? '#22c55e' : '#f59e0b', color:'#021024'
  })

  return (
    <div className="dashboard-content">
      <h2>My Dashboard</h2>

      <div style={{display:'flex', justifyContent:'space-between', alignItems:'center', marginBottom:12}}>
        <div style={{color:'var(--muted)', fontSize:13}}>Conversation history</div>
        <div style={{display:'flex', gap:8}}>
          <button className="btn refresh" onClick={load}>Refresh</button>
        </div>
      </div>

      <div className="history-wrapper">
        {loading ? <div>Loading...</div> : (
          <div className="conversation">
            {history.length === 0 ? (
              <div style={{color:'var(--muted)'}}>No messages yet.</div>
            ) : (
              history.map(r => (
                <div key={r.id || r.timestamp} className="message-thread">
                  <div className="customer-bubble">
                    <div className="bubble-content">
                      <p>{r.message}</p>
                      <span className={`sentiment-tag ${String(r.sentiment).toLowerCase()}`}>{r.sentiment}</span>
                    </div>
                    <span className="bubble-time">{r.timestamp}</span>
                  </div>

                  {r.admin_reply ? (
                    <div>
                      <div style={{display:'flex', justifyContent:'flex-end', gap:8, alignItems:'center'}}>
                        <div style={badgeStyle(r.status)}>{r.status || 'Resolved'}</div>
                      </div>
                      <div className="admin-bubble">
                        <div className="bubble-content">
                          <p>{r.admin_reply}</p>
                        </div>
                        <span className="bubble-time">{r.reply_timestamp}</span>
                      </div>
                    </div>
                  ) : (
                    <div>
                      <div style={{display:'flex', justifyContent:'flex-end', gap:8, alignItems:'center'}}>
                        <div style={badgeStyle('Pending')}>Pending</div>
                      </div>
                      <div className="admin-bubble">
                        <div className="bubble-content">
                          <p style={{color:'var(--muted)'}}>Awaiting response...</p>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  )
}
