import React, { useEffect, useState } from 'react'
import { getHistory, getStats, clearHistory } from './api'
import { Pie } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend)

export default function SentimentDashboard() {
  const [history, setHistory] = useState([])
  const [stats, setStats] = useState({ Positive: 0, Negative: 0, Neutral: 0 })

  const load = async () => {
    try {
      const [h, s] = await Promise.all([getHistory(), getStats()])
      setHistory(h.data)
      setStats(s.data)
    } catch (e) {
      console.error(e)
    }
  }

  useEffect(() => { load() }, [])

  const handleClear = async () => {
    if (!confirm('Clear entire history?')) return
    try {
      await clearHistory()
      load()
    } catch (e) {
      console.error(e)
    }
  }

  const data = {
    labels: ['Positive', 'Negative', 'Neutral'],
    datasets: [
      {
        data: [stats.Positive, stats.Negative, stats.Neutral],
        backgroundColor: ['#2ecc71', '#e74c3c', '#95a5a6'],
      },
    ],
  }

  return (
    <div>
      <h2>Dashboard</h2>
      <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
        <div style={{ width: 220 }}>
          <Pie data={data} />
        </div>
        <div style={{ flex: 1 }}>
          <div className="toolbar">
            <button className="btn danger" onClick={handleClear}>Clear History</button>
            <button className="btn" onClick={load}>Refresh</button>
          </div>
          <table className="history">
            <thead>
              <tr><th>Message</th><th>Sentiment</th><th>Timestamp</th></tr>
            </thead>
            <tbody>
              {history.map((r) => (
                <tr key={r.id}>
                  <td className="mono">{r.message}</td>
                  <td>{r.sentiment}</td>
                  <td>{r.timestamp}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
