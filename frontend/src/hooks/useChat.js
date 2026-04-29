import { useState, useCallback, useRef } from 'react';
import { sendChat, streamChat } from '../lib/api';

function timeStr() {
  const d = new Date();
  return d.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [activeNode, setActiveNode] = useState(null);
  const [executionPath, setExecutionPath] = useState([]);
  const [lastMeta, setLastMeta] = useState(null);
  const [consoleLogs, setConsoleLogs] = useState([]);
  const [nodeTimes, setNodeTimes] = useState({});
  const abortRef = useRef(false);
  const nodeStartRef = useRef({});

  const send = useCallback(async (query, useStream = true) => {
    if (!query.trim() || isLoading) return;
    abortRef.current = false;

    const userMsg = { role: 'user', content: query, timestamp: Date.now() };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setActiveNode('router');
    setExecutionPath([]);
    setNodeTimes({});
    nodeStartRef.current = { router: Date.now() };
    setConsoleLogs((prev) => [...prev, { time: timeStr(), node: 'router', message: 'Routing query to specialized agents...' }]);

    if (useStream) {
      const assistantMsg = { role: 'assistant', content: '', timestamp: Date.now(), streaming: true };
      setMessages((prev) => [...prev, assistantMsg]);

      try {
        await streamChat(query, (event) => {
          if (abortRef.current) return;

          if (event.event === 'node_update') {
            const prevNode = event.execution_path?.slice(-2, -1)[0];
            if (prevNode && nodeStartRef.current[prevNode]) {
              const elapsed = Date.now() - nodeStartRef.current[prevNode];
              setNodeTimes((prev) => ({ ...prev, [prevNode]: elapsed }));
            }
            nodeStartRef.current[event.node] = Date.now();
            setActiveNode(event.node);
            setExecutionPath(event.execution_path || []);
            setConsoleLogs((prev) => [...prev, { time: timeStr(), node: event.node }]);
          }

          if (event.event === 'done') {
            setMessages((prev) => {
              const updated = [...prev];
              updated[updated.length - 1] = {
                role: 'assistant',
                content: event.data,
                timestamp: Date.now(),
                streaming: false,
                meta: {
                  intent: event.intent,
                  execution_path: event.execution_path,
                  latency_ms: event.latency_ms,
                  cache_hit: event.cache_hit,
                },
              };
              return updated;
            });
            setLastMeta({
              intent: event.intent,
              execution_path: event.execution_path,
              latency_ms: event.latency_ms,
              cache_hit: event.cache_hit,
            });
            setActiveNode(null);
            setConsoleLogs((prev) => [...prev, { time: timeStr(), node: 'system', message: 'Query completed successfully.' }]);
          }

          if (event.event === 'error') {
            setMessages((prev) => {
              const updated = [...prev];
              updated[updated.length - 1] = {
                role: 'assistant',
                content: `Error: ${event.data}`,
                timestamp: Date.now(),
                streaming: false,
                error: true,
              };
              return updated;
            });
            setActiveNode(null);
          }
        });
      } catch (err) {
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1] = {
            role: 'assistant',
            content: `Connection error: ${err.message}`,
            timestamp: Date.now(),
            streaming: false,
            error: true,
          };
          return updated;
        });
      }
    } else {
      try {
        const data = await sendChat(query);
        setMessages((prev) => [
          ...prev,
          {
            role: 'assistant',
            content: data.response,
            timestamp: Date.now(),
            meta: {
              intent: data.intent,
              execution_path: data.execution_path,
              token_usage: data.token_usage,
              latency_ms: data.latency_ms,
              cache_hit: data.cache_hit,
            },
          },
        ]);
        setExecutionPath(data.execution_path);
        setLastMeta(data);
        setActiveNode(null);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: `Error: ${err.message}`, timestamp: Date.now(), error: true },
        ]);
      }
    }

    setIsLoading(false);
  }, [isLoading]);

  const clear = useCallback(() => {
    abortRef.current = true;
    setMessages([]);
    setActiveNode(null);
    setExecutionPath([]);
    setLastMeta(null);
    setIsLoading(false);
  }, []);

  return { messages, isLoading, activeNode, executionPath, lastMeta, consoleLogs, nodeTimes, send, clear };
}
