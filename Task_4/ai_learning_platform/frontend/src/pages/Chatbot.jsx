import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, Upload, User, Bot, Loader2, BookOpen } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const Chatbot = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [ingesting, setIngesting] = useState(false);
  const chatEndRef = useRef(null);
  const fileInputRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileUpload = async (e) => {
    const files = e.target.files;
    if (!files.length) return;

    setIngesting(true);
    const formData = new FormData();
    for (let file of files) {
      formData.append('files', file);
    }

    try {
      const res = await fetch('http://localhost:8000/ingest', {
        method: 'POST',
        body: formData,
      });
      const data = await res.json();
      alert(data.message);
    } catch (err) {
      console.error(err);
      alert('Failed to ingest document.');
    } finally {
      setIngesting(false);
    }
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: input, history: messages.slice(-5) }),
      });

      if (!response.body) return;

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let assistantMessage = { role: 'assistant', content: '' };
      
      setMessages(prev => [...prev, assistantMessage]);

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (!line.trim()) continue;
          try {
            const data = JSON.parse(line);
            if (data.token) {
              assistantMessage.content += data.token;
              setMessages(prev => {
                const newMessages = [...prev];
                newMessages[newMessages.length - 1] = { ...assistantMessage };
                return newMessages;
              });
            } else if (data.status === 'retrieving') {
               // Optional: Show status update
               console.log("Status:", data.message);
            }
          } catch (e) {
            console.error('Error parsing JSON:', e);
          }
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '80vh', gap: '1rem', marginTop: '2rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ fontSize: '2rem' }}>Tutor AI</h2>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <input 
            type="file" 
            ref={fileInputRef} 
            onChange={handleFileUpload} 
            style={{ display: 'none' }} 
            multiple 
            accept=".pdf,.txt,.md"
          />
          <button 
            className="btn glass" 
            onClick={() => fileInputRef.current.click()}
            disabled={ingesting}
          >
            {ingesting ? <Loader2 className="animate-spin" size={20} /> : <Upload size={20} />}
            {ingesting ? 'Ingesting...' : 'Add Knowledge'}
          </button>
        </div>
      </div>

      <div className="glass" style={{ flex: 1, overflowY: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', marginTop: '4rem', color: 'var(--text-muted)' }}>
            <BookOpen size={64} style={{ opacity: 0.2, marginBottom: '1rem' }} />
            <p>I'm your AI tutor. Ask me anything about your courses!</p>
          </div>
        )}
        
        <AnimatePresence>
          {messages.map((m, idx) => (
            <motion.div 
              key={idx}
              initial={{ opacity: 0, x: m.role === 'user' ? 20 : -20 }}
              animate={{ opacity: 1, x: 0 }}
              style={{
                display: 'flex',
                gap: '1rem',
                justifyContent: m.role === 'user' ? 'flex-end' : 'flex-start',
                alignItems: 'flex-start'
              }}
            >
              {m.role === 'assistant' && <div className="glass" style={{ padding: '0.5rem', borderRadius: '50%', background: 'var(--primary-glow)' }}><Bot size={20} /></div>}
              <div 
                className={m.role === 'user' ? 'btn-primary' : 'glass'} 
                style={{ 
                  padding: '0.75rem 1.25rem', 
                  maxWidth: '70%', 
                  borderRadius: '1rem',
                  textAlign: 'left',
                  fontSize: '0.95rem',
                  lineHeight: '1.5'
                }}
              >
                <ReactMarkdown>{m.content}</ReactMarkdown>
              </div>
              {m.role === 'user' && <div className="glass" style={{ padding: '0.5rem', borderRadius: '50%' }}><User size={20} /></div>}
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={chatEndRef} />
      </div>

      <div style={{ display: 'flex', gap: '1rem', background: 'transparent' }}>
        <input 
          className="glass" 
          style={{ flex: 1, padding: '1rem', borderRadius: '1rem', outline: 'none', color: 'white', border: '1px solid var(--border)' }}
          placeholder="Ask a question..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button 
          className="btn btn-primary" 
          onClick={sendMessage}
          disabled={loading || !input.trim()}
        >
          {loading ? <Loader2 className="animate-spin" size={20} /> : <Send size={20} />}
        </button>
      </div>
    </div>
  );
};

export default Chatbot;
