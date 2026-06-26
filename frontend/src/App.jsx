import React, { useState, useRef, useEffect } from 'react';
import { chatWithAgent } from './services/api';
import './index.css';

// Specialized Data Renderer Component
const DataRenderer = ({ data }) => {
  if (!data || !data.type) return null;

  switch (data.type) {
    case 'study_plan':
      return (
        <div className="card study-card">
          <h4>📚 Study Plan: {data.subject}</h4>
          <div className="meta-info">
            <span>Days left: <strong>{data.days_until_exam}</strong></span>
            <span>Daily hours: <strong>{data.daily_hours}</strong></span>
          </div>
          <table className="data-table">
            <thead>
              <tr>
                <th>Topic</th>
                <th>Duration (min)</th>
                <th>Strategy</th>
              </tr>
            </thead>
            <tbody>
              {data.sessions?.map((s, i) => (
                <tr key={i}>
                  <td>{s.topic}</td>
                  <td>{s.duration_minutes}</td>
                  <td>{s.strategy}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
      
    case 'attendance':
      return (
        <div className="card attendance-card">
          <h4>✅ Attendance Summary</h4>
          <div className="progress-container">
            <div 
              className="progress-ring" 
              style={{'--percentage': `${data.current_percentage}%`, '--ring-color': data.status === 'safe' ? '#22c55e' : '#ef4444'}}
            >
              <div className="progress-inner">{data.current_percentage}%</div>
            </div>
            <div className="stats">
              <p>Attended: <strong>{data.classes_attended} / {data.total_classes}</strong></p>
              {data.status === 'safe' ? (
                <p className="status safe">Safe to miss: {data.can_miss} classes</p>
              ) : (
                <p className="status danger">Needed for 75%: {data.classes_needed} classes</p>
              )}
            </div>
          </div>
        </div>
      );
      
    case 'assignment':
      return (
        <div className="card assignment-card">
          <h4>📝 {data.title}</h4>
          <div className="meta-info">
            <span className={`badge ${data.urgency.toLowerCase()}`}>{data.urgency} Priority</span>
            <span>Due in: <strong>{data.due_in_days} days</strong></span>
          </div>
          <div className="stats">
            <p>Score: {data.priority_score}</p>
            <p>Recommended: <strong>{data.daily_hours_needed} hours/day</strong></p>
          </div>
        </div>
      );

    case 'career':
      return (
        <div className="card career-card">
          <h4>💼 Career Roadmap: {data.focus_area}</h4>
          <div className="tags">
            {data.skill_gaps?.map((gap, i) => <span key={i} className="tag error">{gap}</span>)}
          </div>
          <ul className="timeline">
            {data.roadmap?.map((step, i) => (
              <li key={i}>
                <strong>{step.step}</strong>: {step.description}
              </li>
            ))}
          </ul>
        </div>
      );
      
    default:
      return (
        <div className="message-data">
          <pre>{JSON.stringify(data, null, 2)}</pre>
        </div>
      );
  }
};

function App() {
  const [messages, setMessages] = useState([
    { role: 'agent', content: 'Hello! I am your AI CampusCopilot. How can I help you today?', agentName: 'planner_agent' }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!inputValue.trim()) return;

    const userMessage = inputValue.trim();
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setInputValue('');
    setLoading(true);

    try {
      const res = await chatWithAgent(userMessage);
      setMessages(prev => [...prev, { 
        role: 'agent', 
        content: res.content,
        agentName: res.agent_name,
        data: res.data,
        subResponses: res.sub_responses
      }]);
    } catch (error) {
      setMessages(prev => [...prev, { 
        role: 'agent', 
        content: 'Sorry, I encountered an error. Please try again.',
        agentName: 'system_error'
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>CampusCopilot</h2>
          <span className="badge primary">Beta</span>
        </div>
        <nav className="sidebar-nav">
          <button className="nav-item active">💬 Chat Orchestrator</button>
          <div className="divider"></div>
          <div className="nav-label">Agents Online</div>
          <div className="agent-status"><span className="status-dot green"></span> Study Agent</div>
          <div className="agent-status"><span className="status-dot green"></span> Attendance Agent</div>
          <div className="agent-status"><span className="status-dot green"></span> Assignment Agent</div>
          <div className="agent-status"><span className="status-dot green"></span> Career Agent</div>
        </nav>
      </aside>

      {/* Main Chat Area */}
      <main className="chat-container">
        <div className="chat-messages">
          {messages.map((msg, index) => (
            <div key={index} className={`message-wrapper ${msg.role === 'user' ? 'user-wrapper' : 'agent-wrapper'}`}>
              {msg.role === 'agent' && (
                <div className="agent-avatar">🤖</div>
              )}
              <div className={`message-bubble ${msg.role === 'user' ? 'user-bubble' : 'agent-bubble'}`}>
                {msg.role === 'agent' && msg.agentName && (
                  <div className="agent-label">{msg.agentName.replace('_', ' ').toUpperCase()}</div>
                )}
                
                <p>{msg.content}</p>
                
                {/* Render top-level data if any */}
                <DataRenderer data={msg.data} />
                
                {/* Render sub-responses from delegated agents */}
                {msg.subResponses && msg.subResponses.length > 0 && (
                  <div className="sub-responses">
                    {msg.subResponses.map((sub, i) => (
                      <div key={i} className="sub-response">
                         <div className="agent-label sub-label">↳ {sub.agent_name.replace('_', ' ').toUpperCase()}</div>
                         <p>{sub.content}</p>
                         <DataRenderer data={sub.data} />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="message-wrapper agent-wrapper">
              <div className="agent-avatar">🤖</div>
              <div className="message-bubble agent-bubble loading-bubble">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="chat-input-area">
          <form onSubmit={handleSend} className="input-form">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="E.g., I have a math exam next week and my attendance is 70%..."
              disabled={loading}
              autoFocus
            />
            <button type="submit" disabled={loading || !inputValue.trim()}>
              Send
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

export default App;
