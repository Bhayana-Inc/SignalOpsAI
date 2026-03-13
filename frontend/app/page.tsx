'use client'

import Link from 'next/link'
import { MessageSquare, BarChart3, FileText, ThumbsUp } from 'lucide-react'

export default function Home() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Hero Section */}
      <div className="text-center mb-16">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          SignalOps AI
        </h1>
        <p className="text-xl text-gray-600 mb-8">
          AI-powered incident response and operations copilot
        </p>
        <Link
          href="/chat"
          className="inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700"
        >
          Start Chatting
        </Link>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8 mb-16">
        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-center w-12 h-12 bg-primary-100 rounded-lg mb-4">
            <MessageSquare className="w-6 h-6 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Context-Aware Chat</h3>
          <p className="text-gray-600 text-sm">
            Ask questions and get answers grounded in your runbooks and past incidents
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-center w-12 h-12 bg-primary-100 rounded-lg mb-4">
            <BarChart3 className="w-6 h-6 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Diagnostic Suggestions</h3>
          <p className="text-gray-600 text-sm">
            Get ranked root cause hypotheses and actionable next steps
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-center w-12 h-12 bg-primary-100 rounded-lg mb-4">
            <FileText className="w-6 h-6 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Incident Summaries</h3>
          <p className="text-gray-600 text-sm">
            Generate status updates, handoffs, and postmortem drafts
          </p>
        </div>

        <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-200">
          <div className="flex items-center justify-center w-12 h-12 bg-primary-100 rounded-lg mb-4">
            <ThumbsUp className="w-6 h-6 text-primary-600" />
          </div>
          <h3 className="text-lg font-semibold mb-2">Quality Metrics</h3>
          <p className="text-gray-600 text-sm">
            Track retrieval precision, answer quality, and system latency
          </p>
        </div>
      </div>

      {/* Tech Stack */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-8">
        <h2 className="text-2xl font-bold mb-4">Technology Stack</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div>
            <h4 className="font-semibold mb-2">Frontend</h4>
            <ul className="text-gray-600 space-y-1">
              <li>Next.js 14</li>
              <li>React 18</li>
              <li>Tailwind CSS</li>
              <li>TypeScript</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-2">Backend</h4>
            <ul className="text-gray-600 space-y-1">
              <li>FastAPI</li>
              <li>Python 3.11+</li>
              <li>Pydantic</li>
              <li>SQLAlchemy</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-2">AI/ML</h4>
            <ul className="text-gray-600 space-y-1">
              <li>Claude / GPT-4</li>
              <li>OpenAI Embeddings</li>
              <li>Vector Search</li>
              <li>RAG Pipeline</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold mb-2">Data</h4>
            <ul className="text-gray-600 space-y-1">
              <li>pgvector</li>
              <li>PostgreSQL</li>
              <li>Hybrid Search</li>
              <li>Reranking</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
