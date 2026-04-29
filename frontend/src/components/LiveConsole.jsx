import { useState, useRef, useEffect } from 'react';

const TABS = ['LIVE CONSOLE', 'EVENTS', 'LOGS', 'MEMORY'];

const NODE_COLORS = {
  router: 'text-violet-600',
  researcher: 'text-emerald-600',
  coder: 'text-blue-600',
  analyst: 'text-amber-600',
  writer: 'text-pink-600',
  reviewer: 'text-purple-600',
};

const NODE_ACTIONS = {
  router: 'Routing query to specialized agents...',
  researcher: 'Searching for relevant information...',
  coder: 'Analyzing code requirements...',
  analyst: 'Processing data and generating insights...',
  writer: 'Drafting comprehensive response...',
  reviewer: 'Reviewing and finalizing output...',
};

export default function LiveConsole({ consoleLogs }) {
  const [activeTab, setActiveTab] = useState('LIVE CONSOLE');
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [consoleLogs]);

  return (
    <div className="flex flex-col h-full">
      {/* Tabs */}
      <div className="flex items-center gap-0 border-b border-gray-200 px-2">
        {TABS.map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 text-[13px] font-semibold tracking-wide transition-colors border-b-2 ${
              activeTab === tab
                ? 'text-violet-700 border-violet-600'
                : 'text-gray-400 border-transparent hover:text-gray-600'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Log entries */}
      <div className="flex-1 overflow-y-auto px-5 py-3 space-y-1">
        {consoleLogs.length === 0 && (
          <div className="text-[13px] text-gray-400 py-6 text-center">
            Send a query to see live agent execution logs
          </div>
        )}
        {consoleLogs.map((log, i) => (
          <div key={i} className="flex items-start gap-4 py-1.5 animate-fade-in">
            <span className="text-[13px] text-gray-400 font-mono tabular-nums flex-shrink-0 mt-px">
              {log.time}
            </span>
            <span className={`text-[13px] font-bold capitalize flex-shrink-0 min-w-[90px] ${NODE_COLORS[log.node] || 'text-gray-600'}`}>
              {log.node}
            </span>
            <span className="text-[13px] text-gray-600">
              {log.message || NODE_ACTIONS[log.node] || 'Processing...'}
            </span>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}
