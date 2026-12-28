# Research behind the roadmap

Checked on 28 December 2026. This page has the conclusions and how far to trust them. The full notes, with a link for each claim, are in the three files below.

- [The FDE role and job market](notes-fde-role.md)
- [LangChain, LangGraph and MCP today](notes-langchain.md)
- [Case studies, evals and security](notes-case-studies.md)

## How it was checked

| Label in the notes | Meaning |
|---|---|
| Read, [R] | The page or its official source file was opened |
| Tested, [T] | Run with the real packages |
| Snippet, [S] | Seen only through a search engine's extract |
| Vendor | Reported by a company with an interest in the result |

**The main limit:** the research environment could not open most websites. Everything about the FDE role and job market, and most case studies, comes from **search extracts**. Four Anthropic engineering posts, the LangChain and MCP docs sources, package data and OWASP's repository were read directly. Open the link before you quote anything or rely on a number.

## Conclusions

| Finding | Confidence | Why |
|---|---|---|
| FDE postings grew very fast in 2026 | High on direction, low on the exact figure | Several datasets agree, but they start from small bases and count postings, not hires |
| Python, agents and evals are core skills | Medium to high | Two published analyses of postings, and 21 postings point the same way |
| US median advertised pay is above $188,000 | Medium | Lightcast data, seen through a search extract of Fortune |
| Most roles want about 3 to 5 years' experience | Medium | Two samples agree, one of them older |
| `create_agent` and LangGraph 1.x are the current approach | High | Read in the docs and tested |
| `langchain-mcp-adapters` should not be used in new work | High | Its README says it is unmaintained, and the install conflict was tested |
| Hybrid search plus reranking is a sensible default | Medium | Good vendor results, with counter-examples |
| Several agents help parallel reading more than connected writing | Medium | Anthropic and Cognition largely agree. The key figure is from an internal test |
| Prompt injection cannot be fully prevented by prompts | High | Repeated real incidents |

## Left out on purpose

- **"95% of AI pilots fail".** The method is disputed. See [chapter 11](../docs/11-customer-work.md#handling-statistics).
- **"Salesforce will hire 1,000 FDEs".** Found only on an aggregator site.
- **FDE burnout rates.** Often claimed, but no study was found.
- **Framework benchmarks.** No independent one was found.

## Keeping this current

Check twice a year: the [LangChain changelog](https://docs.langchain.com/oss/python/releases/changelog), the [MCP specification](https://modelcontextprotocol.io/), the [OWASP GenAI project](https://genai.owasp.org/), and five live job postings. Then update the versions, run the tests and change the dates.
