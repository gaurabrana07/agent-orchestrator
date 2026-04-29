import { useEffect, useState } from 'react';
import { Heart } from 'lucide-react';
import { getMetrics } from '../lib/api';

export default function SystemHealth() {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    const load = () => getMetrics().then(setMetrics).catch(() => {});
    load();
    const interval = setInterval(load, 5000);
    return () => clearInterval(interval);
  }, []);

  const stats = [
    { label: 'Active Agents', value: '6 / 6' },
    { label: 'Queue', value: '0' },
    { label: 'Avg. Latency', value: metrics?.avg_latency_ms?.overall ? `${(metrics.avg_latency_ms.overall / 1000).toFixed(2)}s` : '0.00s' },
    { label: 'Cache Hit Rate', value: `${((metrics?.cache_hit_rate || 0) * 100).toFixed(0)}%` },
    { label: 'Tokens Saved', value: metrics?.total_tokens?.tokens_saved_by_cache ? `${(metrics.total_tokens.tokens_saved_by_cache / 1000).toFixed(1)}K` : '0' },
  ];

  return (
    <div className="px-5 py-4">
      <h3 className="text-[12px] font-bold text-gray-500 uppercase tracking-wider mb-4">System Health</h3>

      <div className="flex items-center gap-3 mb-5">
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-50 border border-emerald-200">
          <Heart className="w-3.5 h-3.5 text-emerald-500" />
          <span className="text-[12px] font-semibold text-emerald-700">Healthy</span>
        </div>
        <svg className="w-20 h-6 text-emerald-400" viewBox="0 0 64 20">
          <polyline
            points="0,14 8,12 16,8 20,14 24,4 28,10 32,6 40,12 48,10 56,8 64,10"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
          />
        </svg>
      </div>

      <div className="space-y-3">
        {stats.map((stat) => (
          <div key={stat.label} className="flex items-center justify-between">
            <span className="text-[13px] text-gray-500">{stat.label}</span>
            <span className="text-[13px] font-bold text-gray-800">{stat.value}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
