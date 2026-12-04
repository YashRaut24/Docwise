import { useState } from 'react'

const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8001').replace(/\/+$/, '')

export function useDocwiseChat() {
  const [messages, setMessages] = useState([])
  const [thinking, setThinking] = useState(false)

  const sendMessage = async (docId, question) => {
    if (!question.trim()) return

    const userMessage = { role: 'user', text: question }
    setMessages(prev => [...prev, userMessage])
    setThinking(true)

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ doc_id: docId, question })
      })
      const data = await response.json()

      if (!response.ok || data.error) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          text: data.error || 'Something went wrong. Please try again.',
          pages: []
        }])
        return
      }

      const assistantMessage = {
        role: 'assistant',
        text: data.answer,
        pages: data.pages_used || []
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch {
      setMessages(prev => [...prev, {
        role: 'assistant',
        text: 'Something went wrong. Please try again.',
        pages: []
      }])
    } finally {
      setThinking(false)
    }
  }

  const clearMessages = () => setMessages([])

  return { messages, thinking, sendMessage, clearMessages }
}