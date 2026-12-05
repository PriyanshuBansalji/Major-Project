import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import {
  Bot,
  Send,
  User,
  Sparkles,
  BookOpen,
  AlertCircle,
  RefreshCw
} from 'lucide-react';
import { api } from '../lib/api';
import { ChatMessage } from '../types';

const SUGGESTED_PROMPTS = [
  "What is EternalBlue and why is it dangerous?",
  "Explain what a port scan looks like in network traffic",
  "How do I know if SSH brute force is happening?",
  "What should I do if I see large data transfers going out?"
];

export const AIAnalystPage: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content: "Hi! I'm your security assistant for this platform.\n\nAsk me anything about the alerts you're seeing, what a specific attack means, or what steps to take next. I'll answer based on what's actually in your network data and the security knowledge base.\n\nWhat would you like to know?",
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async (textToSend?: string) => {
    const text = textToSend || input;
    if (!text.trim() || loading) return;

    const userMsg: ChatMessage = { role: 'user', content: text };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await api.chatAnalyst(text, undefined, messages);
      const assistantMsg: ChatMessage = {
        role: 'assistant',
        content: res.answer,
        references: res.references,
        telemetry_grounding: res.telemetry_grounding,
        uncertainty_note: res.uncertainty_note,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: `**Error:** Unable to complete reasoning query: ${err.message || 'Service unreachable'}.`,
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col p-6 space-y-4 overflow-hidden h-[calc(100vh-4rem)]">
      {/* Header Banner */}
      <div className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <div className="w-7 h-7 rounded bg-slate-800 border border-slate-700 flex items-center justify-center text-slate-400">
            <Bot className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              Security Assistant
              <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-purple-950 text-purple-300 border border-purple-800">
                Gemini + RAG
              </span>
            </h2>
            <p className="text-xs text-slate-400">Ask about alerts, attacks, or what steps to take next</p>
          </div>
        </div>
      </div>

      {/* Chat Messages Body */}
      <div className="flex-1 rounded-xl bg-slate-900/90 border border-slate-800 p-4 overflow-y-auto space-y-4">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex gap-3 max-w-3xl ${
              msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''
            }`}
          >
            {/* Avatar */}
            <div
              className={`w-7 h-7 rounded shrink-0 flex items-center justify-center text-xs ${
                msg.role === 'user'
                  ? 'bg-slate-700 text-slate-300 border border-slate-600'
                  : 'bg-slate-800 text-slate-300 border border-slate-700'
              }`}
            >
              {msg.role === 'user' ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
            </div>

            {/* Bubble */}
            <div
              className={`rounded-xl p-4 text-xs leading-relaxed space-y-3 max-w-2xl ${
                msg.role === 'user'
                  ? 'bg-slate-800 border border-slate-700 text-slate-200 rounded-tr-none'
                  : 'bg-slate-900 border border-slate-800 text-slate-200 rounded-tl-none'
              }`}
            >
              <div className="prose prose-invert prose-xs max-w-none font-sans">
                <ReactMarkdown
                  components={{
                    h1: ({children}) => <h1 className="text-sm font-bold text-white mb-2">{children}</h1>,
                    h2: ({children}) => <h2 className="text-xs font-bold text-cyan-300 mb-1 mt-3">{children}</h2>,
                    h3: ({children}) => <h3 className="text-xs font-semibold text-purple-300 mb-1 mt-2">{children}</h3>,
                    p: ({children}) => <p className="text-xs text-slate-200 leading-relaxed mb-2">{children}</p>,
                    strong: ({children}) => <strong className="text-white font-semibold">{children}</strong>,
                    em: ({children}) => <em className="text-slate-300 italic">{children}</em>,
                    ul: ({children}) => <ul className="list-disc list-inside space-y-1 mb-2 text-slate-300">{children}</ul>,
                    ol: ({children}) => <ol className="list-decimal list-inside space-y-1 mb-2 text-slate-300">{children}</ol>,
                    li: ({children}) => <li className="text-xs text-slate-300">{children}</li>,
                    code: ({children}) => <code className="bg-slate-800 text-cyan-300 px-1 py-0.5 rounded text-[11px] font-mono">{children}</code>,
                    blockquote: ({children}) => <blockquote className="border-l-2 border-purple-500 pl-3 text-slate-400 italic">{children}</blockquote>,
                    hr: () => <hr className="border-slate-700 my-2" />,
                  }}
                >
                  {msg.content}
                </ReactMarkdown>
              </div>

              {/* RAG References Block */}
              {msg.references && msg.references.length > 0 && (
                <div className="p-3 rounded bg-slate-800/60 border border-slate-700 space-y-1.5 mt-2">
                  <span className="text-[10px] uppercase font-semibold text-slate-400 flex items-center gap-1">
                    <BookOpen className="w-3 h-3" /> Sources
                  </span>
                  <div className="space-y-1">
                    {msg.references.map((ref: any, rIdx: number) => (
                      <div key={rIdx} className="text-[11px] text-slate-400">
                        <span className="font-medium text-slate-300">• {ref.title}</span>: {ref.content.slice(0, 140)}...
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Uncertainty Note */}
              {msg.uncertainty_note && (
                <div className="text-[10px] text-slate-400 flex items-center gap-1.5 pt-1 border-t border-slate-800">
                  <AlertCircle className="w-3 h-3 text-amber-400 shrink-0" />
                  <span>{msg.uncertainty_note}</span>
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex gap-3 max-w-xl">
            <div className="w-7 h-7 rounded-lg bg-purple-950 text-purple-300 border border-purple-800 flex items-center justify-center">
              <Bot className="w-4 h-4" />
            </div>
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 text-xs text-slate-400 flex items-center gap-2">
              <RefreshCw className="w-3.5 h-3.5 animate-spin text-purple-400" />
              <span>Analyzing telemetry & retrieving threat intelligence...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Quick Prompts */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 shrink-0">
        <Sparkles className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
        <span className="text-[11px] text-slate-400 shrink-0">Suggested:</span>
        {SUGGESTED_PROMPTS.map((prompt, i) => (
          <button
            key={i}
            onClick={() => handleSend(prompt)}
            className="text-[11px] px-3 py-1 rounded-full bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 whitespace-nowrap transition-colors"
          >
            {prompt}
          </button>
        ))}
      </div>

      {/* Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="flex items-center gap-2 shrink-0"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask anything — what does this alert mean? what should I do next?..."
          className="flex-1 bg-slate-900 border border-slate-700 rounded-xl px-4 py-3 text-xs text-slate-200 placeholder-slate-400 focus:outline-none focus:border-cyan-500"
        />
        <button
          type="submit"
          disabled={!input.trim() || loading}
          className="p-3 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white transition-colors"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};

