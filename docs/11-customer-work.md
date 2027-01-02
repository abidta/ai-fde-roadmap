# 11. Working with customers

Strong engineers fail as FDEs by building the wrong thing well. This chapter is about finding the right thing and getting it used.

**Templates:** [discovery](../templates/discovery.md), [scope](../templates/scope.md), [eval plan](../templates/eval-plan.md), [weekly update](../templates/weekly-update.md), [runbook](../templates/runbook.md), [handoff](../templates/handoff.md)

## Discovery: watch the work

People describe the official process. They *do* something else. Sit with them.

| Instead of | Ask |
|---|---|
| "What features do you want?" | "Show me the last one you did" |
| "Is this a problem?" | "What did it cost you last month?" |
| "Would you use this?" | "What did you try before? Why did you stop?" |
| "Is the data available?" | "Can you open it now, on this screen?" |

Look for copying between systems, private spreadsheets, sticky notes, and the one person everybody asks. Those mark the gaps in the official process.

Talk to four kinds of people: who **pays**, who **uses** it, who **owns the data**, and who **can stop it** (security, legal, IT). Missing the last group is a common reason for delay.

### Worked example (fictional)

An insurer says: "We need a chatbot for claims."

- **You watch** three handlers for a morning. Nobody struggles to answer questions. They spend their time opening attachments to check whether a claim is complete.
- **You count:** 40 claims, 15 incomplete. Each incomplete one takes about 20 minutes and waits days for a reply.
- **The real problem** is incomplete claims, not questions.
- **First version:** check each new claim for missing documents and draft the request. A person sends it.
- **Measure:** days from first contact to complete claim.

No chatbot. Smaller, safer and easier to measure.

Two more, in the same style:

| They asked for | What you saw | What you built first |
|---|---|---|
| A law firm: "summarise our contracts" | Lawyers reread whole contracts to find three clauses | A table of those three clauses, each linked to its page |
| A warehouse: "predict late deliveries" | Staff already knew which were late. Nobody told the customer | An automatic message when a delivery is marked late. No AI needed |

The second is still a success. Solving the problem without AI earns trust for the next project, and it is often the right answer.

## Choosing the first use case

Score each candidate from 1 to 5:

| Factor | A 5 looks like |
|---|---|
| Value | Frequent, costly, and someone senior cares |
| Feasibility | Data accessible today, and people agree on correct answers |
| Safety | Mistakes are easy to notice and undo |
| Adoption | It fits a tool they already use |

Do not add the scores. A 1 anywhere can sink the project, so look at the lowest first.

## Scoping

One page: the problem, one workflow, one number to move, what is **out** of scope, what you need from them and by when, and what would make you both stop.

Two sentences prevent most arguments:
- "We will call this a success if **[number]** moves from **[today]** to **[target]** by **[date]**, measured by **[method]**."
- "This version will **not** do **[the thing they keep mentioning]**."

Measure the starting point before you build. You cannot show improvement without it.

## Running it

- **Show working software every week,** on their data, including the failures.
- **Bring bad news early, with options.** "The archive is scanned images, so search will miss about a third. We can add OCR, which costs two weeks, or start with documents from 2022 onwards. I suggest the second."
- **Write decisions down** and send them the same day.
- **When asked for more,** do not say no. Say: "We can. It moves the launch by two weeks, or we drop X. Which do you prefer?"

## Adoption

A correct system nobody opens has failed. Put it inside the tool they already use. Find two respected users and build with them. Ask what they fear, since "will this replace me?" is often unspoken. Do not answer for their employer. Take the question to the sponsor and get a truthful answer.

## Handing over

The goal is to stop being needed. FIS says its work with Anthropic on an anti-money-laundering agent was [set up so that FIS can build later agents itself](https://www.barchart.com/story/news/1696252/fis-brings-agentic-ai-to-banking-with-anthropic-starting-with-financial-crimes).

Name the new owner in week one. Have them make the last few changes while you watch. The test: they fix a real problem without calling you.

## Feeding the product

After each deployment, sort what you built:

| | Example | Do |
|---|---|---|
| Only this customer | Their odd invoice format | Keep it separate, and hand it over |
| Seen twice | A connector to the same HR system | Write it up, with evidence |
| Seen three times | The same approval screen | Propose it as a product feature |

Without this step the company becomes a consultancy. a16z warns about [thousands of custom deployments that nobody can maintain](https://a16z.com/the-palantirization-of-everything/).

## Handling statistics

You will hear that "95% of AI pilots fail", from a 2025 MIT-affiliated report. Do not repeat it as fact. The base [includes companies that never ran a pilot](https://80000hours.org/podcast/episodes/ai-workplace-mit-study/), the calculation is barely explained, and the authors promote their own project as a solution.

A fair version: a disputed early report found that few custom AI tools reached production, and blamed fit with daily work more than the models. Being careful with numbers builds the trust you need later.

## Common mistakes

- Taking the first request as the requirement
- Speaking only to managers
- Hiding a problem until the weekly meeting
- Being indispensable, and calling it success

## Exercises

1. Watch someone work for two hours. Write down ten things they did not mention beforehand.
2. Fill in the scope template for the insurer above. Swap with someone and look for ambiguity.
3. Practise saying aloud: "The accuracy target will not be met by Friday." Include options and a recommendation.

**You are ready to move on when** a real user has agreed in writing to a scope with a number in it.

Next: [Portfolio and interviews](12-portfolio-and-interviews.md)
