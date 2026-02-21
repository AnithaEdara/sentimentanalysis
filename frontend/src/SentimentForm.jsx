import React, { useState } from 'react'
import { predict } from './api'

export default function SentimentForm() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const analyze = async () => {
    if (!text.trim()) return
    setLoading(true)
    try {
      const username = localStorage.getItem('username')
      const res = await predict(text, username)
      setResult(res.data)
      setText('')
    // notify dashboards to refresh history
    try { window.dispatchEvent(new Event('message-sent')) } catch (e) {}
    } catch (e) {
      setResult({ error: e?.response?.data?.error || e.message })
    } finally {
      setLoading(false)
    }
  }

  const colorFor = (sentiment) => {
    if (sentiment === 'Positive') return 'var(--positive)'
    if (sentiment === 'Negative') return 'var(--negative)'
    return 'var(--neutral)'
  }

  return (
    <div>
      <h2>Analyze Message</h2>
      <textarea
        value={text}
        placeholder="Type a customer message..."
        onChange={(e) => setText(e.target.value)}
        rows={6}
      />
      <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
        <button onClick={analyze} disabled={loading} className="btn primary">
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>

      {result && (
        <div className="result">
          {result.error ? (
            <div className="error">{result.error}</div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <div className="badge" style={{ background: colorFor(result.sentiment) }} />
              <div>
                <div className="sentiment">{result.sentiment}</div>
                <div className="confidence">Confidence: {Math.round(result.confidence * 100)}%</div>
                <div className="timestamp">{result.timestamp}</div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
