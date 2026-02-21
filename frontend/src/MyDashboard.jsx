import React, { useEffect, useState } from 'react'
import { getMyHistory, getMyStats } from './api'

export default function MyDashboard() {
  const [history, setHistory] = useState([])
  const [stats, setStats] = useState({ total_messages: 0 })
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    try {
      const [h, s] = await Promise.all([getMyHistory(), getMyStats()])
      setHistory(h.data)
      setStats(s.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const colorFor = (sentiment) => {
    if (sentiment === 'Positive') return 'var(--positive)'
    if (sentiment === 'Negative') return 'var(--negative)'
    return 'var(--neutral)'
  }

  return (
    <div className="dashboard-content">
      <h2>My Dashboard</h2>
      <div style={{display:'flex', gap:12, marginBottom:12, alignItems:'center'}}>
        <div style={{background:'rgba(255,255,255,0.04)', padding:12, borderRadius:8}}>
          <div style={{fontSize:12, color:'var(--muted)'}}>Total messages</div>
          <div style={{fontSize:20, fontWeight:700}}>{stats.total_messages}</div>
        </div>
      </div>

      <div style={{height:12}} />

      <div style={{flex:1, minHeight:0}}>
        <div style={{fontSize:14, marginBottom:8, color:'var(--muted)'}}>Chat History</div>
        <div style={{height:300, overflowY:'auto', background:'rgba(255,255,255,0.02)', padding:12, borderRadius:8}}>
          {loading ? <div>Loading...</div> : (
            history.length === 0 ? <div style={{color:'var(--muted)'}}>No messages yet.</div> : (
              history.map(h => (
                <div key={h.id} style={{padding:8, borderBottom:'1px solid rgba(255,255,255,0.03)', display:'flex', justifyContent:'space-between', gap:12}}>
                  <div style={{flex:1}}>
                    <div style={{fontSize:14}}>{h.message}</div>
                    <div style={{fontSize:12, color:'var(--muted)'}}>{h.timestamp}</div>
                  </div>
                  <div style={{display:'flex', flexDirection:'column', alignItems:'flex-end', gap:6}}>
                    <div style={{background: colorFor(h.sentiment), color:'#031124', padding:'6px 8px', borderRadius:8, fontWeight:700}}>{h.sentiment}</div>
                    <div style={{fontSize:12, color:'var(--muted)'}}>{h.status}</div>
                  </div>
                </div>
              ))
            )
          )}
        </div>
      </div>
    </div>
  )
}
