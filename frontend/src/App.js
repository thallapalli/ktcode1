import React, { useState, useEffect } from 'react';
import Editor from '@monaco-editor/react';
import { Send, FolderOpen, Github, MessageSquare, Code } from 'lucide-react';

const App = () => {
  const [repoUrl, setRepoUrl] = useState('');
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [fileContent, setFileContent] = useState('// Select a file to view code');
  const [selectedFile, setSelectedFile] = useState(null);
  const [files, setFiles] = useState([]);

  // Mock initial state for demo
  useEffect(() => {
    setMessages([
      { role: 'assistant', content: "Hello! I'm your coding agent. Paste a GitHub URL to get started." }
    ]);
  }, []);

  const handleImport = async () => {
    setLoading(true);
    // Simulating API call to /import
    setTimeout(() => {
      setFiles(['index.js', 'package.json', 'README.md']);
      setLoading(false);
    }, 1500);
  };

  const handleSend = async () => {
    if (!input.trim()) return;
    const newMessages = [...messages, { role: 'user', content: input }];
    setMessages(newMessages);
    setInput('');
    // Simulate Agent response
    setTimeout(() => {
      setMessages(prev => [...prev, { role: 'assistant', content: `I'll help you with "${input}". Let me analyze the files.` }]);
    }, 1000);
  };

  const handleFileClick = (file) => {
    setSelectedFile(file);
    setFileContent(`// Content of ${file}\n\nfunction hello() {\n  console.log("Editing ${file}...");\n}`);
  };

  return (
    <div style={{ display: 'flex', height: '100vh', backgroundColor: '#1e1e1e', color: '#fff', overflow: 'hidden' }}>
      
      {/* Sidebar */}
      <div style={{ width: '300px', borderRight: '1px solid #333', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '20px', borderBottom: '1px solid #333' }}>
          <h3 style={{ margin: 0, display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Code size={20} /> DevAgent
          </h3>
        </div>

        <div style={{ padding: '15px' }}>
          <div style={{ display: 'flex', gap: '5px', marginBottom: '15px' }}>
            <input 
              placeholder="https://github.com/user/repo" 
              value={repoUrl} 
              onChange={(e) => setRepoUrl(e.target.value)}
              style={{ 
                flex: 1, 
                backgroundColor: '#2d2d2d', 
                border: '1px solid #444', 
                color: '#fff', 
                padding: '8px', 
                borderRadius: '4px' 
              }}
            />
            <button 
              onClick={handleImport} 
              disabled={loading}
              style={{ 
                backgroundColor: '#0e639c', 
                border: 'none', 
                color: '#fff', 
                padding: '8px 12px', 
                borderRadius: '4px', 
                cursor: 'pointer' 
              }}
            >
              {loading ? '...' : <Github size={18} />}
            </button>
          </div>

          <div style={{ overflowY: 'auto', flex: 1 }}>
            <p style={{ fontSize: '12px', color: '#888', textTransform: 'uppercase', marginBottom: '10px' }}>Files</p>
            {files.map(f => (
              <div 
                key={f} 
                onClick={() => handleFileClick(f)}
                style={{ 
                  padding: '6px 10px', 
                  cursor: 'pointer', 
                  borderRadius: '4px',
                  backgroundColor: selectedFile === f ? '#37373d' : 'transparent',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  fontSize: '14px'
                }}
              >
                <FolderOpen size={14} /> {f}
              </div>
            ))}
          </div>
        </div>
        
        <div style={{ marginTop: 'auto', padding: '15px', borderTop: '1px solid #333' }}>
          <button style={{ width: '100%', padding: '10px', backgroundColor: '#333', border: 'none', color: '#fff', borderRadius: '4px', cursor: 'pointer' }}>
            Settings
          </button>
        </div>
      </div>

      {/* Editor Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '10px 20px', backgroundColor: '#252526', fontSize: '13px', color: '#ccc' }}>
          {selectedFile || 'No file selected'}
        </div>
        <div style={{ flex: 1 }}>
          <Editor
            height="100%"
            defaultLanguage="javascript"
            theme="vs-dark"
            value={fileContent}
            onChange={(value) => setFileContent(value)}
            options={{
              minimap: { enabled: false },
              fontSize: 14,
              automaticLayout: true,
            }}
          />
        </div>
      </div>

      {/* Chat Area */}
      <div style={{ width: '350px', borderLeft: '1px solid #333', display: 'flex', flexDirection: 'column', backgroundColor: '#252526' }}>
        <div style={{ padding: '15px', borderBottom: '1px solid #333', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <MessageSquare size={18} /> Chat
        </div>
        
        <div style={{ flex: 1, overflowY: 'auto', padding: '15px' }}>
          {messages.map((m, i) => (
            <div key={i} style={{ marginBottom: '20px' }}>
              <div style={{ fontSize: '12px', color: '#888', marginBottom: '5px' }}>
                {m.role === 'user' ? 'YOU' : 'AGENT'}
              </div>
              <div style={{ 
                backgroundColor: m.role === 'user' ? '#0e639c' : '#37373d', 
                padding: '10px', 
                borderRadius: '6px',
                fontSize: '14px',
                lineHeight: '1.4'
              }}>
                {m.content}
              </div>
            </div>
          ))}
        </div>

        <div style={{ padding: '15px', borderTop: '1px solid #333' }}>
          <div style={{ position: 'relative' }}>
            <textarea 
              value={input} 
              onChange={(e) => setInput(e.target.value)} 
              onKeyPress={(e) => e.key === 'Enter' && !e.shiftKey && (e.preventDefault(), handleSend())}
              placeholder="How can I help?" 
              style={{ 
                width: '100%', 
                backgroundColor: '#3c3c3c', 
                border: '1px solid #555', 
                color: '#fff', 
                padding: '10px 40px 10px 10px', 
                borderRadius: '4px',
                resize: 'none',
                height: '80px',
                fontSize: '14px'
              }}
            />
            <button 
              onClick={handleSend}
              style={{ 
                position: 'absolute', 
                right: '10px', 
                bottom: '10px', 
                backgroundColor: 'transparent', 
                border: 'none', 
                color: '#0e639c', 
                cursor: 'pointer' 
              }}
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default App;
