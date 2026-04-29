import { useState } from 'react';
import { Plus, LayoutTemplate, Settings, Bell, Send, Loader2, ChevronDown } from 'lucide-react';
import Sidebar from './components/Sidebar';
import AgentGraph from './components/AgentGraph';
import LiveConsole from './components/LiveConsole';
import AgentInspector from './components/AgentInspector';
import SystemHealth from './components/SystemHealth';
import { useChat } from './hooks/useChat';

export default function App() {
  const { messages, isLoading, activeNode, executionPath, lastMeta, consoleLogs, nodeTimes, send, clear } = useChat();
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    send(input.trim());
    setInput('');
  };

  return (
    <div className="h-screen flex bg-[#f8f9fb]">
      {/* Left Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Header */}
        <header className="flex items-center justify-between px-6 py-4 bg-white border-b border-gray-200">
          <div>
            <h1 className="text-xl font-bold text-gray-900">Dashboard</h1>
            <p className="text-[13px] text-gray-400">Monitor and control your AI workflows in real-time</p>
          </div>
          <div className="flex items-center gap-2.5">
            <button className="flex items-center gap-2 px-4 py-2.5 rounded-lg bg-violet-600 text-white text-[13px] font-semibold hover:bg-violet-700 transition-colors shadow-sm">
              <Plus className="w-4 h-4" /> New Workflow
            </button>
            <button className="flex items-center gap-2 px-3.5 py-2.5 rounded-lg border border-gray-200 text-[13px] font-medium text-gray-600 hover:bg-gray-50 transition-colors">
              <LayoutTemplate className="w-4 h-4" /> Templates
            </button>
            <button className="p-2.5 rounded-lg text-gray-400 hover:bg-gray-100 transition-colors">
              <Settings className="w-[18px] h-[18px]" />
            </button>
            <button className="p-2.5 rounded-lg text-gray-400 hover:bg-gray-100 transition-colors relative">
              <Bell className="w-[18px] h-[18px]" />
              <span className="absolute top-1.5 right-1.5 w-2.5 h-2.5 rounded-full bg-red-500 border-2 border-white" />
            </button>
          </div>
        </header>

        {/* Content area */}
        <div className="flex-1 flex overflow-hidden">
          {/* Center column */}
          <div className="flex-1 flex flex-col min-w-0">
            {/* Execution Graph */}
            <div className="h-[55%] border-b border-gray-200 bg-white">
              <AgentGraph
                activeNode={activeNode}
                executionPath={executionPath}
                isLive={isLoading}
                nodeTimes={nodeTimes}
              />
            </div>

            {/* Bottom: System Health + Live Console */}
            <div className="flex-1 flex overflow-hidden">
              {/* System Health */}
              <div className="w-[240px] border-r border-gray-200 bg-white flex-shrink-0 overflow-y-auto">
                <SystemHealth />
              </div>

              {/* Live Console */}
              <div className="flex-1 bg-white overflow-hidden">
                <LiveConsole consoleLogs={consoleLogs} />
              </div>
            </div>
          </div>

          {/* Right Panel: Agent Inspector */}
          <div className="w-[300px] bg-white border-l border-gray-200 flex-shrink-0 overflow-hidden">
            <AgentInspector
              activeNode={activeNode}
              executionPath={executionPath}
              lastMeta={lastMeta}
              isLoading={isLoading}
            />
          </div>
        </div>

        {/* Bottom Input Bar */}
        <div className="bg-white border-t border-gray-200 px-6 py-3">
          <form onSubmit={handleSubmit} className="flex items-center gap-3">
            <div className="flex-1 relative">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask anything or describe a task..."
                disabled={isLoading}
                className="w-full px-4 py-3 pr-20 rounded-xl bg-gray-50 border border-gray-200 text-[14px] text-gray-800 placeholder-gray-400 focus:outline-none focus:border-violet-400 focus:ring-2 focus:ring-violet-100 disabled:opacity-50 transition-all"
              />
              <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-1">
                <button
                  type="button"
                  className="flex items-center gap-1 px-2.5 py-1 rounded-md text-[12px] font-medium text-gray-500 hover:bg-gray-200 transition-colors"
                >
                  Auto <ChevronDown className="w-3 h-3" />
                </button>
              </div>
            </div>
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="p-3 rounded-xl bg-violet-600 text-white hover:bg-violet-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors shadow-sm"
            >
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
