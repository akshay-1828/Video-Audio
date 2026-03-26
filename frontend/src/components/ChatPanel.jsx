/**
 * ChatPanel.jsx — Chat with the video using RAG.
 *
 * Provides a conversational interface where users can ask
 * questions about the video and get AI-powered answers
 * grounded in the transcript.
 */

import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

export default function ChatPanel({ isReady }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Auto-scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    const question = input.trim();
    if (!question || loading) return;

    // Add user message
    setMessages((prev) => [...prev, { role: 'user', text: question }]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post('/api/chat', { question });
      setMessages((prev) => [
        ...prev,
        { role: 'ai', text: response.data.answer },
      ]);
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Failed to get response.';
      setMessages((prev) => [
        ...prev,
        { role: 'ai', text: `⚠️ Error: ${errMsg}` },
      ]);
    }

    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !loading) {
      sendMessage();
    }
  };

  return (
    <div className="glass-card chat-section">
      <h2>
        <span className="icon">💬</span>
        Chat with Video
      </h2>

      {!isReady ? (
        <div className="empty-state">
          <div className="empty-icon">🎙️</div>
          <h3>Process a video first</h3>
          <p>Chat will be available after processing a video.</p>
        </div>
      ) : (
        <>
          {/* Messages area */}
          <div className="chat-messages">
            {messages.length === 0 && (
              <div className="empty-state" style={{ padding: '1.5rem 0' }}>
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                  Ask a question about the video...
                </p>
              </div>
            )}
            {messages.map((msg, i) => (
              <div key={i} className={`chat-bubble ${msg.role}`}>
                {msg.text}
              </div>
            ))}
            {loading && (
              <div className="chat-bubble ai" style={{ animation: 'pulse 1.5s infinite' }}>
                Thinking...
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input area */}
          <div className="chat-input-group">
            <input
              id="chat-input"
              type="text"
              placeholder="Ask about the video..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
            />
            <button
              id="chat-send-btn"
              className="btn btn-primary btn-sm"
              onClick={sendMessage}
              disabled={loading || !input.trim()}
            >
              Send
            </button>
          </div>
        </>
      )}
    </div>
  );
}
