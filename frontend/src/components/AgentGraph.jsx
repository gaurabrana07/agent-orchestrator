import { useEffect, useState, useRef } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  useNodesState,
  useEdgesState,
  useReactFlow,
  ReactFlowProvider,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { getGraphConfig } from '../lib/api';
import {
  GitBranch,
  Search,
  Code2,
  Brain,
  PenTool,
  ShieldCheck,
  Maximize2,
  Play,
} from 'lucide-react';

const NODE_ICONS = {
  router: GitBranch,
  researcher: Search,
  coder: Code2,
  analyst: Brain,
  writer: PenTool,
  reviewer: ShieldCheck,
};

const NODE_COLORS = {
  router: { bg: 'bg-violet-50', border: 'border-violet-300', icon: 'text-violet-600', activeBg: 'bg-violet-100', activeBorder: 'border-violet-500' },
  researcher: { bg: 'bg-emerald-50', border: 'border-emerald-300', icon: 'text-emerald-600', activeBg: 'bg-emerald-100', activeBorder: 'border-emerald-500' },
  coder: { bg: 'bg-blue-50', border: 'border-blue-300', icon: 'text-blue-600', activeBg: 'bg-blue-100', activeBorder: 'border-blue-500' },
  analyst: { bg: 'bg-amber-50', border: 'border-amber-300', icon: 'text-amber-600', activeBg: 'bg-amber-100', activeBorder: 'border-amber-500' },
  writer: { bg: 'bg-pink-50', border: 'border-pink-300', icon: 'text-pink-600', activeBg: 'bg-pink-100', activeBorder: 'border-pink-500' },
  reviewer: { bg: 'bg-purple-50', border: 'border-purple-300', icon: 'text-purple-600', activeBg: 'bg-purple-100', activeBorder: 'border-purple-500' },
};

const NODE_POSITIONS = {
  router:     { x: 300, y: 20 },
  researcher: { x: 50,   y: 180 },
  coder:      { x: 200, y: 180 },
  analyst:    { x: 400, y: 180 },
  writer:     { x: 550, y: 180 },
  reviewer:   { x: 300, y: 340 },
};

function AgentNode({ data }) {
  const Icon = NODE_ICONS[data.id] || GitBranch;
  const colors = NODE_COLORS[data.id] || NODE_COLORS.router;
  const isActive = data.status === 'active';
  const isCompleted = data.status === 'completed';

  return (
    <div
      className={`px-5 py-3 rounded-xl border-2 min-w-[100px] text-center transition-all duration-300 shadow-sm relative ${
        isActive
          ? `${colors.activeBg} ${colors.activeBorder} node-active shadow-md`
          : isCompleted
            ? `${colors.bg} ${colors.border}`
            : 'bg-white border-gray-200'
      }`}
    >
      <div className="flex items-center justify-center gap-2">
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${isActive || isCompleted ? colors.bg : 'bg-gray-100'}`}>
          <Icon className={`w-5 h-5 ${isActive || isCompleted ? colors.icon : 'text-gray-400'}`} />
        </div>
        <div className="text-left">
          <div className={`text-[13px] font-bold ${isActive ? 'text-gray-900' : isCompleted ? 'text-gray-800' : 'text-gray-600'}`}>
            {data.label}
          </div>
          <div className={`text-[11px] ${isActive ? 'text-gray-500' : 'text-gray-400'}`}>
            {data.latency || '--'}
          </div>
        </div>
      </div>
      {isCompleted && (
        <div className="absolute -top-1.5 -right-1.5 w-5 h-5 rounded-full bg-emerald-400 border-2 border-white flex items-center justify-center">
          <svg className="w-3 h-3 text-white" viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="2"><path d="M2 6l3 3 5-5"/></svg>
        </div>
      )}
    </div>
  );
}

const nodeTypes = { agentNode: AgentNode };

function GraphInner({ activeNode, executionPath, isLive, nodeTimes }) {
  const [graphConfig, setGraphConfig] = useState(null);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const { fitView } = useReactFlow();

  useEffect(() => {
    getGraphConfig().then(setGraphConfig).catch(console.error);
  }, []);

  useEffect(() => {
    if (!graphConfig) return;

    const completedNodes = new Set(executionPath || []);

    const flowNodes = graphConfig.nodes.map((n) => ({
      id: n.id,
      type: 'agentNode',
      position: NODE_POSITIONS[n.id] || { x: 0, y: 0 },
      data: {
        ...n,
        status: activeNode === n.id ? 'active' : completedNodes.has(n.id) ? 'completed' : 'idle',
        latency: nodeTimes?.[n.id] ? `${(nodeTimes[n.id] / 1000).toFixed(1)}s` : null,
      },
    }));

    const flowEdges = graphConfig.edges.map((e) => {
      const isTraversed = completedNodes.has(e.source) && completedNodes.has(e.target);
      const isAnimating = activeNode === e.source;
      return {
        id: e.id,
        source: e.source,
        target: e.target,
        animated: isAnimating,
        style: {
          stroke: isTraversed ? '#22c55e' : isAnimating ? '#7c3aed' : '#d1d5db',
          strokeWidth: isTraversed || isAnimating ? 2.5 : 1.5,
        },
      };
    });

    setNodes(flowNodes);
    setEdges(flowEdges);
  }, [graphConfig, activeNode, executionPath, nodeTimes, setNodes, setEdges]);

  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      onNodesChange={onNodesChange}
      onEdgesChange={onEdgesChange}
      nodeTypes={nodeTypes}
      fitView
      fitViewOptions={{ padding: 0.3 }}
      proOptions={{ hideAttribution: true }}
      nodesDraggable={false}
      nodesConnectable={false}
      elementsSelectable={false}
      minZoom={0.4}
      maxZoom={1.5}
    >
      <Background color="#e5e7eb" gap={24} size={1} />
    </ReactFlow>
  );
}

export default function AgentGraph({ activeNode, executionPath, isLive, nodeTimes }) {
  return (
    <div className="h-full flex flex-col">
      {/* Header bar */}
      <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200">
        <div className="flex items-center gap-3">
          <h3 className="text-[14px] font-bold text-gray-900 tracking-wide">EXECUTION GRAPH</h3>
          {isLive && (
            <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-[12px] font-semibold text-emerald-700">Live</span>
            </span>
          )}
        </div>
        <div className="flex items-center gap-1">
          <button className="px-3 py-1.5 rounded-md text-[12px] font-medium text-gray-500 hover:bg-gray-100 border border-gray-200 flex items-center gap-1.5 transition-colors">
            <Maximize2 className="w-3.5 h-3.5" /> Fit View
          </button>
          <button className="p-1.5 rounded-md text-gray-400 hover:bg-gray-100 border border-gray-200 transition-colors">
            <Maximize2 className="w-3.5 h-3.5" />
          </button>
          <button className="p-1.5 rounded-md text-gray-400 hover:bg-gray-100 border border-gray-200 transition-colors">
            <Play className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Graph */}
      <div className="flex-1 bg-[#fafbfc]">
        <ReactFlowProvider>
          <GraphInner activeNode={activeNode} executionPath={executionPath} isLive={isLive} nodeTimes={nodeTimes} />
        </ReactFlowProvider>
      </div>
    </div>
  );
}
