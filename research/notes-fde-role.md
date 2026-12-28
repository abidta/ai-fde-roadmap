# Forward Deployed Engineer (FDE): role and job market, as of 2026-12-28

**READ THIS FIRST - provenance.** No page was opened directly. The session's network settings blocked WebFetch (tried: newsletter.pragmaticengineer.com, fortune.com, reveliolabs.com, blog.palantir.com) and shell access to Greenhouse/Ashby/Lever APIs. EVERY finding below is therefore **[snippet]**: it comes from search-engine extracts/summaries of the linked page. Wording may be paraphrase; do not present it as a verified direct quote. No posting was confirmed still open, and several are up to ~1 year old. FT, WSJ, NYT, Business Insider and Reddit are also closed to the search tool; their numbers are second-hand.

Source tags: **P** = primary (employer/own data); **R** = reputable secondary; **A** = independent analysis of postings, method not audited; **S** = SEO/vendor/interview-prep with something to sell; **C** = anonymous candidate/forum anecdote.

## 1. Origin, definition and adoption

### Takeaway
Palantir created the role around 2011 as "Delta" engineers embedded with customers. AI labs, clouds and SaaS vendors have adopted the title. The core definition is an engineer who ships production code inside a customer's problem and feeds lessons back to the product; whether that feedback really happens is the main dispute.

### Cited Findings
**Palantir**
- a16z: in 2011 Palantir retitled its solutions and integration engineers "forward-deployed engineers" and called them "Deltas," like Delta Force [R] - [a16z, Forward-deployed Job Titles](https://a16z.com/forward-deployed-job-titles/)
- Conflict on the name: Scaler, citing Palantir's own "Dev versus Delta" post, says Business Development teams were named after NATO phonetic letters [S] - [Scaler](https://www.scaler.com/topics/palantir-dev-vs-delta-how-palantir-splits-product-engineers-and-fde/). Treat the etymology as unsettled.
- Until 2016 Palantir had more FDEs than software engineers [R] - [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)
- Dev = "one capability, many customers"; Delta = "one customer, many capabilities" (attributed to Palantir's post, seen only second-hand) [S] - [Scaler](https://www.scaler.com/topics/palantir-dev-vs-delta-how-palantir-splits-product-engineers-and-fde/)
- Delta/FDSE owns the technical build; Echo/Deployment Strategist owns much of the organizational navigation [S] - [Oxagile](https://www.oxagile.com/article/forward-deployed-palantir-style/). The line is said to blur heavily [S] - [ResumeAdapter](https://www.resumeadapter.com/companies/palantir/forward-deployed-engineer)

**Definitions from employers**
- OpenAI: FDEs work with the customer's team to understand key workflows, connect data and systems, and build and evaluate solutions before going live. They are for cases where the path to production is unclear; if existing capabilities solve it, an FDE usually is not needed. Engagements start from a measurable operational goal and end by enabling the customer's team to own the system [P] - [OpenAI FDE page](https://openai.com/business/forward-deployed-engineering/)
- OpenAI postings: FDE sits between Product, Engineering, Research and go-to-market; success = production adoption plus eval-driven feedback to roadmaps [P] - [OpenAI FDE SF](https://openai.com/careers/forward-deployed-engineer-(fde)-sf-san-francisco/)
- SVPG: embedding with customers to uncover problems and deliver outcomes, as a way to accelerate product discovery [R] - [SVPG](https://www.svpg.com/forward-deployed-engineers/)

**Adoption**
- OpenAI's FDE team began with two people and had 10+ when Pragmatic Engineer wrote (2025); Ramp had ~15 FDEs in pods, 6 of them former founders [R] - [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)
- May 2026: OpenAI launched "The Deployment Company"/DeployCo, acquiring Tomoro (~150 FDEs and deployment specialists) [P] - [OpenAI](https://openai.com/index/openai-launches-the-deployment-company/). Reported $4B raised from 19 investors at a $10B valuation [R] - [TechCrunch and related coverage](https://techcrunch.com/2026/05/04/anthropic-and-openai-are-both-launching-joint-ventures-for-enterprise-ai-services/)
- May 2026: Anthropic announced a services JV with Blackstone, Hellman & Friedman and Goldman Sachs, reportedly valued at $1.5B, aimed at mid-sized companies [R] - [TechCrunch](https://techcrunch.com/2026/05/04/anthropic-and-openai-are-both-launching-joint-ventures-for-enterprise-ai-services/)
- Pragmatic Engineer reads this as new OpenAI/Anthropic FDEs being hired into a standalone company, while Google hires directly [R] - [The Pulse](https://newsletter.pragmaticengineer.com/p/the-pulse-forward-deployed-engineering-887). But Anthropic also had FDE listings on its own board (section 2), so do not state this as absolute.
- IBM Consulting markets "forward deployed units" [P, marketing] - [IBM](https://www.ibm.com/think/perspectives/forward-deployed-units-ibm-consulting-field-model-scaling-ai-transformation)

### Inferences
- "FDE" is a title, not a standard. Readers should judge a posting by coding share, who owns production, and whether there is a route back into the product.

### Gaps
- Palantir's original post and its date not read. "Salesforce will hire 1,000 FDEs" appears only on [fde.directory](https://fde.directory/company/salesforce/) in what I saw: unverified. Accenture/ServiceNow programme: one blog only, unverified. Nothing found on Deloitte.

## 2. What actual postings require

### Takeaway
The common bar is strong Python (often TypeScript too), production software experience, hands-on LLM/agent/RAG/eval work, and customer-facing delivery, usually with 3-5+ years and ~20-50% travel. New-grad openings exist, notably at Palantir and Scale, but are a minority.

### Cited Findings
All from employers' own career pages or job boards [P, snippet]. "n/s" = not shown in the extract (not proof it is absent). US base pay unless noted.

| # | Company / title | Work | Skills / requirements | Years | Travel | Pay | URL |
|---|---|---|---|---|---|---|---|
| 1 | OpenAI, FDE (NYC) | Own delivery from first prototype to stable production across deployments | Production code, LLM systems | 5+ typical across OpenAI FDE ads | up to 50%; 3 office days | $185K-$300K + equity | [link](https://openai.com/careers/forward-deployed-engineer-(fde)-nyc-new-york-city/) |
| 2 | OpenAI, FDE Gov (DC) | Government deployments | Active TS/SCI or equivalent; customer/government experience ideal | 5+ | n/s | $145.8K-$280K + equity | [link](https://openai.com/careers/forward-deployed-engineer-gov-washington-dc/) |
| 3 | OpenAI, FDE Cyber | Agents for engineering/security workflows | Building and evaluating AI agents | 5+ | n/s | n/s | [link](https://openai.com/careers/forward-deployed-engineer-(fde)-cyber-sf-san-francisco/) |
| 4 | Anthropic, FDE Applied AI | Ship MCP servers, sub-agents, agent skills into customers' production workflows | Strong Python, production apps, LLM experience | 3+ customer-facing technical | see note | $200K-$300K | [link](https://job-boards.greenhouse.io/anthropic/jobs/4985877008) |
| 5 | Anthropic, FDE Custom Agents | Build production apps on Claude in customer systems; feed repeatable patterns back to Product/Eng | Python, agents, MCP | n/s | n/s | $280K-$400K | [link](https://job-boards.greenhouse.io/anthropic/jobs/5074695008) |
| 6 | Anthropic, FDE Federal Civilian | Build on site with customers | n/s | n/s | 25-50% | n/s | [link](https://job-boards.greenhouse.io/anthropic/jobs/5079562008) |
| 7 | Palantir, FDSE New Grad Commercial | Customer builds | Python, Java, C++, TypeScript/JS or similar | new grad | team-dependent | n/s | [link](https://jobs.lever.co/palantir/2e6b0ac8-83e9-4be5-a3aa-cf319f751728) |
| 8 | Palantir, FDSE New Grad Warp Speed (NYC) | Manufacturing product deployments | as above | new grad | n/s | $135K-$145K | [link](https://jobs.lever.co/palantir/66b495eb-aaf9-4bf9-a759-41854534add7) |
| 9 | Palantir, FDSE Autonomous Systems C2 (Palo Alto) | Defense deployments | JS/TS, Python, Rust or Java; clearance often needed on such roles | n/s | 25-75% | n/s | [link](https://jobs.lever.co/palantir/c62264f5-5da8-40fe-9b44-f7f0f0012e11) |
| 10 | Databricks, AI Engineer - FDE | Production GenAI apps for customers | LangChain, HuggingFace, DSPy; explicitly not for new grads/entry level | n/s | about every 4-8 weeks as needed | variants: $182,000-$250,208; $152,900-$210,155 | [link](https://www.databricks.com/company/careers/professional-services-operations/ai-engineer---fde-forward-deployed-engineer-8546367002) |
| 11 | Databricks, Sr. FDE | Data platform/engineering delivery | Data engineering or software engineering | 6+ | n/s (standard FDE ad: 20%) | n/s | [link](https://www.databricks.com/company/careers/professional-services-operations/sr-forward-deployed-engineer-8739484002) |
| 12 | Google Cloud, FDE III Generative AI | Take AI solutions to production; lead discovery | Python; RAG/vector DB pipelines; LangGraph, CrewAI or ADK often preferred across the FDE family | ~2-6 mid, ~8 senior | often/as needed | $174K-$252K + 15% bonus target | [link](https://www.google.com/about/careers/applications/jobs/results/127965694384841414-forward-deployed-engineer-iii-generative-ai-google-cloud) |
| 13 | Cohere, FDE Agentic Platform | Own agent use cases end to end; build eval frameworks for accuracy, safety, latency | Production Python; RAG; multi-step agents (ReAct, Plan-and-Execute); vector DBs; orchestration | none stated | up to 20-40% | none seen | [link](https://jobs.ashbyhq.com/cohere/b0bcef37-1d20-414f-aade-c54942d63df9/application) |
| 14 | Ramp, Software Engineer, Forward Deployed, AI Solutions (NYC) | Discovery to production; turn customer goals into requirements | Python, TS/JS, Java or Go; agents, RAG, evals, monitoring | n/s | up to ~50% | $189K-$330K + equity | [link](https://jobs.ashbyhq.com/ramp/b614563f-3ce6-4dca-b5ba-0e5a6c8bda27) |
| 15 | Salesforce, FDE Agentforce Orchestration | On-site deployment with enterprise accounts | One of Python, JS/TS, Java, Apex; one production AI/data/integration system shipped | 3+ (senior ads 6+) | 25-30% | $88,970-$287,910 | [link](https://salesforce.wd12.myworkdayjobs.com/en-US/External_Career_Site/job/Forward-Deployed-Engineer--FDE----Agentforce-Orchestration_JR357427) |
| 16 | Scale AI, FDE | Client AI/LLM platform work | Engineering, ideally client-facing | 3+ | n/s | $168K-$210K | [link](https://scale.com/careers/4357818005) |
| 17 | Scale AI, FDE New Grad | Entry route | Recent bachelor's plus internship | new grad | n/s | $124K-$145K | [link](https://job-boards.greenhouse.io/scaleai/jobs/4506215005) |
| 18 | Replit, FDE | Customer production builds | Retrieval, tool calls, evals required | 5+ | n/s | n/s | [link](https://jobs.ashbyhq.com/replit/9a56d0ac-db44-4dc1-b960-2364557bf4c8) |
| 19 | Prodigal, FDE - AI Agents | AI agent delivery | Backend/data/AI engineering | 1-3 | n/s | n/s | [link](https://job-boards.greenhouse.io/prodigal/jobs/5261059007) |
| 20 | Middesk, FDE | Design and maintain LLM/agent evals | Evals, observability, guardrails | n/s | n/s | n/s | [link](https://jobs.ashbyhq.com/middesk/a72b1048-1001-49b1-92bd-9c44574f939b) |
| 21 | Hippocratic AI, FDE | Build, launch, run voice/conversational agents in health systems; first end-to-end deployment by day 90; EHR/data warehouse integration | Integration, monitoring | n/s | on-site (Charlotte) | n/s | [link](https://jobs.ashbyhq.com/Hippocratic%20AI/9b5f6c02-2e3a-4b74-9416-2a59a598b84b) |

Note on #4: Anthropic runs several FDE ads. Another Applied AI variant shows $280K-$320K with ~25% travel; do not merge the bands ([board](https://job-boards.greenhouse.io/anthropic?keyword=forward+deployed)).

**Skill frequency: use these published counts, not a tally of the table (extracts are incomplete)**

| Skill/attribute | 260 roles, 44 companies, 2026-10-12 [A] | 1,000 postings, undated, probably 2025 [A] |
|---|---|---|
| Python | 67% | 66% |
| TypeScript/JavaScript | 54% | 35% (TypeScript) |
| AI agents | 55% | 35% |
| Evals | 48% | n/s |
| LLM experience | n/s | 31% |
| Travel | 56% mention; 42% give a figure, most often "up to 50%" | varies by type |
| Seniority | n/s | 12% 0-2 yrs; 60% 3-5; 20% 6-8; 8% staff+ |

- Sources: [Ghanemzadeh](https://ghanemzadeh.com/forward-deployed-engineer-job-market/) (skills are for engineering postings; it says 42% of roles were non-engineering) and [Bloomberry](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/)
- Bloomberry duties: working directly with customers 55%, building AI/ML systems 37%, integrating systems/APIs 32% [A] - [Bloomberry](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/)
- A third sample (84 ads): Python in about 3 of 4; of 59 ads stating years, 35 ask for 3-5 and five is the most common number [A] - [RemoteAI](https://remoteai.io/articles/forward-deployed-engineer)

### Inferences
- Portfolio implied by the ads: a production Python service with RAG plus tool-calling agent, an eval suite, monitoring, integration to a messy external system, and a written customer-style scope/hand-off.
- For a beginner, typical first step is 2-3 years of shipping software (or a new-grad programme), not a direct jump.
- Kubernetes is a specialism: it surfaced in Cohere's infrastructure ad ([FDE, Inference](https://jobs.ashbyhq.com/cohere/8df498e9-aba8-487f-80ba-362b492bad09), 8+ years), not its Agentic Platform ads.

### Gaps
- SQL, cloud and Docker frequencies not obtained. No full posting text read.

## 3. FDE versus adjacent roles

### Takeaway
The most repeated dividing line is ownership of production code in a customer's environment. Titles overlap, and critics say many "FDE" jobs are solutions engineering or consulting.

### Cited Findings
- Production-code ownership is what separates FDEs from solutions architects, sales engineers and customer-success engineers - surfaced in a set including [First Round](https://review.firstround.com/so-you-want-to-hire-a-forward-deployed-engineer/) and [CRV](https://www.crv.com/content/forward-deployed-engineer) [R/VC view; the extract did not say which of the two]
- Consultant delivers a defined scope and leaves; FDE takes an ambiguous problem, builds the last mile and owns the result [R/VC view] - [Insight Partners](https://www.insightpartners.com/ideas/demystifying-forward-deployed-engineers/)
- Versus a solutions engineer, "the difference is that you ship"; forward deployed work that stays in one account is just consulting [P, employer ad] - [Nutrient posting](https://jobs.insightpartners.com/companies/nutrient-2-a525477b-ec1c-4958-be14-394e0f21ea72/jobs/94369986-forward-deployed-engineer)
- Counter-view: the latest FDE role is starting to look like consultant/solution architect [R] - [The Pulse](https://newsletter.pragmaticengineer.com/p/the-pulse-forward-deployed-engineering-887)
- Three real job types under one title: Builder (~60%; 70-90% coding, 30-50% travel), Sales Engineer+ (~30%; 30-40% coding, <20% travel, quota), Internal Tools (~10%; <5% travel) [A] - [Bloomberry](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/). Internal inconsistency: the same piece says 0% of postings listed quota, so treat the type split as the author's judgement.

### Inferences (synthesis, not from one source)
| Role | Main output | Code | Horizon |
|---|---|---|---|
| FDE | Working system in one customer's production, plus reusable patterns | High | Weeks to months per customer |
| Solutions/sales engineer | Technical win: demo, PoC | Low-medium | Pre-sale |
| Solutions architect | Design, guidance | Low | Pre/post-sale |
| Consultant | Scoped deliverable, billed | Varies | Fixed contract |
| Product SWE | Feature for many customers | High | Long |
| Product engineer | Feature plus product discovery, many users | High | Long |

- Questions to ask an employer: % of time coding? Who is on call after launch? Can I merge to the core product? Is there a quota? Actual nights away?

### Gaps
- No neutral standard definition; most definers are investors or vendors. No good source found on FDE vs "product engineer".

## 4. Demand and compensation

### Takeaway
Every dataset shows very steep growth from a small base, but growth rates are not comparable. US pay clusters roughly around $180K-$250K posted base and ~$225K-$230K median total compensation, with frontier labs above.

### Cited Findings
**Demand**
| Figure | Window | Data owner | Solidity |
|---|---|---|---|
| >1,000% growth, vs 13% for broader tech postings | Jan-Aug 2026 vs same period 2025 | Lightcast via [Fortune, 2026-09-03](https://fortune.com/2026/09/03/forward-deployed-engineers-fast-growing-six-figure-silicon-valley-job-integrate-ai-with-customers-tech-careers-palantir/) | Best: named data firm, reputable outlet |
| 643 to 5,330 postings (+729%) | Apr 2025 to Apr 2026 | Indeed via Business Insider, as relayed by secondary outlets; 729% appears at [Digest AI](https://digestai.news/story/forward-deployed-engineers-see-729-job-growth-but-face-burnout-risks) | Good origin, third-hand here; gives absolute counts |
| >60-fold | since start of 2025 | [Revelio Labs](https://www.reveliolabs.com/news/tech/forward-deployed-engineer-jobs-salary) | Data firm's own; tiny baseline |
| 378 / 6,232 / 35,745 titles | 2024 / 2025 / Jan-Nov 2026 | [FourWeekMBA](https://fourweekmba.com/ai-forward-deployed-engineer-job-postings-grew-6-1x-in-2026/) | Weak-medium: blog analysis, underlying source not verified |
| +350% | Q1 2025 to Q1 2026 | [Paraform](https://www.paraform.com/insights/forward-deployed-engineer-demand-quadrupled) | Vendor (recruiting marketplace) |
| +800% | 2025 | [Fast Company](https://www.fastcompany.com/91435680/postings-for-this-ai-job-are-up-800) | Headline/URL only seen |
| ~19x in India | Jun 2025 to Jun 2026 | Indeed via [FDE Directory newsletter](https://newsletter.fde.directory/p/india-s-fde-postings-grew-19x-in-a-year-and-anthropic-just-printed-a-200k-300k-us-base) | Second-hand |

**Compensation (US)**
- Median advertised salary >$188,000 vs ~$145,000 for traditional software engineers; Lightcast, 2026 [R] - [Fortune](https://fortune.com/2026/09/03/forward-deployed-engineers-fast-growing-six-figure-silicon-valley-job-integrate-ai-with-customers-tech-careers-palantir/)
- Median posted base range $180,000-$250,208 (74 engineering roles, midpoint $216,104), Oct 2026 [A] - [Ghanemzadeh](https://ghanemzadeh.com/forward-deployed-engineer-job-market/)
- Median total compensation $225,000; 25th pct $175K, 75th $321K, updated 2026-10-14. Another page snapshot shows $230,000 in Dec 2026. Self-reported, includes stock and bonus [R] - [Levels.fyi](https://www.levels.fyi/t/software-engineer/title/forward-deployed-engineer/locations/united-states)
- Older: median $173,816 among disclosing ads; ~70% mention equity [A] - [Bloomberry](https://bloomberry.com/blog/i-analyzed-1000-forward-deployed-engineer-jobs-what-i-learned/)
- Conflict: Pragmatic Engineer reportedly estimates FDE pay as the same as or slightly below software engineers' (seen relayed in a search summary on criticisms; original passage not confirmed) - [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)

### Inferences
- Lightcast's premium compares against ALL software jobs; Pragmatic Engineer probably compares within the same tech firm. Both can hold.
- Safest phrasing: "postings grew roughly 7-10x or more year on year in 2026, from a small base." +729% = 8.3x; >1,000% = >11x. Still far fewer jobs than general software engineering.
- Posting counts are not hires; the same opening is often listed per city, and title rebranding inflates growth.

### Gaps
- WSJ/FT/NYT/BI originals inaccessible. No hires/headcount data, and nothing solid on non-US pay.

## 5. Interview process

### Takeaway
Expect a recruiter screen, practical coding, a build/take-home with live defense, a decomposition case, and behavioral/customer role-play. Decomposition is the distinctive round. Evidence is candidate anecdotes and prep vendors; I found no official employer documentation.

### Cited Findings
- Typical loop: five to seven steps over three to six weeks [S; one prep guide in the set, exact page not isolated] - [Exponent guide](https://www.tryexponent.com/blog/forward-deployed-engineer-interview-the-definitive-2026-guide-fde)
- Palantir decomposition: 60 minutes, split a vague challenge into components and propose a solution, little or no code [S] - [Exponent, Palantir](https://www.tryexponent.com/guides/palantir-forward-deployed-engineer-interview)
- Palantir candidate reports: one had six rounds and was rejected at the final hiring-manager round; another had a tech screen then virtual onsite with "learning" and "decomposition"; a third says later rounds mix behavioral, coding, learning and decomp [C] - [Glassdoor](https://www.glassdoor.com/Interview/Palantir-Technologies-Forward-Deployed-Engineer-Interview-Questions-EI_IE236375.0,21_KO22,47_IP2.htm)
- Real reported prompt (Palantir, London): you are the first person to land on a new planet for three days - what do you do? The interviewer cared about structure, assumptions and prioritizing what to observe [C] - [Glassdoor](https://www.glassdoor.com/Interview/Palantir-Technologies-Forward-Deployment-Engineer-Interview-Questions-EI_IE236375.0,21_KO22,49_IP6.htm)
- OpenAI candidate (2026): one-week take-home building semantic search over Amazon products for ChatGPT; live team discussion of it; separate AI-enabled coding screen that still asked time complexity and memory. Much of the evaluation seemed to be explaining decisions and tying them to customer needs [C] - [Exponent experience](https://www.tryexponent.com/experiences/openai-forward-deployed-engineer-interview-0b9c09)
- Three-hour AI FDE interview at another company: 30 min define the problem, 90 min build, 60 min "sell it" [C] - [Medium](https://medium.com/@bagheshri/i-interviewed-for-a-forward-deployed-ai-engineer-role-heres-what-no-one-tells-you-192929a7fe45)
- Rippling candidate: system design of a music player in the phone screen, then a payment-system coding exercise [C] - [Glassdoor](https://www.glassdoor.com/Interview/Rippling-Forward-Deployment-Engineer-Interview-Questions-EI_IE2521509.0,8_KO9,36.htm)
- Databricks: 60-minute decomp turning a vague business goal into a system design; loop still evolving [S] - [Exponent, Databricks](https://www.tryexponent.com/guides/databricks-forward-deployed-engineer-interview)

### Inferences
- Practice routine: clarify user and goal; state assumptions; map data sources; split into parts; choose smallest useful first version; define success metric and eval; name risks (security, adoption, data quality); plan rollout.

### Gaps
- No pass rates. University-hosted "Definitive 2026 Guide" pages (Harvard, Kentucky, IIT) appear to be syndicated Exponent content, not independent corroboration.

## 6. Criticisms and downsides

### Takeaway
Main complaints: heavy travel, consulting-like work with weak product influence, and lower prestige among experienced engineers. Evidence is opinion and anecdote; no study measures FDE burnout.

### Cited Findings
- **Low appeal:** a recruiter quoted by Pragmatic Engineer estimates only ~10% of the market wants the role; some engineers decline during interviews or quit soon after starting [R, one person's estimate] - [Is the FDE role becoming less desirable?](https://newsletter.pragmaticengineer.com/p/is-the-fde-role-becoming-less-desirable)
- **Services vs product:** same article: cases examined were close to sales/solutions engineering and did not contribute to the platform; engineers described an IT-services mindset [R] - [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/is-the-fde-role-becoming-less-desirable)
- **Who it suits:** Orosz sees it as unattractive to many experienced developers but a possible fit for early-career engineers or those who like end-to-end ambiguous work [R] - [The Pulse](https://newsletter.pragmaticengineer.com/p/the-pulse-forward-deployed-engineering-887)
- **Company risk:** copying only the embedding can leave thousands of bespoke deployments impossible to maintain or upgrade [R] - [a16z, Palantirization of everything](https://a16z.com/the-palantirization-of-everything/)
- **Travel/burnout:** ex-Palantir FDE Piotr Kraus reportedly says constant travel makes burnout come earlier than in other roles; a separate review notes no page it read contained a study of who burns out [C; search summary did not isolate the page] - candidates: [LeadDev](https://leaddev.com/career-development/the-rise-of-the-forward-deployed-engineer-fde), [Pigment](https://pigment.is/blogs/blogs/forward-deployed-engineer-job)
- **Skeptic:** former Snowflake CRO Chris Degnan called FDEs a "glorified professional services person" [opinion; page not isolated, attribution should be checked before quoting] - search set incl. [KDnuggets](https://www.kdnuggets.com/forward-deployed-engineer-ais-hottest-new-career-or-consulting-with-a-better-title)
- **Upside:** hands-on AI experience for engineers whose workplaces offer little [R] - [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)

### Inferences
- High demand plus reluctant senior engineers is an opening for early-career people, though most ads still ask for 3-5 years.

### Gaps
- No attrition, tenure or exit-path data found.
