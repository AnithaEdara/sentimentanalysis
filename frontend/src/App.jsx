import React from 'react'
import SentimentForm from './SentimentForm'
import SentimentDashboard from './SentimentDashboard'

export default function App() {
  return (
    <div className="app-root">
      <div className="container">
        <h1>Customer Support Sentiment Analysis</h1>
        <div className="grid">
          <div className="card">
            <SentimentForm />
          </div>
          <div className="card">
            <SentimentDashboard />
          </div>
        </div>
      </div>
    </div>
  )
}
