# 1. What an FDE does

A forward deployed engineer works inside a customer's problem, writes production code to solve it, and brings what they learn back to the product.

The usual test is simple: **do you own production code in the customer's environment?** If yes, it is an FDE role. If you mostly give demos or draw diagrams, it is something else, whatever the title says.

## Where the role came from

Palantir created it. Around 2011 it renamed its solutions and integration engineers "forward-deployed engineers", known internally as Deltas ([a16z](https://a16z.com/forward-deployed-job-titles/)). Until 2016 it had more FDEs than software engineers ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)).

AI companies adopted the role because their products are general and customers' problems are specific. A model can read any contract. Making it read *this insurer's* contracts, from *this* storage system, to *this* accuracy, is engineering work somebody has to do on site.

OpenAI describes its FDEs as being for cases where the path to production is unclear. If existing features already solve the problem, an FDE usually is not needed ([OpenAI](https://openai.com/business/forward-deployed-engineering/)).

## Real example: Airbus and Palantir

Nabeel Qureshi, a Palantir FDE from 2015, has written about [moving to Toulouse for a year](https://nabeelqu.substack.com/p/reflections-on-palantir) and working in the Airbus factory several days a week. The problem came from the top: the company needed to build A350 aircraft faster. That work grew into Airbus's Skywise data platform.

**What to take from it**
- The problem was the chief executive's, not a side project's.
- He learned how the work was done by being where it happened.
- One customer's solution became a product.

## Real example: John Deere and OpenAI

Deere used to advise farmers on weed control through individual phone calls. OpenAI's team travelled to Iowa, worked directly with farmers, and had to be live before planting season ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)). The system answers farmers' questions and guides setup ([OpenAI](https://openai.com/index/forward-deployed-engineering-means/)).

**What to take from it:** a real external deadline forces a small first version. You cannot postpone spring.

You may see "70% less herbicide" attached to this story. That figure belongs to Deere's See & Spray machine, not the AI assistant. Checking what a number actually measures is a core FDE habit.

## How it differs from similar jobs

| Role | Main output | Coding | Time with one customer |
|---|---|---|---|
| **FDE** | A working system in one customer's production | High | Weeks to months |
| Solutions engineer | A won sale: demos, proofs of concept | Low to medium | Before the sale |
| Solutions architect | Designs and guidance | Low | Before and after the sale |
| Consultant | An agreed, billed deliverable | Varies | Fixed contract |
| Product engineer | A feature for many customers | High | Rarely one customer |

This table is a synthesis. Companies use the titles loosely.

## A typical engagement

```mermaid
flowchart LR
  D[Discover<br/>watch the work] --> S[Scope<br/>one workflow, one number]
  S --> V[Validate<br/>evals on real data]
  V --> B[Build<br/>in their environment]
  B --> R[Roll out<br/>small group first]
  R --> H[Hand over<br/>they run it]
  H --> P[Feed back<br/>to the product]
```

OpenAI's team reportedly uses three phases: scoping, validation and delivery. What customers describe while scoping often does not match the state of their data and systems. Plan for that gap.

## Pay and demand

All figures are for the US.

| Fact | Source and strength |
|---|---|
| Median advertised salary above $188,000, against about $145,000 for software engineers | Lightcast data in [Fortune](https://fortune.com/2026/09/03/forward-deployed-engineers-fast-growing-six-figure-silicon-valley-job-integrate-ai-with-customers-tech-careers-palantir/), September 2026. Good source |
| Median total pay about $225,000 | [Levels.fyi](https://www.levels.fyi/t/software-engineer/title/forward-deployed-engineer/locations/united-states), October 2026. Self-reported |
| Postings up more than 1,000% in a year | Lightcast via Fortune. The base was very small, and postings are not hires |

Outside the US, look at local postings. The research found no solid data.

## The downsides

- **Travel.** Postings commonly state 20% to 50%.
- **It can turn into consulting.** Pragmatic Engineer reports FDEs doing work close to sales engineering with [no influence on the product](https://newsletter.pragmaticengineer.com/p/is-the-fde-role-becoming-less-desirable).
- **Many engineers do not want it.** A recruiter in the same article guesses about 10% of the market does. That is one person's estimate, and it may help you if you do want it.

## Questions to ask an employer

1. What share of the week is coding?
2. Who is on call after launch, and for how long?
3. Can FDEs merge code into the core product? Can you give a recent example?
4. Is there a sales quota?
5. How many nights away did the last three people in this role spend last quarter?

## Exercises

1. Find five current FDE postings. Record required skills, years, travel, and whether you would own production code. Rename each role by what it really is.
2. For the skills that appear in at least three, mark yourself 0 to 3. Use this to weight the roadmap.

**You are ready to move on when** you can explain in two sentences how an FDE differs from a solutions engineer.

Next: [Engineering foundations](02-foundations.md)
