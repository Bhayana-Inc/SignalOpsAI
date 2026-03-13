'use client'

import { useState } from 'react'
import axios from 'axios'
import { Send, Loader2, ThumbsUp, ThumbsDown } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: any[]
  confidence?: number
  responseId?: string
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await axios.post(`${API_URL}/api/chat/`, {
        query: input,
        incident_context: {},
        conversation_history: messages.map(m => ({
          role: m.role,
          content: m.content
        }))
      })

      const assistantMessage: Message = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
        confidence: response.data.confidence,
        responseId: response.data.response_id
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please make sure the backend is running.'
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  const handleFeedback = async (responseId: string, helpful: boolean) => {
    try {
      await axios.post(`${API_URL}/api/feedback/`, {
        response_id: responseId,
        helpful,
        rating: helpful ? 5 : 2
      })
      alert('Thank you for your feedback!')
    } catch (error) {
      console.error('Error submitting feedback:', error)
    }
  }

  return (
    <div className="max-w-5xl mx-auto px-4 py-8 h-[calc(100vh-4rem)]">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 h-full flex flex-col">
        {/* Header */}
        <div className="border-b border-gray-200 p-4">
          <h2 className="text-xl font-semibold">Incident Response Chat</h2>
          <p className="text-sm text-gray-600">Ask questions about incidents, runbooks, and operations</p>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-8">
              <p className="text-lg mb-2">Start a conversation</p>
              <p className="text-sm">Try: "What should I do if I see 502 errors from the API gateway?"</p>
            </div>
          )}
          
          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-3xl rounded-lg px-4 py-3 ${
                  message.role === 'user'
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <ReactMarkdown className="prose prose-sm max-w-none">
                  {message.content}
                </ReactMarkdown>
                
                {message.sources && message.sources.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-300">
                    <p className="text-xs font-semibold mb-2">Sources:</p>
                    {message.sources.slice(0, 3).map((source, idx) => (
                      <div key={idx} className="text-xs mb-1">
                        <span className="font-medium">{source.source_type}:</span>{' '}
                        {source.metadata?.title || source.id.slice(0, 8)}
                        <span className="text-gray-500 ml-2">
                          ({(source.relevance_score * 100).toFixed(0)}% match)
                        </span>
                      </div>
                    ))}
                  </div>
                )}
                
                {message.confidence !== undefined && (
                  <div className="mt-2 text-xs text-gray-600">
                    Confidence: {(message.confidence * 100).toFixed(0)}%
                  </div>
                )}
                
                {message.responseId && message.role === 'assistant' && (
                  <div className="mt-3 flex gap-2">
                    <button
                      onClick={() => handleFeedback(message.responseId!, true)}
                      className="text-xs px-2 py-1 rounded hover:bg-gray-200 flex items-center gap-1"
                    >
                      <ThumbsUp className="w-3 h-3" />
                      Helpful
                    </button>
                    <button
                      onClick={() => handleFeedback(message.responseId!, false)}
                      className="text-xs px-2 py-1 rounded hover:bg-gray-200 flex items-center gap-1"
                    >
                      <ThumbsDown className="w-3 h-3" />
                      Not helpful
                    </button>
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 rounded-lg px-4 py-3">
                <Loader2 className="w-5 h-5 animate-spin text-gray-600" />
              </div>
            </div>
          )}
        </div>

        {/* Input */}
        <div className="border-t border-gray-200 p-4">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Ask about an incident..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              disabled={loading}
            />
            <button
              onClick={sendMessage}
              disabled={loading || !input.trim()}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {loading ? (
                <Loader2 className="w-5 h-5 animate-spin" />
              ) : (
                <>
                  <Send className="w-5 h-5" />
                  Send
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
