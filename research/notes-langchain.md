# LangChain / LangGraph / MCP stack, state as of 2026-12-28

**Evidence labels.** [R] = read directly (page or raw source). [S] = search snippet/summary only, treat as weaker. [T] = tested by running the packages locally on 2026-12-28 (Python 3.13, fake models, no API keys).
docs.langchain.com, modelcontextprotocol.io, academy.langchain.com, www.langchain.com and octomind.dev were blocked by the session network. Docs and spec were read from their official GitHub source files (raw.githubusercontent.com); those URLs are cited. GitHub Releases pages were not readable (API gated), so version history comes from the docs changelog, which lists notable releases only.

Shorthand base for docs source: `https://raw.githubusercontent.com/langchain-ai/docs/main/src/` (public page = `https://docs.langchain.com/` + path, with `/oss/python/...`).

## What changed in LangChain 1.x, and what is deprecated or new?

### Takeaway
Teach `langchain.agents.create_agent` + middleware, `content_blocks`, and `stream(..., version="v2")`. Do not teach `create_react_agent`, `AgentExecutor`, `LLMChain`, `langchain-mcp-adapters`, or `stream_events(version="v3")` (introduced May 2026, already deprecated).

### Cited Findings
**Versions (PyPI latest, upload date)** [R]
- langchain 1.7.1 (2026-12-21, Python >=3.11) — [PyPI](https://pypi.org/project/langchain/); langchain-core 1.9.7 (12-26) — [PyPI](https://pypi.org/project/langchain-core/); langgraph 1.3.6 (12-22, >=3.11) — [PyPI](https://pypi.org/project/langgraph/); langchain-classic 1.1.0 (11-23) — [PyPI](https://pypi.org/project/langchain-classic/); deepagents 0.7.58 requires langchain>=1.7.1, langgraph>=1.3.6, Python >=3.11 — [PyPI](https://pypi.org/project/deepagents/)
- Python 3.11+ is the practical floor: langchain 1.5 / core 1.8 / langgraph 1.3 dropped 3.10 — [changelog source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/changelog.mdx) [R]

**1.0 core changes** [R]
- `langchain` namespace reduced to agents, messages, tools, chat models, embeddings; legacy chains, retrievers, indexes, hub moved to `langchain-classic` — [migration guide source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/migrate/langchain-v1.mdx)
- `create_react_agent` -> `create_agent`; `prompt=` -> `system_prompt=`; pre/post model hooks -> middleware; state schema must be TypedDict (no Pydantic/dataclass); no pre-bound models; prompted structured output removed, use `ToolStrategy`/`ProviderStrategy`; `.text()` -> `.text` property — [same guide](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/migrate/langchain-v1.mdx)
- Standard `content_blocks` on messages, provider-neutral — [v1 release notes source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/langchain-v1.mdx)
- LangGraph v1 deprecations: `create_react_agent`, `AgentState*` from langgraph.prebuilt, `HumanInterrupt*`, `ActionRequest`, `ValidationNode`, `MessageGraph`. StateGraph, checkpointers, `interrupt()`, `Command`, `Send` unchanged. `langgraph-supervisor` has a migration guide to the subagents pattern — [LangGraph v1 migration source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/migrate/langgraph-v1.mdx)

**Deprecation behaviour actually observed** [T] (packages: [langchain](https://pypi.org/project/langchain/), [langgraph](https://pypi.org/project/langgraph/), [langchain-classic](https://pypi.org/project/langchain-classic/))
| Old code | Result on langchain 1.7.1 / langgraph 1.3.6 |
|---|---|
| `from langchain.chains import LLMChain` | ModuleNotFoundError |
| `from langchain.agents import AgentExecutor` / `initialize_agent` | ImportError |
| `from langchain_classic.agents import AgentExecutor` | imports |
| `langchain_classic.chains.LLMChain(...)` | works, warns: deprecated since 0.1.17, removal in 2.0.0, use `prompt \| llm` |
| `langgraph.prebuilt.create_react_agent` | works, warns: use `langchain.agents.create_agent`, removal in V2.0 |

**New by langchain version** (all from the [changelog source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/changelog.mdx)) [R]
- 1.1 (2025-11-25): model `.profile`, `SystemMessage` as system_prompt, model-retry and content-moderation middleware
- 1.2 (2025-12-15): tool `extras` for provider-specific params; strict `response_format`
- 1.3 (2026-05-12): `stream_events(version="v3")` support (now deprecated)
- 1.4 (2026-09-01): `langchain.mcp` (beta) replaces `langchain-mcp-adapters`
- 1.4.6 (2026-10-14): `HumanInTheLoopMiddleware(interrupt_mode="per_call")`; docs recommend it for new agents and plan it as default in the next major. Batched is still the default.
- 1.5 (2026-11-11): decision models; beta `ModelRouterMiddleware`, `AutoModeMiddleware`; standard `refusal` blocks
- 1.6 (2026-12-10): beta `ToolSearchMiddleware`; `ModelFallbackMiddleware(fallback_on=...)`; five-minute MCP request timeout, with tool timeouts returned as error ToolMessages
- 1.7 (2026-12-15): `PIIMiddleware(apply_to_output=True)` redacts before streaming, so tokens no longer stream; traces still see the raw reply. `transformers=` deprecated (removed in 2.0)

**New by langgraph version** (same [changelog source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/changelog.mdx)) [R]
- 1.1 (2026-03-10): `version="v2"`: `stream()` gives typed `StreamPart` dicts (`type`, `ns`, `data`); `invoke()` gives `GraphOutput` (`.value`, `.interrupts`), Pydantic/dataclass coercion. Opt-in.
- 1.2 (2026-05-12): per-node `timeout=` (async nodes only), `error_handler=`, graceful shutdown via `RunControl.request_drain()`, `DeltaChannel` (beta)
- 1.3 (2026-12-08): Python 3.11+; stable ids for id-less input messages. Little else, so a maintenance-type release.

**Streaming: which API to teach** [R]
- Graph/agent event streaming (`stream_events`/`astream_events` with `version="v3"`) is deprecated and will be removed; use `stream()`/`astream()` with stream modes and `version="v2"`. v3 called directly on a chat model is not deprecated. — [event streaming migration source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/migrate/event-streaming.mdx)
- `invoke` still defaults to `version="v1"`, so pass v2 explicitly [T] — [PyPI langgraph](https://pypi.org/project/langgraph/)

**Durability, caching, interrupts** [R]
- `durability="exit" | "async" | "sync"`, least to most durable — [checkpointers source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langgraph/checkpointers.mdx). The old durable-execution page now redirects to persistence — [docs.json](https://raw.githubusercontent.com/langchain-ai/docs/main/src/docs.json)
- Node caching: pass `cache=` at compile (`InMemoryCache`, `SqliteCache`) and `CachePolicy` on the node — [graph-api-nodes source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langgraph/graph-api-nodes.mdx)
- Interrupt rules: no try/except around `interrupt`, do not reorder interrupts in a node, side effects before `interrupt` must be idempotent; response schemas now supported — [interrupts source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langgraph/interrupts.mdx)
- [T] Per-call HITL round trip works: `agent.invoke(Command(resume={interrupt_id: {"type": "approve"}}), config, version="v2")`

**Support policy** [R]
- LangChain 1.0 and LangGraph 1.0 are LTS: active until 2.0, then at least 1 year maintenance. Deep Agents is pre-1.0; minor versions may break. — [release policy source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/release-policy.mdx)
- LangChain 0.3 and LangGraph 0.4 are in maintenance only until December 2026, i.e. ending now — [release policy source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/release-policy.mdx)
- deepagents 0.7 (2026-07-24): `TodoListMiddleware` no longer included by default; backend factories removed; vendor claims 65% fewer input tokens on a default turn (5,395 to 1,895) — [changelog source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/changelog.mdx)

### Inferences
- "No breaking changes in 1.x" needs a caveat: Python 3.10 was dropped in minors, core 1.7 changed event-stream payloads, and `InternalCallTransformer` is due for removal in 1.8.0. Repo should pin with a lockfile.
- Tutorials showing `write_todos` as default Deep Agents behaviour are out of date.

### Gaps
- Per-patch GitHub release notes not read. Nothing newer than 1.7.0 / 1.3.0 is described in the docs changelog.

## LangChain vs LangGraph vs Deep Agents, and what is LangSmith Deployment called now?

### Takeaway
Docs frame them as framework (LangChain), runtime (LangGraph) and harness (Deep Agents). The hosting product is now mostly called "LangSmith Agent Server"; "LangGraph Platform" is retired as a docs name.

### Cited Findings
- LangChain: get started quickly, standard abstractions, straightforward agents without complex orchestration. LangGraph: low-level control, durable long-running state, mixed deterministic and agentic steps. Deep Agents: long-running, complex multi-step tasks with built-in filesystem, subagents, context engineering. — [products page source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/concepts/products.mdx) [R]
- You do not need LangGraph knowledge to use LangChain, which is built on it — [same](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/concepts/products.mdx) [R]; LangGraph does not require LangChain — [LangGraph overview source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langgraph/overview.mdx) [R]
- Hosting: agents deploy to "LangSmith Agent Server" on Cloud (Plus plan or above), Hybrid/BYOC, self-hosted (Enterprise) or standalone; `langgraph deploy` is the CLI route; it also hosts Google ADK, Claude Agent SDK, CrewAI and others — [deploy overview source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/langsmith/deploy-overview.mdx) [R]
- `/langgraph-platform/*` URLs redirect to `/langsmith/*` — [docs.json](https://raw.githubusercontent.com/langchain-ai/docs/main/src/docs.json) [R]. "LangSmith Deployment" still appears in places (deepagents 0.5 changelog, billing anchor) — [changelog source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/releases/changelog.mdx) [R]
- LangGraph Studio is now "LangSmith Studio"; works with local Agent Server or deployments — [studio source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/langsmith/studio.mdx) [R]
- Newer names: LangSmith Managed Agents (hosted Deep Agents) — [products page source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/concepts/products.mdx); LangSmith Fleet (no-code) — [fleet source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/langsmith/fleet/index.mdx); LangSmith Engine (finds issues in traces, proposes fixes) — [LangGraph overview source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langgraph/overview.mdx) [R]

### Inferences
- Suggested wording for the repo: "LangSmith Agent Server hosting (previously LangSmith Deployment, before that LangGraph Platform)".
- Learning order: plain SDK loop, then `create_agent`, then StateGraph, then Deep Agents.

### Gaps
- No dated announcement of the "Deployment" to "Agent Server" wording change was found. Prices not checked.

## MCP: 2.x Python SDK, latest spec, adapters

### Takeaway
Latest spec is 2026-07-28 and is stateless. `mcp` 2.x renames `FastMCP` to `MCPServer`. `langchain-mcp-adapters` is unmaintained and cannot be installed with `mcp` 2.x; use `langchain[mcp]`.

### Cited Findings
**Install conflict (important for the repo)**
- `langchain-mcp-adapters` 0.3.2 (last upload 2026-08-06) requires `mcp<2.0.0` — [PyPI](https://pypi.org/project/langchain-mcp-adapters/) [R]; pip returns ResolutionImpossible with `mcp==2.4.1` [T]
- Its README: "This repository is no longer actively maintained", pointing to `langchain.mcp` — [README](https://raw.githubusercontent.com/langchain-ai/langchain-mcp-adapters/main/README.md) [R]
- `langchain[mcp]` 1.7.1 pulls fastmcp 4.2.11 and installs with mcp 2.4.1 [T] — [PyPI langchain](https://pypi.org/project/langchain/)

**`langchain.mcp`** [R] — [migration source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/python/migrate/langchain-mcp-adapters.mdx)
- `MultiServerMCPClient(...).get_tools()` -> `async with MCPAdapter(target) as adapter: tools = await adapter.list_tools()`
- Target: URL, script `Path`, in-process server, `{"mcpServers": {...}}` or `fastmcp.Client`. Transport is inferred, no `transport` key.
- Elicitation arrives as a LangGraph interrupt. Prompts and resources not supported by the adapter. Beta: import raises `LangChainBetaWarning`.
- [T] Working pair:
```python
# srv.py
from mcp.server import MCPServer
s = MCPServer("Math")
@s.tool()
def add(a: int, b: int) -> int:
    "Add"
    return a + b
if __name__ == "__main__": s.run()
# client
from pathlib import Path
from langchain.mcp import MCPAdapter
async with MCPAdapter(Path("srv.py")) as ad:
    tools = await ad.list_tools()
```

**Python SDK v2** [R] — [migration guide](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/docs/migration.md)
- `mcp.server.fastmcp.FastMCP` -> `mcp.server.MCPServer`; old import raises ModuleNotFoundError. The separate `fastmcp` package (PrefectHQ) is a different project and still uses that name — [fastmcp PyPI](https://pypi.org/project/fastmcp/)
- camelCase fields -> snake_case (`inputSchema` -> `input_schema`); `McpError` -> `MCPError`; `streamablehttp_client` removed; `httpx` -> `httpx2`; host/port move from constructor to `run()`; sync handlers run on worker threads; high-level `Client` with `mode="auto"`
- v1.x still gets critical bug fixes and security patches; pin `mcp<2` until migrated. v2 needs Python 3.11+ — [README](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md)

**Spec 2026-07-28 vs 2025-11-25** [R] — [spec changelog](https://raw.githubusercontent.com/modelcontextprotocol/modelcontextprotocol/main/docs/specification/2026-07-28/changelog.mdx)
- Sessions, `Mcp-Session-Id` and the `initialize` handshake removed; version and capabilities travel in `_meta` on every request; servers must implement `server/discover`
- Server-initiated requests replaced by multi round-trip results (`InputRequiredResult`); `resultType` required; tasks moved to an extension; SSE resumability removed
- Deprecated: Roots, Sampling, Logging; HTTP+SSE transport; OAuth Dynamic Client Registration (prefer Client ID Metadata Documents). Minimum twelve-month deprecation window.

### Inferences
- Any lesson describing "MCP begins with an initialize handshake" or "sampling is a core feature" needs a version note.
- Production servers should expect older clients for a while; v2 SDK servers support earlier protocol versions per its README.

### Gaps
- Client adoption of 2026-07-28 (which hosts support it) not researched.

## Best official free learning resources

### Takeaway
Start with Academy's LangChain and LangGraph introductions plus their GitHub notebooks; course content is free, the certification exam is paid.

### Cited Findings
- [LangChain Academy](https://academy.langchain.com/): FAQ says course content is free; the LangChain Certified Agent Engineer exam is the paid item [S]
- [Introduction to LangGraph - Python](https://academy.langchain.com/courses/intro-to-langgraph) [S]; notebooks: modules 0-6, Python 3.11-3.13 — [langchain-academy repo](https://github.com/langchain-ai/langchain-academy) ([README read](https://raw.githubusercontent.com/langchain-ai/langchain-academy/main/README.md)) [R]. A third-party listing says about 6 hours and 55 lessons — [learnbysource](https://learnbysource.com/courses/langchain-academy-intro-to-langgraph) [S]
- [Introduction to Deep Agents](https://academy.langchain.com/courses/foundation-introduction-to-deepagents): free, 45 lessons [S]
- [Project: Deep Research with LangGraph](https://academy.langchain.com/courses/deep-research-with-langgraph): free, 27 lessons [S]
- Quickstart: LangChain Essentials - Python (`create_agent`, messages, tools, MCP, streaming, structured output), Quickstart: LangSmith Essentials, Building Reliable Agents: listed in the [catalog](https://academy.langchain.com/collections) [S]; LangSmith Essentials code — [repo](https://github.com/langchain-ai/lca-langsmith-essentials) [S]
- Docs: [LangChain overview](https://docs.langchain.com/oss/python/langchain/overview), [workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents), [thinking in the Graph API](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api), [agentic RAG](https://docs.langchain.com/oss/python/langgraph/agentic-rag), [SQL agent](https://docs.langchain.com/oss/python/langchain/sql-agent). Paths confirmed in [docs.json](https://raw.githubusercontent.com/langchain-ai/docs/main/src/docs.json) [R]; pages not opened
- Docs MCP server for coding assistants: `https://docs.langchain.com/mcp`, public, no key — [MCP page source](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/langchain/mcp/index.mdx) [R]
- MCP: [Python SDK docs](https://py.sdk.modelcontextprotocol.io/) linked from its [README](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md) [R]
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) [R]

### Gaps
- Academy could not be opened; an "Ambient Agents" course could not be confirmed. Check titles before publishing links.

## Criticism, alternatives, and when not to use a framework

### Takeaway
The durable criticism is that abstraction hides prompts and makes debugging and change harder. Start with a plain SDK; adopt LangGraph when you need persistence, resumability or human approval, and LangChain when you need provider neutrality and ready-made middleware.

### Cited Findings
**Criticism**
- Anthropic: "we recommend finding the simplest solution possible, and only increasing complexity when needed." Frameworks can add layers that obscure prompts and responses; start with LLM APIs directly, and understand the code underneath if you use one. Page now notes that much of the tooling landscape described has changed since December 2024. — [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) [R, via page extraction]
- Octomind dropped LangChain: rigid high-level abstractions made maintenance hard as requirements evolved, and limited sub-agent designs — [Octomind](https://octomind.dev/blog/why-we-no-longer-use-langchain-for-building-our-ai-agents) [S]. From memory this is a 2024 post about pre-1.0 LangChain; date not verified here.
- Other first-person accounts: hidden errors and upgrade churn — [dev.to](https://dev.to/leo_han_02060526/why-we-dropped-langchain-5532), [TDS](https://towardsdatascience.com/why-ai-engineers-are-moving-beyond-langchain-to-native-agent-architectures/) [S]. No controlled comparison found; ignore percentages in such titles.
- LangChain's reply (Harrison Chase, reported Feb 2026): frameworks stay relevant because agents are systems around models — [post](https://www.langchain.com/blog/on-agent-frameworks-and-agent-observability) [S]. Vendor interest applies.

**Alternatives** (PyPI latest on 2026-12-28; self-descriptions from READMEs) [R]
| Tool | Version | Notes |
|---|---|---|
| OpenAI Agents SDK | [0.30.0](https://pypi.org/project/openai-agents/) | Lightweight, provider-agnostic; handoffs, guardrails, sessions, HITL, tracing — [README](https://raw.githubusercontent.com/openai/openai-agents-python/main/README.md) |
| Claude Agent SDK | [0.2.205](https://pypi.org/project/claude-agent-sdk/) | Bundles Claude Code CLI — [README](https://raw.githubusercontent.com/anthropics/claude-agent-sdk-python/main/README.md); Claude-only per [LangChain's comparison](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/deepagents/comparison.mdx) (competitor page, drafted Apr 2026) |
| Pydantic AI | [2.85.0](https://pypi.org/project/pydantic-ai/) | Typed agent loop, evals, graph, harness — [README](https://raw.githubusercontent.com/pydantic/pydantic-ai/main/README.md) |
| LlamaIndex | [0.14.26](https://pypi.org/project/llama-index/) | README says primary focus has shifted to LlamaParse (documents); OSS framework remains available — [README](https://raw.githubusercontent.com/run-llama/llama_index/main/README.md) |
| Google ADK | [2.17.1](https://pypi.org/project/google-adk/) | 2.0 has a graph workflow runtime; optimised for Gemini, model-agnostic — [README](https://raw.githubusercontent.com/google/adk-python/main/README.md) |
| CrewAI | [1.15.56](https://pypi.org/project/crewai/) | Crews (autonomous roles) + Flows (event-driven control) — [README](https://raw.githubusercontent.com/crewAIInc/crewAI/main/README.md) |

### Inferences
Judgement, built from the sources above:
- **Skip a framework** for: a single call or fixed 2-3 step chain; one provider; a workflow with no pause/resume need; a team that cannot yet explain the raw tool loop.
- **Use LangChain** when you will swap providers or want retries, fallback, PII and HITL middleware off the shelf.
- **Use LangGraph** when runs must survive crashes, wait for people, or mix fixed and agentic steps. Temporal or Inngest are the non-LLM-specific options named in LangChain's own [products page](https://raw.githubusercontent.com/langchain-ai/docs/main/src/oss/concepts/products.mdx).
- For an FDE: customer stack and constraints decide more than framework preference, so learn the raw loop first.

### Gaps
- No independent benchmark of framework overhead or reliability found. Octomind and Chase posts were not opened.
