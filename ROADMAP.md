# The roadmap

About **24 weeks at 10 hours a week**. The timing is a planning estimate, not a measured average. Move on when you pass the checkpoint, not when the weeks run out.

```mermaid
flowchart LR
  A[Phase 1<br/>Foundations<br/>weeks 1-4] --> B[Phase 2<br/>LLMs and agents<br/>weeks 5-8]
  B --> C[Phase 3<br/>RAG and LangGraph<br/>weeks 9-13]
  C --> D[Phase 4<br/>Evals, security, production<br/>weeks 14-18]
  D --> E[Phase 5<br/>Customer work<br/>weeks 19-21]
  E --> F[Phase 6<br/>Portfolio and interviews<br/>weeks 22-24]
```

## Find your starting point

| You are | Start at | Spend extra time on |
|---|---|---|
| New to programming | Phase 1, and allow 6 to 12 months for it | Python, SQL, shipping small apps |
| A web or JavaScript developer | Phase 1, skimming what you know | Python, SQL, data work |
| A backend engineer | Phase 2 | Evals, customer work |
| A data scientist or ML engineer | Phase 1, chapter 2 only | APIs, deployment, authentication |
| A consultant or solutions engineer | Phase 1 | Production code, testing |

JavaScript experience counts. In an October 2026 analysis of 260 FDE roles, Python appeared in 67% of engineering postings and TypeScript or JavaScript in 54% ([source](https://ghanemzadeh.com/forward-deployed-engineer-job-market/)). LangChain and LangGraph also have TypeScript versions. Do the labs in Python first because more postings ask for it.

---

## Phase 1: Foundations (weeks 1-4)

**Read:** chapters [1](docs/01-what-is-an-fde.md) and [2](docs/02-foundations.md).

| Week | Learn | Build |
|---|---|---|
| 1 | What the job is. Python types, errors, `pytest` | A command-line tool that cleans a messy CSV, with tests |
| 2 | HTTP, REST, authentication, FastAPI | An API over the cleaned data |
| 3 | SQL: joins, aggregates, window functions, indexes | Ten questions about the data, answered in SQL |
| 4 | Docker, Git, CI, one cloud provider | The API deployed, with tests on every push |

**Checkpoint.** A stranger can call your deployed API. A bad request returns a clear error instead of a stack trace. You can explain every line.

## Phase 2: LLMs and agents (weeks 5-8)

**Read:** chapters [3](docs/03-llm-fundamentals.md) and [4](docs/04-langchain.md).

| Week | Learn | Build |
|---|---|---|
| 5 | Tokens, context, cost, structured output | Lab 1, then an extractor for your own emails or invoices |
| 6 | Tool calling and the agent loop, by hand | Lab 2, then add a second tool |
| 7 | `create_agent` and middleware | Lab 3, then add retries and a spending limit |
| 8 | Prompt design, model choice | The same task on two models, compared on 20 inputs |

**Checkpoint.** You can write the agent loop from memory on a blank page, and say what happens when a tool fails.

## Phase 3: RAG and LangGraph (weeks 9-13)

**Read:** chapters [5](docs/05-rag.md), [6](docs/06-langgraph.md) and [7](docs/07-mcp-and-integration.md).

| Week | Learn | Build |
|---|---|---|
| 9 | Chunking, embeddings, keyword search | Lab 4 on your own documents, with 30 test questions |
| 10 | Hybrid search, reranking, citations | A table showing what each addition gained |
| 11 | State, nodes, edges, reducers, checkpoints | Lab 5, then your own loop |
| 12 | Interrupts, durability, parallel work | Labs 6 and 7 |
| 13 | MCP, connecting to real systems | Lab 8, then a server for an API you use |

**Also work through:** [worked examples](docs/13-worked-examples.md) 3 and 6.

**Checkpoint.** Kill your process while a graph waits for approval. Restart it, approve, and show that the action happened exactly once.

## Phase 4: Evals, security, production (weeks 14-18)

**Read:** chapters [8](docs/08-evals.md), [9](docs/09-security.md) and [10](docs/10-production.md).

| Week | Learn | Build |
|---|---|---|
| 14 | Error analysis, test sets, graders | Read 50 outputs of your own app and sort the failures |
| 15 | LLM judges, CI gates | Lab 9, then measure a judge against your own labels |
| 16 | Prompt injection, least privilege | Lab 10, then attack your own agent |
| 17-18 | Deployment, tracing, cost, rollout | The [capstone](capstone/README.md) and its exercises |

**Also work through:** [worked examples](docs/13-worked-examples.md) 1, 2 and 5, and [reviewing AI pull requests](docs/14-reviewing-prs.md). From here on, open a pull request for every change to your own project and use the checklist.

**Checkpoint.** A colleague can break your prompt in a pull request and CI stops it. You can say which failure categories your evals do not cover.

This phase separates you from other candidates. Many people can build a demo. Evals appeared in 48% of the postings in the analysis above.

## Phase 5: Customer work (weeks 19-21)

**Read:** chapter [11](docs/11-customer-work.md).

| Week | Learn | Build |
|---|---|---|
| 19 | Discovery | Watch a real person do repetitive work for two hours. Fill in the [discovery notes](templates/discovery.md) |
| 20 | Scoping and success measures | A one-page [scope](templates/scope.md) they agree to |
| 21 | Rollout and handoff | A working version they use without you in the room |

Find a real user: a local shop, a clinic, a charity, or a team at your current job. Get permission before you touch their data.

**Also work through:** [worked example 4](docs/13-worked-examples.md#example-4-deciding-what-to-automate).

**Checkpoint.** Someone who is not your friend used it twice without being asked.

## Phase 6: Portfolio and interviews (weeks 22-24)

**Read:** chapter [12](docs/12-portfolio-and-interviews.md).

| Week | Do |
|---|---|
| 22 | Write up the phase 5 project: problem, decisions, numbers, what failed |
| 23 | Six timed decomposition cases, spoken aloud |
| 24 | Two mock build interviews. Apply, starting with roles that fit your experience |

**Checkpoint.** You can explain your project to an engineer in five minutes and to a finance director in two.

---

## Realistic expectations

- **Experience matters.** In an older sample of about 1,000 postings, 60% asked for 3 to 5 years and 12% for 0 to 2 ([source](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/)). This roadmap builds skills. It does not replace that experience.
- **Early-career routes exist.** Palantir and Scale AI have advertised new-graduate FDE roles. AI engineer, solutions engineer and backend roles at companies with enterprise customers are also good first steps.
- **Tools change.** Several widely taught LangChain imports no longer work ([list](docs/04-langchain.md#outdated-code-you-will-meet)). The loop, state, evals and customer skills last longer than any API.
