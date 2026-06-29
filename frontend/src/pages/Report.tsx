import React, { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { awsAPI } from '../api'

interface Issue {
  resource_id: string
  resource_name: string
  issue_type: string
  severity: 'high' | 'medium' | 'low'
  explanation: string
  estimated_monthly_savings: string
  fix_command: string
}

function Report() {
  const { analysisId } = useParams()
  const [analysis, setAnalysis] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState<string | null>(null)

  useEffect(() => {
    fetchAnalysis()
  }, [analysisId])

  const fetchAnalysis = async () => {
    try {
      if (!analysisId) return
      const response = await awsAPI.getAnalysis(parseInt(analysisId))
      setAnalysis(response.data)
    } catch (err: any) {
      setError('Failed to load report: ' + (err.response?.data?.detail || err.message))
    } finally {
      setLoading(false)
    }
  }

  const copyToClipboard = (text: string, id: string) => {
    navigator.clipboard.writeText(text)
    setCopied(id)
    setTimeout(() => setCopied(null), 2000)
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'high':
        return 'bg-red-500/20 text-red-200 border-red-500'
      case 'medium':
        return 'bg-yellow-500/20 text-yellow-200 border-yellow-500'
      case 'low':
        return 'bg-green-500/20 text-green-200 border-green-500'
      default:
        return 'bg-gray-500/20 text-gray-200 border-gray-500'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-2xl">Loading report...</div>
      </div>
    )
  }

  if (error || !analysis) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
        <div className="max-w-4xl mx-auto">
          <div className="p-4 bg-red-500/20 border border-red-500 text-red-200 rounded-lg">
            {error || 'Analysis not found'}
          </div>
        </div>
      </div>
    )
  }

  const analysisData = typeof analysis.analysis_result === 'string' 
    ? JSON.parse(analysis.analysis_result) 
    : analysis.analysis_result

  const issues: Issue[] = analysisData?.issues || []

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold mb-2">Analysis Report</h1>
        <p className="text-gray-400 mb-8">Region: {analysis.region}</p>

        {/* Summary Cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <div className="text-sm text-gray-400">Resources Scanned</div>
            <div className="text-3xl font-bold">{analysis.resources_scanned}</div>
          </div>
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <div className="text-sm text-gray-400">Issues Found</div>
            <div className="text-3xl font-bold">{analysis.issues_found}</div>
          </div>
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <div className="text-sm text-gray-400">Est. Savings</div>
            <div className="text-2xl font-bold">{analysis.estimated_savings}</div>
          </div>
          <div className="bg-slate-800 rounded-lg p-4 border border-slate-700">
            <div className="text-sm text-gray-400">Date</div>
            <div className="text-sm font-bold">{new Date(analysis.created_at).toLocaleDateString()}</div>
          </div>
        </div>

        {/* Summary */}
        <div className="bg-slate-800 rounded-lg shadow-xl p-8 mb-8 border border-slate-700">
          <h2 className="text-2xl font-bold mb-4">Summary</h2>
          <p className="text-gray-300 leading-relaxed">{analysisData?.summary}</p>
        </div>

        {/* Issues */}
        <div className="space-y-6">
          <h2 className="text-2xl font-bold">Issues Found ({issues.length})</h2>

          {issues.length === 0 ? (
            <div className="bg-slate-800 rounded-lg p-8 border border-slate-700 text-center">
              <p className="text-gray-400">No cost optimization issues found!</p>
            </div>
          ) : (
            issues.map((issue, index) => (
              <div key={index} className="bg-slate-800 rounded-lg p-6 border border-slate-700">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h3 className="text-xl font-bold mb-2">{issue.resource_name}</h3>
                    <div className="flex gap-2 flex-wrap">
                      <span className="px-3 py-1 bg-slate-700 rounded-full text-sm">
                        {issue.resource_id}
                      </span>
                      <span className={`px-3 py-1 rounded-full text-sm border ${getSeverityColor(issue.severity)}`}>
                        {issue.severity.toUpperCase()}
                      </span>
                      <span className="px-3 py-1 bg-blue-900 rounded-full text-sm text-blue-200">
                        {issue.issue_type}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="mb-4">
                  <h4 className="text-sm font-semibold text-gray-400 mb-2">Explanation</h4>
                  <p className="text-gray-300">{issue.explanation}</p>
                </div>

                <div className="mb-4">
                  <h4 className="text-sm font-semibold text-gray-400 mb-2">Estimated Savings</h4>
                  <p className="text-lg font-bold text-green-400">{issue.estimated_monthly_savings}</p>
                </div>

                <div>
                  <h4 className="text-sm font-semibold text-gray-400 mb-2">Fix Command</h4>
                  <div className="relative">
                    <pre className="bg-slate-900 rounded-lg p-4 text-sm overflow-x-auto text-green-400">
                      {issue.fix_command}
                    </pre>
                    <button
                      onClick={() => copyToClipboard(issue.fix_command, `issue-${index}`)}
                      className="absolute top-2 right-2 px-3 py-1 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded transition-colors"
                    >
                      {copied === `issue-${index}` ? 'Copied!' : 'Copy'}
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>

        {/* Back Link */}
        <div className="mt-8">
          <a href="/dashboard" className="text-blue-400 hover:text-blue-300 underline">
            ← Back to Dashboard
          </a>
        </div>
      </div>
    </div>
  )
}

export default Report
