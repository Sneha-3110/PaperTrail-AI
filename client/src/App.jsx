import { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Search, Loader2, Zap, BookOpen, DollarSign, Clock, Globe, Copy, Check } from 'lucide-react'; 
import './index.css';

// --- SYNTAX HIGHLIGHTING ---
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

// --- HELPER FUNCTIONS ---
const getHostname = (url) => {
  try {
    const urlString = typeof url === 'object' ? url.url : url;
    if (!urlString || !urlString.startsWith('http')) return "Source"; 
    return new URL(urlString).hostname.replace('www.', '');
  } catch (error) {
    return "Link";
  }
};

const CodeBlock = ({ language, children }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(children);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div style={{ position: 'relative', margin: '1.5rem 0', borderRadius: '8px', overflow: 'hidden' }}>
      <div style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        background: '#1e293b', padding: '0.5rem 1rem', borderBottom: '1px solid #334155',
        fontSize: '0.8rem', color: '#94a3b8'
      }}>
        <span>{language || 'code'}</span>
        <button onClick={handleCopy} style={{ background: 'transparent', padding: 0, border: 'none', color: copied ? '#4ade80' : '#94a3b8', cursor: 'pointer' }}>
          {copied ? <Check size={16} /> : <Copy size={16} />}
        </button>
      </div>
      <SyntaxHighlighter language={language || 'text'} style={vscDarkPlus} customStyle={{ margin: 0, borderRadius: 0 }} showLineNumbers={true}>
        {children}
      </SyntaxHighlighter>
    </div>
  );
};

const AgentStatus = ({ step }) => {
  const steps = [
    { id: 1, label: "Analyzing Request & Checking Memory" },
    { id: 2, label: "Searching Trusted Sources (Tavily)" },
    { id: 3, label: "Reading & Verifying Content" },
    { id: 4, label: "Synthesizing Final Report" }
  ];

  return (
    <div className="agent-status" style={{ 
      background: 'rgba(30, 41, 59, 0.4)', 
      backdropFilter: 'blur(4px)',
      border: '1px solid rgba(59, 130, 246, 0.2)',
      borderRadius: '12px',
      padding: '1.5rem',
      marginTop: '2rem'
    }}>
      {steps.map((s) => (
        <div 
          key={s.id} 
          className={`status-step ${step === s.id ? 'active-pulse' : ''}`}
          style={{ 
            display: 'flex', 
            alignItems: 'center', 
            gap: '12px', 
            marginBottom: '12px',
            color: step > s.id ? '#10b981' : step === s.id ? '#60a5fa' : '#64748b',
            fontWeight: step === s.id ? '500' : '400',
            transition: 'all 0.3s ease'
          }}
        >
          {/* Icon Logic */}
          {step > s.id ? (
            <div style={{ background: 'rgba(16, 185, 129, 0.2)', borderRadius: '50%', padding: '4px' }}>
              <Check size={14} color="#10b981" />
            </div>
          ) : step === s.id ? (
            <Loader2 size={18} className="animate-spin" color="#60a5fa" />
          ) : (
            <div style={{ width: 18, height: 18, borderRadius: '50%', border: '2px solid #334155' }} />
          )}

          {/* Text Logic */}
          <span>
            {s.label}
            {step === s.id && <span className="typing-dots">...</span>}
          </span>
        </div>
      ))}
    </div>
  );
};

function App() {
  const [query, setQuery] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [mode, setMode] = useState('quick'); 
  const [step, setStep] = useState(0);

  const handleDownload = () => {
    if (!result) return;
    const element = document.createElement("a");
    const file = new Blob([`# Research Report: ${query}\n\n${result.answer}\n\n## Sources\n${result.sources.map(s => `- ${s.url}`).join('\n')}`], {type: 'text/markdown'});
    element.href = URL.createObjectURL(file);
    element.download = `research-${Date.now()}.md`;
    document.body.appendChild(element);
    element.click();
  };

  const handleSearch = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setStep(1);
    setError('');
    setResult(null);

    try {
      setTimeout(() => setStep(2), 800);
      const response = await axios.post('http://localhost:8000/api/research', {
        query: query, mode: mode, user_id: "default_user"
      });
      setStep(3);
      setTimeout(() => {
        setStep(4);
        setTimeout(() => {
           setResult(response.data);
           setLoading(false);
           setStep(0);
        }, 800);
      }, 800);
    } catch (err) {
      setError('Failed to fetch research.');
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
        <h1 style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>PaperTrail AI</h1>
        <p style={{ color: '#94a3b8' }}>Production-grade autonomous research powered by Gemini & Tavily</p>
      </div>

      <div className="search-box-container">
        {/* Mode Toggle */}
        <div className="mode-toggle">
            <button onClick={() => setMode('quick')} className={`mode-btn ${mode === 'quick' ? 'active' : ''}`}>
                🚀 Quick Mode
            </button>
            <button onClick={() => setMode('deep')} className={`mode-btn ${mode === 'deep' ? 'active' : ''}`}>
                🧠 Deep Mode
            </button>
        </div>

        {/* Input Area */}
        <div className="search-box">
            <input 
              name="search"
              id="search-input"
              type="text" 
              placeholder="Ask a technical question..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            />
            <button onClick={handleSearch} disabled={loading} style={{ background: 'var(--accent)', color: 'white', borderRadius: '8px' }}>
              {loading ? <Loader2 className="animate-spin" /> : <Search />}
            </button>
        </div>
      </div>

      {loading && <AgentStatus step={step} />}

      {error && (
        <div style={{ color: '#f87171', marginTop: '1rem', textAlign: 'center', padding: '1rem', background: 'rgba(239, 68, 68, 0.1)', borderRadius: '8px', border: '1px solid #ef4444' }}>
          {error}
        </div>
      )}

      {result && (
        <div className="result-card">
          <div style={{ marginBottom: '2rem', lineHeight: '1.6' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem', color: '#3b82f6' }}>
              {mode === 'quick' ? <Zap size={20} /> : <BookOpen size={20} />}
              
              <h3 style={{ margin: 0 }}>
                {mode === 'quick' ? 'Quick Answer' : 'Deep Research Report'}
              </h3>
            </div>
            <ReactMarkdown 
              components={{
                code({node, inline, className, children, ...props}) {
                  const match = /language-(\w+)/.exec(className || '');
                  
                  const isCodeBlock = !inline;

                  return isCodeBlock ? (
                    <CodeBlock language={match ? match[1] : 'text'}>
                      {String(children).replace(/\n$/, '')}
                    </CodeBlock>
                  ) : (
                    <code className={className} {...props} style={{background: '#334155', padding: '2px 6px', borderRadius: '4px'}}>
                      {children}
                    </code>
                  )
                }
              }}
            >
              {result.answer || "No answer generated."}
            </ReactMarkdown>
          </div>

          {result.sources && result.sources.length > 0 && (
            <div style={{ marginBottom: '2rem' }}>
               <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem', color: '#3b82f6' }}>
                <BookOpen size={20} />
                <h3 style={{ margin: 0 }}>Sources</h3>
              </div>
              <div className="sources-grid">
                {result.sources.map((source, index) => (
                    <a key={index} href={typeof source === 'object' ? source.url : source} target="_blank" rel="noopener noreferrer" className="source-card">
                      <div style={{ background: '#334155', padding: '6px', borderRadius: '4px' }}>
                        <Globe size={14} color="#94a3b8" />
                      </div>
                      <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {getHostname(source)}
                      </span>
                    </a>
                ))}
              </div>
            </div>
          )}

          <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '1rem' }}>
             <button onClick={handleDownload} style={{ background: '#334155', fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '8px', padding: '8px 16px', borderRadius: '6px', border: 'none', color: 'white', cursor: 'pointer' }}>
               📥 Download Report
             </button>
          </div>

          <div className="metrics">
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <DollarSign size={16} />
              <span>Cost: ${result.cost ? result.cost.toFixed(6) : "0.0000"}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Clock size={16} />
              <span>Latency: {result.latency}s</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;