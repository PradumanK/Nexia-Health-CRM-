import React, { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { sendChatMessage } from '../store/interactionSlice';
import { MessageSquareCode, Send, Sparkles, Terminal, Cpu, Loader2, Play } from 'lucide-react';

const QUICK_PROMPTS = [
  {
    label: "1. Log Lunch Interaction (Live Sync)",
    text: "Just had a lunch meeting with Dr. Sarah Jenkins. We discussed CardioVex 10mg clinical trial efficacy and lipid management guidelines. She was very positive and enthusiastic about the 24-month data. Left 15 starter samples of CardioVex 10mg."
  },
  {
    label: "2. Search HCP History",
    text: "Can you search past interaction history with Dr. Jenkins to see what topics or concerns she raised in previous touchpoints?"
  },
  {
    label: "3. Suggest Next Steps",
    text: "Based on our discussion today and her clinical profile, what medical or business follow-up actions do you suggest next?"
  },
  {
    label: "4. Schedule Follow-up Task",
    text: "Please schedule a follow-up task due on 2026-07-16 to email the renal safety subgroup analysis PDF to Dr. Jenkins."
  },
  {
    label: "5. Edit Interaction Log",
    text: "Edit the interaction log we just created to update the sentiment from Positive to Neutral and add 'Renal Safety' to the topics discussed."
  }
];

export default function ChatAssistant() {
  const dispatch = useDispatch();
  const [inputMessage, setInputMessage] = useState('');
  const messagesEndRef = useRef(null);

  const {
    selectedHcpId,
    formData,
    chatMessages,
    loading,
    error
  } = useSelector((state) => state.interaction);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatMessages, loading]);

  const handleSendMessage = (textToSend) => {
    const messageText = textToSend || inputMessage;
    if (!messageText.trim() || loading) return;

    dispatch(sendChatMessage({
      hcpId: selectedHcpId,
      message: messageText.trim(),
      currentFormState: formData,
      chatHistory: chatMessages
    }));

    if (!textToSend) {
      setInputMessage('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="panel left-panel">
      <div className="panel-header">
        <div className="panel-title">
          <MessageSquareCode size={18} />
          <span>Conversational AI Assistant</span>
        </div>
        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
          <Cpu size={13} style={{ color: 'var(--cyan-accent)' }} />
          <span>Real-Time Clinical Copilot</span>
        </div>
      </div>

      {/* Messages Feed */}
      <div className="chat-messages-container">
        {chatMessages.map((msg) => (
          <div key={msg.id} className={`chat-message ${msg.role}`}>
            <div className="message-meta">
              <span>{msg.role === 'user' ? 'Field Representative' : 'AI Copilot'}</span>
              <span>•</span>
              <span>{msg.timestamp}</span>
            </div>

            <div className="bubble">
              <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</div>

              {/* Display Tool Execution Audit Badges */}
              {msg.tool_calls && msg.tool_calls.length > 0 && (
                <div className="tool-audit-box">
                  {msg.tool_calls.map((t, idx) => (
                    <div key={idx} className="tool-badge">
                      <Terminal size={13} />
                      <span>ACTION EXECUTED</span>
                      <strong>`{t.tool_name}`</strong>
                      {t.output && t.output.message && (
                        <span style={{ fontWeight: 'normal', color: 'var(--text-main)', background: 'transparent' }}>
                          — {t.output.message}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-message assistant">
            <div className="message-meta">AI Copilot • Processing...</div>
            <div className="bubble" style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--cyan-accent)' }}>
              <Loader2 size={16} className="animate-spin" style={{ animation: 'spin 1s linear infinite' }} />
              <span>Synthesizing clinical notes & synchronizing CRM record...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Quick Test Prompts */}
      <div className="quick-prompts-bar">
        <div className="quick-prompts-title">
          <Sparkles size={13} style={{ color: 'var(--amber-accent)' }} />
          <span>Quick Action Templates (Click to execute engagement workflows)</span>
        </div>
        <div className="prompts-list">
          {QUICK_PROMPTS.map((qp, index) => (
            <button
              key={index}
              className="prompt-chip"
              onClick={() => handleSendMessage(qp.text)}
              disabled={loading}
              title={qp.text}
            >
              <Play size={10} style={{ color: 'var(--cyan-accent)' }} />
              <span>{qp.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Chat Input Area */}
      <div className="chat-input-bar">
        <div className="chat-form">
          <textarea
            className="chat-textarea"
            placeholder="Type your interaction notes, voice transcript, or ask the AI to search history / suggest steps..."
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={loading}
          />
          <button
            className="chat-submit-btn"
            onClick={() => handleSendMessage()}
            disabled={loading || !inputMessage.trim()}
          >
            {loading ? <Loader2 size={18} /> : <Send size={18} />}
            <span>Send</span>
          </button>
        </div>
      </div>
    </div>
  );
}
