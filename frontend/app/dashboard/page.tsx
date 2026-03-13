'use client'

import { useEffect, useState } from 'react'
import axios from 'axios'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { TrendingUp, Activity, Zap, CheckCircle2 } from 'lucide-react'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function DashboardPage() {
  const [metrics, setMetrics] = useState<any>(null)
  const [history, setHistory] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMetrics()
  }, [])

  const fetchMetrics = async () => {
    try {
      const [metricsRes, historyRes] = await Promise.all([
        axios.get(`${API_URL}/api/eval/metrics`),
        axios.get(`${API_URL}/api/eval/metrics/history?days=7`)
      ])
      
      setMetrics(metricsRes.data)
      setHistory(historyRes.data.history)
    } catch (error) {
      console.error('Error fetching metrics:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="text-center">Loading metrics...</div>
      </div>
    )
  }

  if (!metrics) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="text-center text-red-600">Failed to load metrics. Make sure the backend is running.</div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Evaluation Dashboard</h1>

      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-medium text-gray-600">Retrieval Precision</h3>
            <TrendingUp className="w-5 h-5 text-green-600" />
          </div>
          <p className="text-3xl font-bold text-gray-900">
            {(metrics.retrieval.precision_at_k * 100).toFixed(1)}%
          </p>
          <p className="text-xs text-gray-500 mt-1">Top-K accuracy</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-medium text-gray-600">Groundedness</h3>
            <CheckCircle2 className="w-5 h-5 text-blue-600" />
          </div>
          <p className="text-3xl font-bold text-gray-900">
            {(metrics.answer_quality.groundedness_score * 100).toFixed(1)}%
          </p>
          <p className="text-xs text-gray-500 mt-1">Source-grounded answers</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-medium text-gray-600">P95 Latency</h3>
            <Zap className="w-5 h-5 text-yellow-600" />
          </div>
          <p className="text-3xl font-bold text-gray-900">
            {metrics.latency.p95_latency_ms.toFixed(0)}ms
          </p>
          <p className="text-xs text-gray-500 mt-1">95th percentile</p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-sm font-medium text-gray-600">Success Rate</h3>
            <Activity className="w-5 h-5 text-purple-600" />
          </div>
          <p className="text-3xl font-bold text-gray-900">
            {(metrics.success_rate * 100).toFixed(1)}%
          </p>
          <p className="text-xs text-gray-500 mt-1">{metrics.total_queries} total queries</p>
        </div>
      </div>

      {/* Trends Chart */}
      <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 mb-8">
        <h2 className="text-xl font-semibold mb-4">7-Day Trends</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={history}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis 
              dataKey="timestamp" 
              tickFormatter={(timestamp) => new Date(timestamp).toLocaleDateString()}
            />
            <YAxis />
            <Tooltip 
              labelFormatter={(timestamp) => new Date(timestamp).toLocaleString()}
              formatter={(value: any) => (typeof value === 'number' ? value.toFixed(2) : value)}
            />
            <Legend />
            <Line type="monotone" dataKey="precision" stroke="#10b981" name="Precision" />
            <Line type="monotone" dataKey="groundedness" stroke="#3b82f6" name="Groundedness" />
            <Line type="monotone" dataKey="success_rate" stroke="#8b5cf6" name="Success Rate" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Detailed Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="text-lg font-semibold mb-4">Retrieval Quality</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Precision@K</span>
              <span className="font-medium">{(metrics.retrieval.precision_at_k * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Recall@K</span>
              <span className="font-medium">{(metrics.retrieval.recall_at_k * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">MRR</span>
              <span className="font-medium">{metrics.retrieval.mrr.toFixed(3)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">NDCG</span>
              <span className="font-medium">{metrics.retrieval.ndcg.toFixed(3)}</span>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="text-lg font-semibold mb-4">Answer Quality</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Groundedness</span>
              <span className="font-medium">{(metrics.answer_quality.groundedness_score * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Hallucination Rate</span>
              <span className="font-medium">{(metrics.answer_quality.hallucination_rate * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Relevance</span>
              <span className="font-medium">{(metrics.answer_quality.answer_relevance * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Attribution Accuracy</span>
              <span className="font-medium">{(metrics.answer_quality.source_attribution_accuracy * 100).toFixed(1)}%</span>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <h3 className="text-lg font-semibold mb-4">Latency</h3>
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Retrieval</span>
              <span className="font-medium">{metrics.latency.retrieval_latency_ms.toFixed(0)}ms</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">LLM</span>
              <span className="font-medium">{metrics.latency.llm_latency_ms.toFixed(0)}ms</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">P50</span>
              <span className="font-medium">{metrics.latency.p50_latency_ms.toFixed(0)}ms</span>
            </div>
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">P99</span>
              <span className="font-medium">{metrics.latency.p99_latency_ms.toFixed(0)}ms</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
