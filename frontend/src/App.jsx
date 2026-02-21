import React, { useEffect, useState } from "react";
import SentimentForm from "./SentimentForm";
import SentimentDashboard from "./SentimentDashboard";
import Login from "./Login";
import MyDashboard from "./MyDashboard";
import CustomerDashboard from "./CustomerDashboard";
import AdminDashboard from "./AdminDashboard";

export default function App() {
  const [user, setUser] = useState(() => {
    const token = localStorage.getItem('token')
    const role = localStorage.getItem('role')
    const username = localStorage.getItem('username')
    return token ? { token, role, username } : null
  })
  const [view, setView] = useState('analyze')

  useEffect(() => {
    if (!user) {
      localStorage.removeItem('token')
      localStorage.removeItem('role')
      localStorage.removeItem('username')
    }
  }, [user])

  const handleLogin = ({ token, role, username }) => {
    localStorage.setItem('token', token)
    localStorage.setItem('role', role)
    localStorage.setItem('username', username)
    setUser({ token, role, username })
    // auto-redirect based on role
    if (role === 'admin') setView('admin')
    else setView('dashboard')
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('username')
    setUser(null)
  }

  if (!user) {
    return (
      <div className="app-root">
        <div className="container">
          <h1>Customer Support Sentiment Analysis</h1>
          <Login onLogin={handleLogin} />
        </div>
      </div>
    )
  }

  return (
    <div className="app-root">
      <div className="container">
        <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
          <div>
            <h1 style={{margin:0}}>Customer Support Sentiment Analysis</h1>
              <div style={{color:'var(--muted)', fontSize:13}}>
                {user.username && <span style={{marginRight:12}}>{user.username}</span>}
                Role: {user.role}
              </div>
          </div>
          <div style={{display:'flex', gap:10}}>
            {user.role === 'customer' && (
              <>
                <button className="btn" onClick={() => setView('analyze')}>Analyze</button>
                <button className="btn" onClick={() => setView('dashboard')}>My Dashboard</button>
              </>
            )}
            {user.role === 'admin' && (
              <>
                <button className="btn" onClick={() => setView('admin')}>Admin Dashboard</button>
              </>
            )}
            <button className="btn danger" onClick={handleLogout}>Logout</button>
          </div>
        </div>

        <div style={{height:20}} />

        {user.role === 'customer' && (
          <div className="grid">
            <div className="card">
              <SentimentForm />
            </div>
            <div className="card">
              {view === 'analyze' ? (
                <SentimentDashboard />
              ) : (
                <CustomerDashboard />
              )}
            </div>
          </div>
        )}
        

        {user.role === 'admin' && (
          <div className="card">
            {view === 'admin' ? <AdminDashboard /> : <SentimentDashboard />}
          </div>
        )}
      </div>
    </div>
  );
}