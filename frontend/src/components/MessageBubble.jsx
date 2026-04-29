import { User, Bot, AlertCircle, Route, Clock, Database } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  const isError = message.error;

  return (
    <div className={`flex gap-3 animate-fade-in ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 ${isError ? 'bg-red-500/10' : 'bg-blue-500/10'}`}>
          {isError ? <AlertCircle className="w-4 h-4 text-red-400" /> : <Bot className="w-4 h-4 text-blue-400" />}
        </div>
      )}

      <div className={`max-w-[75%] ${isUser ? 'order-first' : ''}`}>
        <div
          className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
            isUser
              ? 'bg-blue-600 text-white rounded-br-md'
              : isError
                ? 'bg-red-500/10 border border-red-500/20 text-red-300 rounded-bl-md'
                : 'bg-slate-800 border border-slate-700/50 text-slate-200 rounded-bl-md'
          }`}
        >
          {message.streaming && !message.content ? (
            <span className="text-slate-400 italic">Thinking...</span>
          ) : isUser ? (
            <p>{message.content}</p>
          ) : (
            <div className="prose prose-invert prose-sm max-w-none [&_pre]:bg-slate-900 [&_pre]:rounded-lg [&_pre]:p-3 [&_code]:text-blue-300 [&_h1]:text-base [&_h2]:text-sm [&_h3]:text-sm [&_p]:my-1.5 [&_ul]:my-1.5 [&_ol]:my-1.5 [&_li]:my-0.5">
              <ReactMarkdown>{message.content}</ReactMarkdown>
            </div>
          )}
        </div>

        {/* Meta info for assistant messages */}
        {!isUser && message.meta && (
          <div className="flex flex-wrap items-center gap-2 mt-1.5 px-1">
            {message.meta.intent && (
              <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700">
                <Route className="w-2.5 h-2.5" /> {message.meta.intent}
              </span>
            )}
            {message.meta.execution_path?.length > 0 && (
              <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 border border-slate-700">
                <Clock className="w-2.5 h-2.5" /> {message.meta.execution_path.join(' → ')}
              </span>
            )}
            {message.meta.cache_hit && (
              <span className="inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded-full bg-green-500/10 text-green-400 border border-green-500/20">
                <Database className="w-2.5 h-2.5" /> cache hit
              </span>
            )}
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-lg bg-blue-600/20 flex items-center justify-center flex-shrink-0">
          <User className="w-4 h-4 text-blue-400" />
        </div>
      )}
    </div>
  );
}
