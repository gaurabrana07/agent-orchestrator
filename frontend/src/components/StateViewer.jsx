import { useState, useEffect } from 'react';
import { BarChart3, Cpu, Clock, Database, TrendingUp, Activity } from 'lucide-react';
import { getMetrics } from '../lib/api';

function StatCard({ icon: Icon, label, value, sub, color = 'blue' }) {
  const colors = {
    blue: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
    green: 'bg-green-500/10 text-green-400 border-green-500/20',
    amber: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
    purple: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
  };

  return (
    <div className={`rounded-xl border p-3 ${colors[color]}`}>
      <div className="flex items-center gap-2 mb-1">
        <Icon className="w-3.5 h-3.5" />
        <span className="text-[10px] uppercase tracking-wider opacity-70">{label}</span>
      </div>
      <div className="text-lg font-bold">{value}</div>
      {sub && <div className="text-[10px] opacity-60 mt-0.5">{sub}</div>}
    </div>
  );
}

export default function StateViewer({ lastMeta }) {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    const load = () => getMetrics().then(setMetrics).catch(() => {});
    load();
    const interval = setInterval(load, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="h-full overflow-y-auto p-3 space-y-3">
      <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
        <Activity className="w-3.5 h-3.5" /> System Metrics
      </h3>

      {/* Stats grid */}
      <div className="grid grid-cols-2 gap-2">
        <StatCard
          icon={BarChart3}
          label="Queries"
          value={metrics?.total_queries || 0}
          color="blue"
        />
        <StatCard
          icon={Database}
          label="Cache Rate"
          value={`${((metrics?.cache_hit_rate || 0) * 100).toFixed(0)}%`}
          sub={`${metrics?.total_tokens?.tokens_saved_by_cache || 0} tokens saved`}
          color="green"
        />
        <StatCard
          icon={Clock}
          label="Avg Latency"
          value={`${metrics?.avg_latency_ms?.overall || 0}ms`}
          color="amber"
        />
        <StatCard
          icon={Cpu}
          label="Model Ratio"
          value={`${((metrics?.model_usage?.cheap_model_ratio || 0) * 100).toFixed(0)}% cheap`}
          sub="GPT-3.5 vs GPT-4"
          color="purple"
        />
      </div>

      {/* Last query info */}
      {lastMeta && (
        <div className="rounded-xl border border-slate-700/50 bg-slate-800/50 p-3 space-y-2">
          <h4 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Last Query</h4>

          {lastMeta.intent && (
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-500">Intent</span>
              <span className="text-blue-400 font-medium capitalize">{lastMeta.intent}</span>
            </div>
          )}

          {lastMeta.execution_path?.length > 0 && (
            <div>
              <span className="text-[10px] text-slate-500">Execution Path</span>
              <div className="flex flex-wrap gap-1 mt-1">
                {lastMeta.execution_path.map((node, i) => (
                  <span key={i} className="text-[10px] px-1.5 py-0.5 rounded bg-slate-700 text-slate-300">
                    {i > 0 && <span className="text-slate-500 mr-1">→</span>}
                    {node}
                  </span>
                ))}
              </div>
            </div>
          )}

          {lastMeta.cache_hit && (
            <div className="text-[10px] text-green-400 flex items-center gap-1">
              <Database className="w-3 h-3" /> Served from semantic cache
            </div>
          )}
        </div>
      )}

      {/* Recent queries */}
      {metrics?.recent_queries?.length > 0 && (
        <div className="rounded-xl border border-slate-700/50 bg-slate-800/50 p-3">
          <h4 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider mb-2">Recent Queries</h4>
          <div className="space-y-1.5">
            {metrics.recent_queries.slice(-5).reverse().map((q, i) => (
              <div key={i} className="text-[10px] flex items-center justify-between gap-2">
                <span className="text-slate-300 truncate flex-1">{q.query}</span>
                <span className={`px-1.5 py-0.5 rounded ${q.cache_hit ? 'bg-green-500/10 text-green-400' : 'bg-slate-700 text-slate-400'}`}>
                  {q.cache_hit ? 'cached' : `${q.latency_ms}ms`}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
