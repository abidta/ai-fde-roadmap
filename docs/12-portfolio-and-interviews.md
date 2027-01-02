# 12. Portfolio and interviews

## Portfolio: one real deployment beats ten demos

Aim for one project with a real user, plus the capstone or something like it. The write-up matters as much as the code:

1. **Problem:** who had it, and what it cost them
2. **What you saw** that they had not told you
3. **Decisions:** what you rejected, and why
4. **Evidence:** eval results by category, including what still fails
5. **Result:** the number before and after
6. **What you would do differently**

Get permission before naming anyone or showing their data.

### Project ideas

| Project | Shows |
|---|---|
| Invoice or form checker for a small business | Messy data, human approval, measurable time saved |
| Search over a charity's or club's documents | Retrieval tests, permissions, "I don't know" |
| Support drafts for a small shop | Integration, evals, staged rollout |
| Migrate an old LangChain project to 1.x | Reading other people's code, regression tests |

### CV lines

- Weak: "Built a RAG chatbot using LangChain and Pinecone."
- Strong: "Built a claims checker used daily by 4 staff. Cut follow-up emails from 35 to 12 a week, tested on 80 labelled claims."

Use only your real numbers.

## The interview

There is no standard process. Candidate reports and preparation guides describe a mix of these. The research found no official description from employers, so ask your recruiter.

| Round | What they look for |
|---|---|
| Recruiter call | Motivation, travel, communication |
| Practical coding | Clean, working code. Less puzzle-solving than at many companies |
| Build or take-home | Judgement about scope, then defending it live |
| Decomposition | Structure in an unclear problem. The most distinctive round |
| Behavioural or customer role-play | Honesty under pressure, ownership |

**Reported examples**
- **Palantir:** you are the first person on a new planet for three days. What do you do? The interviewer reportedly cared about structure and assumptions ([Glassdoor](https://www.glassdoor.com/Interview/Palantir-Technologies-Forward-Deployment-Engineer-Interview-Questions-EI_IE236375.0,21_KO22,49_IP6.htm)).
- **OpenAI:** a one-week take-home, building semantic search over Amazon products, followed by a live discussion. Much of the assessment seemed to be about explaining decisions ([Exponent](https://www.tryexponent.com/experiences/openai-forward-deployed-engineer-interview-0b9c09)).

Each is one anonymous person's account.

## Decomposition: a method

1. **Clarify** the goal, the user and the limits. Two or three questions, not ten.
2. **State assumptions** aloud.
3. **Map** the current process and its data.
4. **Split** it into parts. Say which matters most, and why.
5. **Choose** the smallest useful first version.
6. **Measure:** the business number, and the eval.
7. **Name the risks:** data, security, adoption.
8. **Roll out** in stages.

### Worked example

> "A hospital group wants AI to reduce missed appointments."

**Clarify.** Missed, or cancelled late? Every clinic, or some? What happens today?
*Assume: 12% are missed, three clinics are much worse, and one text goes out the day before.*

**Map.** Booking system → reminder → patient arrives or not → slot wasted.

**Split by cause.** They forgot. They could not get there. They no longer need it. They could not cancel, because the phone line was busy. **I would first find out which one dominates,** by calling 50 people who missed an appointment.

**First version.** Suppose the phone line is the main cause. Then let patients reply to the text to cancel or rebook, and offer the slot to the waiting list. A model reads the replies. Code changes the booking. Anything medical goes to a nurse.

**Measure.** The missed rate against similar clinics without the change. For the model: accuracy on 200 labelled replies, with **zero** medical messages missed in the test.

**Risks.** Health data, languages, patients without mobiles, and staff trust. Predicting who will miss an appointment could lead to overbooking poorer patients, so I would not start there.

**Roll out.** One clinic, with staff confirming each change for two weeks.

What makes it strong: it questions the cause before choosing AI, uses the model only for language, and names a harm.

### Practise with these

1. An airline wants fewer lost bags.
2. A bank's compliance team is drowning in false alerts.
3. A city wants potholes repaired faster.
4. A manufacturer's best technician retires in six months.
5. A law firm wants to "use AI on contracts".
6. A supermarket throws away too much fresh food.

Set 45 minutes, speak aloud and record it. Listen for where you jumped to a solution.

## Behavioural stories

Prepare five true ones: an unclear problem you made clear, a serious mistake, a disagreement with a customer or manager, something you chose *not* to build, and a time you delivered bad news.

## System design questions to prepare

- Document search for 10,000 staff, with permissions
- A refund agent that cannot overspend. You have built this in the capstone
- Moving an agent from 100 to 100,000 requests a day
- "Accuracy fell last Tuesday. What do you do?" Check what changed: model, prompt, documents or traffic. Compare traces from before and after

## Where to apply

- **AI labs and platforms:** OpenAI, Anthropic, Google Cloud, Databricks, Cohere and Scale AI have all advertised FDE roles
- **Software companies:** Salesforce, Ramp and Palantir
- **Startups** selling AI to businesses, which are often more flexible on years of experience and expect a broader job
- **Nearby titles:** AI engineer, applied AI engineer, solutions engineer, implementation engineer

Read the duties, not the title. Use the questions in [chapter 1](01-what-is-an-fde.md#questions-to-ask-an-employer).

For practice before applying, explain one [worked example](13-worked-examples.md) aloud in five minutes, then answer: "What breaks first at 100 times the volume?"

## Keep learning

| Resource | For |
|---|---|
| [LangChain Academy](https://academy.langchain.com/) | Courses reported as free. The certification exam is paid |
| [langchain-academy notebooks](https://github.com/langchain-ai/langchain-academy) | Introduction to LangGraph |
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | When to use what |
| [Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Testing agents |
| [Evals FAQ](https://hamel.dev/blog/posts/evals-faq/) | Error analysis and judges |
| [Pragmatic Engineer on FDEs](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers) | The job, from inside |
| [Reflections on Palantir](https://nabeelqu.substack.com/p/reflections-on-palantir) | The original culture |

Next: [Worked examples](13-worked-examples.md)
