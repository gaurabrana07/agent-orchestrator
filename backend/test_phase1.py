"""Quick smoke test for Phase 1: graph compilation and import check."""

from app.agents.graph import agent_graph, get_graph_config
from app.agents.state import AgentState
from app.config import get_settings

print("=" * 50)
print("Phase 1 Smoke Test")
print("=" * 50)

# Test 1: Graph compiles
print("\n[1] Graph compilation: OK")

# Test 2: Graph config
config = get_graph_config()
print(f"[2] Nodes: {len(config['nodes'])} (expected 6)")
print(f"[3] Edges: {len(config['edges'])} (expected 12)")

for node in config["nodes"]:
    print(f"    - {node['id']}: {node['label']} ({node['type']}, {node['model']})")

# Test 3: Settings
settings = get_settings()
print(f"\n[4] Config loaded: host={settings.host}, port={settings.port}")
print(f"[5] Cache enabled: {settings.cache_enabled}")
print(f"[6] OpenAI key set: {bool(settings.openai_api_key and 'sk-' in settings.openai_api_key)}")
print(f"[7] Tavily key set: {bool(settings.tavily_api_key and 'tvly-' in settings.tavily_api_key)}")

# Test 4: Tools import
from app.agents.tools.web_search import web_search
from app.agents.tools.python_repl import python_repl
from app.agents.tools.calculator import calculator
print("\n[8] All tools imported: OK")

# Test 5: All nodes import
from app.agents.nodes.router import router_node
from app.agents.nodes.researcher import researcher_node
from app.agents.nodes.coder import coder_node
from app.agents.nodes.analyst import analyst_node
from app.agents.nodes.writer import writer_node
from app.agents.nodes.reviewer import reviewer_node
print("[9] All 6 nodes imported: OK")

# Test 6: API imports
from app.api.routes import router
from app.api.schemas import ChatRequest, ChatResponse
print("[10] API routes + schemas imported: OK")

print("\n" + "=" * 50)
print("Phase 1 PASSED — All components compile and import correctly")
print("=" * 50)
