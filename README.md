# AI engineering and FDE roadmap

Learn LangChain, LangGraph and the rest of the modern agent stack, and turn that into the skills a **forward deployed engineer (FDE)** needs: an engineer who builds production software inside a customer's real environment.

- **14 chapters** with explanations, sample code, scenarios, common mistakes and exercises
- **6 worked examples** of customer problems, from invoices to outages, with complete code
- **10 runnable labs** and a **tested capstone**, all free to run with no API key
- **Research with sources**, including how strong each source is

Library versions and market facts were checked on **28 December 2026**.

## Start here

You need Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m labs.lab01_first_call
pytest -q
```

If a newer library release breaks something, install the exact tested versions with `pip install -r requirements.lock` followed by `pip install -e . --no-deps`.

Then read [ROADMAP.md](ROADMAP.md) for the week-by-week plan, or [chapter 1](docs/01-what-is-an-fde.md) to find out whether the job suits you.

### Offline mode and live mode

By default the labs use a **scripted model**: a small Python function that plays the part of the LLM. This lets you learn the mechanics for free with the same result every time. It has no intelligence, so it teaches you nothing about how real models behave.

For that, copy `.env.example` to `.env`, set `MODEL` and the matching API key, and run the same commands. This costs money on your provider account. Do it from chapter 3 onwards.

The labs were tested in offline mode only. Expect live output to be worded differently, and sometimes to be wrong. Finding out when is the point of chapter 8.

## Chapters

| # | Chapter | Lab |
|---|---|---|
| 1 | [What an FDE does](docs/01-what-is-an-fde.md) | |
| 2 | [Engineering foundations](docs/02-foundations.md) | |
| 3 | [How LLMs behave](docs/03-llm-fundamentals.md) | `lab01_first_call` |
| 4 | [Agents and LangChain](docs/04-langchain.md) | `lab02_agent_loop`, `lab03_create_agent` |
| 5 | [Retrieval (RAG)](docs/05-rag.md) | `lab04_rag` |
| 6 | [LangGraph](docs/06-langgraph.md) | `lab05_langgraph_basics`, `lab06_human_approval`, `lab07_parallel_workers` |
| 7 | [MCP and enterprise integration](docs/07-mcp-and-integration.md) | `lab08_mcp_client` |
| 8 | [Evals and observability](docs/08-evals.md) | `lab09_evals` |
| 9 | [Security](docs/09-security.md) | `lab10_prompt_injection` |
| 10 | [Production](docs/10-production.md) | [capstone](capstone/README.md) |
| 11 | [Working with customers](docs/11-customer-work.md) | [templates](templates/) |
| 12 | [Portfolio and interviews](docs/12-portfolio-and-interviews.md) | |
| 13 | [Worked examples](docs/13-worked-examples.md) | [six programs](examples/) |
| 14 | [Reviewing AI pull requests](docs/14-reviewing-prs.md) | |

## Repo layout

```
ROADMAP.md     the plan, phase by phase, with checkpoints
docs/          the 14 chapters
labs/          runnable lessons: python -m labs.<name>
examples/      six customer scenarios: python -m examples.<name>
capstone/      a support agent with an API, approvals, evals and a Dockerfile
templates/     documents for customer work: discovery, scope, eval plan, runbook, handoff
research/      findings and source notes behind the roadmap
tests/         tests for the labs, examples, capstone and the code in the chapters
```

## License

[MIT](LICENSE). You may use, change and share this, including commercially, if you keep the license notice.
