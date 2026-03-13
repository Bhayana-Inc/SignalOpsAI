'use client'

import { useEffect, useState } from 'react'
import axios from 'axios'
import { AlertCircle } from 'lucide-react'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<any[]>([])
  const [selectedIncident, setSelectedIncident] = useState<any>(null)
  const [summaryType, setSummaryType] = useState<string>('status')
  const [summary, setSummary] = useState<string>('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchIncidents()
  }, [])

  const fetchIncidents = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/summaries/incidents`)
      setIncidents(response.data.incidents)
    } catch (error) {
      console.error('Error fetching incidents:', error)
    }
  }

  const generateSummary = async () => {
    if (!selectedIncident) return
    
    setLoading(true)
    try {
      const response = await axios.post(`${API_URL}/api/summaries/`, {
        incident_id: selectedIncident.id,
        summary_type: summaryType
      })
      setSummary(response.data.summary)
    } catch (error) {
      console.error('Error generating summary:', error)
      setSummary('Error generating summary')
    } finally {
      setLoading(false)
    }
  }

  const severityColors: Record<string, string> = {
    'P0': 'bg-red-100 text-red-800 border-red-300',
    'P1': 'bg-orange-100 text-orange-800 border-orange-300',
    'P2': 'bg-yellow-100 text-yellow-800 border-yellow-300',
    'P3': 'bg-blue-100 text-blue-800 border-blue-300',
    'P4': 'bg-gray-100 text-gray-800 border-gray-300'
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Incident Summaries</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Incident List */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
            <h2 className="text-lg font-semibold mb-4">Recent Incidents</h2>
            <div className="space-y-2">
              {incidents.map((incident) => (
                <button
                  key={incident.id}
                  onClick={() => setSelectedIncident(incident)}
                  className={`w-full text-left p-3 rounded-lg border transition-colors ${
                    selectedIncident?.id === incident.id
                      ? 'bg-primary-50 border-primary-300'
                      : 'bg-white border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <div className="flex items-start justify-between mb-1">
                    <span className="font-medium text-sm">{incident.title}</span>
                    <span className={`px-2 py-1 text-xs rounded border ${severityColors[incident.severity]}`}>
                      {incident.severity}
                    </span>
                  </div>
                  <div className="text-xs text-gray-500">{incident.id}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Summary Generator */}
        <div className="lg:col-span-2">
          {selectedIncident ? (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-2">{selectedIncident.title}</h2>
                <div className="flex gap-2 text-sm text-gray-600">
                  <span className={`px-2 py-1 rounded border ${severityColors[selectedIncident.severity]}`}>
                    {selectedIncident.severity}
                  </span>
                  <span className="px-2 py-1 rounded border border-gray-200 bg-gray-50">
                    {selectedIncident.status}
                  </span>
                </div>
              </div>

              <div className="mb-4">
                <label className="block text-sm font-medium mb-2">Summary Type</label>
                <select
                  value={summaryType}
                  onChange={(e) => setSummaryType(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="status">Status Update (30 sec read)</option>
                  <option value="executive">Executive Brief (2 min read)</option>
                  <option value="handoff">Technical Handoff (5 min read)</option>
                  <option value="postmortem">Postmortem Draft</option>
                </select>
              </div>

              <button
                onClick={generateSummary}
                disabled={loading}
                className="w-full mb-4 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Generating...' : 'Generate Summary'}
              </button>

              {summary && (
                <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                  <h3 className="font-semibold mb-2">Generated Summary</h3>
                  <div className="whitespace-pre-wrap text-sm text-gray-700">{summary}</div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12 text-center">
              <AlertCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">Select an incident to generate summaries</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
