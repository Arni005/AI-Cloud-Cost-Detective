import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { awsAPI } from '../api'

interface AnalysisHistory {
  id: number
  region: string
  resources_scanned: number
  issues_found: number
  estimated_savings: string
  created_at: string
}

function History() {
  const [histories, setHistories] = useState<AnalysisHistory[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    try {
      const response = await awsAPI.getHistory()
      setHistories(response.data.histories)
    } catch (err: any) {
      setError('Failed to load history: ' + (err.response?.data?.detail || err.message))
    } finally {
      setLoading(false)
    }
  }

  const handleViewReport = (analysisId: number) => {
    navigate(`/report/${analysisId}`)
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-2xl">Loading history...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl font-bold mb-2">Analysis History</h1>
        <p className="text-gray-400 mb-8">View your past cost analysis reports</p>

        {error && (
          <div className="p-4 bg-red-500/20 border border-red-500 text-red-200 rounded-lg mb-8">
            {error}
          </div>
        )}

        {histories.length === 0 ? (
          <div className="bg-slate-800 rounded-lg p-8 text-center border border-slate-700">
            <p className="text-gray-400">No analysis history yet. Start by running an analysis on the dashboard.</p>
          </div>
        ) : (
          <div className="grid gap-6">
            {histories.map((history) => (
              <div
                key={history.id}
                onClick={() => handleViewReport(history.id)}
                className="bg-slate-800 rounded-lg p-6 border border-slate-700 hover:border-blue-500 cursor-pointer transition-colors"
              >
                <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-4">
                  <div>
                    <div className="text-sm text-gray-400">Region</div>
                    <div className="text-lg font-bold">{history.region}</div>
                  </div>
                  <div>
                    <div className="text-sm text-gray-400">Resources Scanned</div>
                    <div className="text-lg font-bold">{history.resources_scanned}</div>
                  </div>
                  <div>
                    <div className="text-sm text-gray-400">Issues Found</div>
                    <div className="text-lg font-bold">{history.issues_found}</div>
                  </div>
                  <div>
                    <div className="text-sm text-gray-400">Est. Savings</div>
                    <div className="text-lg font-bold text-green-400">{history.estimated_savings}</div>
                  </div>
                  <div>
                    <div className="text-sm text-gray-400">Date</div>
                    <div className="text-lg font-bold">{new Date(history.created_at).toLocaleDateString()}</div>
                  </div>
                </div>
                <div className="text-sm text-blue-400">Click to view detailed report →</div>
              </div>
            ))}
          </div>
        )}

        <div className="mt-8">
          <a href="/dashboard" className="text-blue-400 hover:text-blue-300 underline">
            ← Back to Dashboard
          </a>
        </div>
      </div>
    </div>
  )
}

export default History
