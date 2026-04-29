import { Brain, Wrench, Database, Cpu } from 'lucide-react';

export default function AgentInspector({ activeNode, executionPath, lastMeta, isLoading }) {
  const currentNode = activeNode || lastMeta?.execution_path?.slice(-1)[0] || null;
  const isSmart = currentNode === 'coder' || currentNode === 'analyst';

  return (
    <div className="h-full overflow-y-auto">
      {/* Header */}
      <div className="px-5 py-4 border-b border-gray-200">
        <h2 className="text-[13px] font-bold text-gray-800 uppercase tracking-wider">Agent Inspector</h2>
      </div>

      <div className="px-5 py-4 space-y-6">
        {/* Active Agent */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-violet-100 flex items-center justify-center">
              <Brain className="w-5 h-5 text-violet-600" />
            </div>
            <span className="text-[15px] font-bold text-gray-900 capitalize">
              {currentNode || 'Idle'}
            </span>
          </div>
          <span className={`text-[13px] font-semibold ${
            isLoading ? 'text-amber-500' : lastMeta ? 'text-emerald-500' : 'text-gray-400'
          }`}>
            {isLoading ? 'Processing' : lastMeta ? 'Complete' : 'Idle'}
          </span>
        </div>

        {/* Tool Calls */}
        <div>
          <h3 className="text-[12px] font-bold text-gray-800 uppercase tracking-wider mb-3">Tool Calls</h3>
          <div className="space-y-2.5">
            {[
              { name: 'web_search', latency: lastMeta?.latency_ms?.web_search },
              { name: 'python_repl', latency: lastMeta?.latency_ms?.python_repl },
              { name: 'calculator', latency: lastMeta?.latency_ms?.calculator },
            ].map((tool) => (
              <div key={tool.name} className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <Wrench className="w-4 h-4 text-gray-400" />
                  <span className="text-[13px] text-gray-700">{tool.name}</span>
                </div>
                <div className="flex items-center gap-2">
                  {tool.latency ? (
                    <>
                      <span className="text-[13px] font-semibold text-gray-800">{(tool.latency / 1000).toFixed(1)}s</span>
                      <div className="w-2.5 h-2.5 rounded-full bg-emerald-400" />
                    </>
                  ) : (
                    <span className="text-[13px] text-gray-400">--</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Memory Context */}
        <div>
          <h3 className="text-[12px] font-bold text-gray-800 uppercase tracking-wider mb-3">Memory Context</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-[13px] text-gray-500">Relevant memories</span>
              <span className="text-[13px] font-semibold text-gray-800">
                {lastMeta?.token_usage?.total ? Math.ceil(lastMeta.token_usage.total / 300) : 0}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-[13px] text-gray-500">Context window</span>
              <span className="text-[13px] font-semibold text-gray-800">
                {lastMeta?.token_usage?.total ? `${(lastMeta.token_usage.total / 1000).toFixed(1)}K` : '0'} / 16K
              </span>
            </div>
          </div>
        </div>

        {/* Model Info */}
        <div>
          <h3 className="text-[12px] font-bold text-gray-800 uppercase tracking-wider mb-3">Model Info</h3>
          <div className="flex items-center gap-3">
            <Cpu className="w-5 h-5 text-gray-400" />
            <div>
              <div className="text-[14px] font-semibold text-gray-900">
                {isSmart ? 'GPT-4' : 'GPT-3.5-Turbo'}
              </div>
              <div className="text-[12px] text-gray-400">
                Temperature: {isSmart ? '0.1' : '0.3'} · Max Tokens: 4096
              </div>
            </div>
          </div>
        </div>

        {/* Execution Path */}
        {lastMeta?.execution_path?.length > 0 && (
          <div>
            <h3 className="text-[12px] font-bold text-gray-800 uppercase tracking-wider mb-3">Execution Path</h3>
            <div className="flex flex-wrap gap-1.5">
              {lastMeta.execution_path.map((node, i) => (
                <span key={i} className="inline-flex items-center gap-1 text-[12px] font-medium px-2.5 py-1 rounded-lg bg-violet-50 text-violet-700 border border-violet-200">
                  {i > 0 && <span className="text-violet-300 mr-0.5">→</span>}
                  {node}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
