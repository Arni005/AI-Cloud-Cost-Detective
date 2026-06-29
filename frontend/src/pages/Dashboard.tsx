import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { awsAPI } from '../api'
import ProgressTracker from '../components/ProgressTracker'

function Dashboard() {
  const [regions, setRegions] = useState<string[]>([])
  const [selectedRegion, setSelectedRegion] = useState('')
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)
  const [error, setError] = useState('')
  const [analysisResult, setAnalysisResult] = useState<any>(null)
  const [analysisId, setAnalysisId] = useState<number | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    fetchRegions()
  }, [])

  const fetchRegions = async () => {
    try {
      const response = await awsAPI.getRegions()
      setRegions(response.data.regions)
      if (response.data.regions.length > 0) {
        setSelectedRegion(response.data.regions[0])
      }
    } catch (err: any) {
      setError('Failed to fetch regions: ' + (err.response?.data?.detail || err.message))
    } finally {
      setLoading(false)
    }
  }

  const handleAnalyze = async () => {
    if (!selectedRegion) {
      setError('Please select a region')
      return
    }

    setAnalyzing(true)
    setError('')
    setAnalysisResult(null)

    try {
      const response = await awsAPI.analyzeResources(selectedRegion)
      setAnalysisResult(response.data)
      setAnalysisId(response.data.analysis_id)
    } catch (err: any) {
      setError('Analysis failed: ' + (err.response?.data?.detail || err.message))
    } finally {
      setAnalyzing(false)
    }
  }

  const handleViewReport = () => {
    if (analysisId) {
      navigate(`/report/${analysisId}`)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-2xl">Loading regions...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold mb-2">Dashboard</h1>
        <p className="text-gray-400 mb-8">Analyze your AWS resources for cost optimization opportunities</p>

        <div className="bg-slate-800 rounded-lg shadow-xl p-8 mb-8">
          <div className="space-y-6">
            {error && (
              <div className="p-4 bg-red-500/20 border border-red-500 text-red-200 rounded-lg">
                {error}
              </div>
            )}

            <div>
              <label className="block text-lg font-medium text-gray-300 mb-3">
                Select AWS Region
              </label>
              <select
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                {regions.map((region) => (
                  <option key={region} value={region}>
                    {region}
                  </option>
                ))}
              </select>
            </div>

            <button
              onClick={handleAnalyze}
              disabled={analyzing || !selectedRegion}
              className="w-full px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white font-medium rounded-lg transition-colors text-lg"
            >
              {analyzing ? 'Analyzing...' : 'Run Analysis'}
            </button>
          </div>
        </div>

        {analyzing && <ProgressTracker />}

        {analysisResult && !analyzing && (
          <div className="bg-slate-800 rounded-lg shadow-xl p-8">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
              <div className="bg-slate-700 rounded-lg p-4">
                <div className="text-sm text-gray-400">Resources Scanned</div>
                <div className="text-2xl font-bold">{analysisResult.resources_scanned}</div>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <div className="text-sm text-gray-400">Issues Found</div>
                <div className="text-2xl font-bold">{analysisResult.issues_found}</div>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <div className="text-sm text-gray-400">Est. Monthly Savings</div>
                <div className="text-2xl font-bold">{analysisResult.estimated_savings}</div>
              </div>
              <div className="bg-slate-700 rounded-lg p-4">
                <div className="text-sm text-gray-400">Region</div>
                <div className="text-2xl font-bold">{selectedRegion}</div>
              </div>
            </div>

            <div className="mb-8">
              <h2 className="text-2xl font-bold mb-4">Summary</h2>
              <p className="text-gray-300 bg-slate-700 rounded-lg p-4">{analysisResult.summary}</p>
            </div>

            <button
              onClick={handleViewReport}
              className="w-full px-6 py-3 bg-green-600 hover:bg-green-700 text-white font-medium rounded-lg transition-colors text-lg"
            >
              View Full Report
            </button>
          </div>
        )}

        <div className="mt-8">
          <a href="/history" className="text-blue-400 hover:text-blue-300 underline">
            View Analysis History →
          </a>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
