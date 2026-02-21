import React, { useEffect, useState } from 'react'
import { getAdminDashboard, updateStatus, getHistory, replyToMessage } from './api'
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  XAxis,
  YAxis,
  ResponsiveContainer,
  LineChart,
  Line,
  CartesianGrid
} from 'recharts'

const COLORS = ['#22c55e', '#ef4444', '#94a3b8']

export default function AdminDashboard() {
  const [data, setData] = useState(null)
  const [messages, setMessages] = useState([])
  const [replyInput, setReplyInput] = useState({})
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const res = await getAdminDashboard()
      setData(res.data)
      const h = await getHistory()
      setMessages(h.data)
    } catch (e) {
      console.error('AdminDashboard error:', e?.response || e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleMarkResolved = async (id) => {
    try {
      await updateStatus(id, 'Resolved')
      load()
    } catch (e) {
      console.error(e)
    }
  }

  const handleReply = async (id) => {
    const reply = replyInput[id]?.trim()
    if (!reply) return

    try {
      await replyToMessage(id, reply)
      setReplyInput(prev => ({ ...prev, [id]: '' }))
      load()
    } catch (e) {
      console.error('Reply error:', e)
    }
  }

  if (loading || !data) {
    return (
      <div className="dashboard-content">
        <h2>Admin Dashboard</h2>
        <div>Loading...</div>
      </div>
    )
  }

  const pie = [
    { name: 'Positive', value: data.sentiment_distribution.Positive },
    { name: 'Negative', value: data.sentiment_distribution.Negative },
    { name: 'Neutral', value: data.sentiment_distribution.Neutral },
  ]

  const lineData = messages.map((m, i) => ({
    name: i + 1,
    Positive: m.sentiment === 'Positive' ? 1 : 0,
    Negative: m.sentiment === 'Negative' ? 1 : 0,
    Neutral: m.sentiment === 'Neutral' ? 1 : 0
  }))

  const netSentiment =
    data.sentiment_distribution.Positive -
    data.sentiment_distribution.Negative

  return (
    <div
      className="dashboard-content"
      style={{
        height: '100%',
        overflowY: 'auto',
        paddingRight: 10
      }}
    >
      <h2>Admin Dashboard</h2>

      {/* KPI SECTION */}
      <div style={{ display: 'flex', gap: 20, marginBottom: 30 }}>
        <KpiCard title="Results" value={data.total_messages} />
        <KpiCard title="Positive" value={data.sentiment_distribution.Positive} color="#22c55e" />
        <KpiCard title="Negative" value={data.sentiment_distribution.Negative} color="#ef4444" />
        <KpiCard title="Net Sentiment" value={netSentiment} />
      </div>

      {/* RECENT CONVERSATIONS */}
      <div style={{ marginBottom: 50 }}>
        <div style={{ fontSize: 15, marginBottom: 18, color: 'var(--muted)', fontWeight: 600 }}>
          Recent Conversations
        </div>

        {messages.map(m => (
          <div
            key={m.id}
            style={{
              background: 'rgba(255,255,255,0.05)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: 18,
              padding: 22,
              marginBottom: 22
            }}
          >

            {/* CUSTOMER BLOCK */}
            <div style={{ marginBottom: 18 }}>
              <div style={{
                fontSize: 13,
                fontWeight: 600,
                color: '#22c55e',
                marginBottom: 8
              }}>
                Customer
              </div>

              <div style={{
                background: 'rgba(100,116,139,0.35)',
                padding: 14,
                borderRadius: 12
              }}>
                {m.message}
              </div>

              {/* SENTIMENT + SCORE */}
              <div style={{
                marginTop: 8,
                fontSize: 12,
                fontWeight: 600,
                color:
                  m.sentiment === 'Positive'
                    ? '#22c55e'
                    : m.sentiment === 'Negative'
                      ? '#ef4444'
                      : '#94a3b8'
              }}>
                {m.sentiment}
                {m.score && ` (Score: ${m.score})`}
              </div>

              <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 6 }}>
                {m.timestamp}
              </div>
            </div>

            {/* ADMIN BLOCK */}
            <div>
              <div style={{
                fontSize: 13,
                fontWeight: 600,
                color: '#3b82f6',
                marginBottom: 8
              }}>
                Admin
              </div>

              <div style={{
                background: 'rgba(59,130,246,0.35)',
                padding: 14,
                borderRadius: 12
              }}>
                {m.admin_reply ? (
                  m.admin_reply
                ) : (
                  <>
                    <div style={{ marginBottom: 10 }}>Awaiting response...</div>

                    {m.status !== 'Resolved' && (
                      <div style={{ display: 'flex', gap: 10 }}>
                        <input
                          type="text"
                          placeholder="Type reply..."
                          value={replyInput[m.id] || ''}
                          onChange={(e) =>
                            setReplyInput(prev => ({
                              ...prev,
                              [m.id]: e.target.value
                            }))
                          }
                          style={{
                            flex: 1,
                            padding: '8px 12px',
                            borderRadius: 8,
                            border: '1px solid rgba(255,255,255,0.2)',
                            background: 'rgba(255,255,255,0.1)',
                            color: 'white'
                          }}
                        />

                        <button
                          className="btn primary"
                          onClick={() => handleReply(m.id)}
                        >
                          Send
                        </button>
                      </div>
                    )}
                  </>
                )}
              </div>

              {m.reply_timestamp && (
                <div style={{ fontSize: 11, color: 'var(--muted)', marginTop: 6 }}>
                  {m.reply_timestamp}
                </div>
              )}
            </div>

            {/* STATUS */}
            <div style={{
              marginTop: 20,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center'
            }}>
              <div style={{
                padding: '6px 14px',
                borderRadius: 20,
                fontSize: 12,
                fontWeight: 600,
                background:
                  m.status === 'Resolved'
                    ? '#22c55e'
                    : '#f59e0b',
                color: 'black'
              }}>
                {m.status}
              </div>

              {m.status !== 'Resolved' && (
                <button
                  className="btn primary"
                  onClick={() => handleMarkResolved(m.id)}
                >
                  Mark Resolved
                </button>
              )}
            </div>

          </div>
        ))}
      </div>

      {/* ANALYTICS */}
      <h3 style={{ marginBottom: 20 }}>Customer Sentiment Analytics</h3>

      <div style={{ display: 'flex', gap: 30, marginBottom: 50 }}>

        <div style={{
          flex: 1,
          background: 'rgba(255,255,255,0.02)',
          padding: 20,
          borderRadius: 16
        }}>
          <div style={{ marginBottom: 10 }}>Sentiment Over Time</div>

          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={lineData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="Positive" stroke="#22c55e" />
              <Line type="monotone" dataKey="Negative" stroke="#ef4444" />
              <Line type="monotone" dataKey="Neutral" stroke="#94a3b8" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div style={{
          width: 350,
          background: 'rgba(255,255,255,0.02)',
          padding: 20,
          borderRadius: 16
        }}>
          <div style={{ marginBottom: 10 }}>Share of Sentiment</div>

          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={pie}
                dataKey="value"
                innerRadius={60}
                outerRadius={90}
                paddingAngle={5}
              >
                {pie.map((entry, index) => (
                  <Cell key={index} fill={COLORS[index]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

      </div>
    </div>
  )
}

function KpiCard({ title, value, color }) {
  return (
    <div style={{
      flex: 1,
      background: 'rgba(255,255,255,0.03)',
      padding: 20,
      borderRadius: 16,
      textAlign: 'center'
    }}>
      <div style={{ fontSize: 13, color: 'var(--muted)', marginBottom: 6 }}>
        {title}
      </div>
      <div style={{
        fontSize: 28,
        fontWeight: 700,
        color: color || 'white'
      }}>
        {value}
      </div>
    </div>
  )
}