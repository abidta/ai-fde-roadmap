# 5. Retrieval (RAG)

Retrieval-augmented generation means finding relevant text and giving it to the model with the question. It is how a model answers from *your customer's* documents.

**Lab:** `python -m labs.lab04_rag`

## Check whether you need it

Anthropic suggests that below about 200,000 tokens, roughly 500 pages, you can consider [putting everything in the prompt](https://www.anthropic.com/engineering/contextual-retrieval). Fewer parts, fewer failures. And if the answer is in a database ("how many orders last week?"), write a query. Search finds similar text. It cannot count.

## The pipeline

```mermaid
flowchart LR
  subgraph Once per document
    D[Load] --> C[Split] --> I[Index]
  end
  subgraph Every question
    Q[Question] --> S[Search] --> R[Rerank] --> G[Answer with citations]
  end
  I --> S
```

**Load.** Usually the hardest step. PDFs lose tables, scans need OCR, and the same policy exists in four versions. Ask who owns the documents and which one is current.

**Split.** Break on headings and paragraphs, not every N characters. Keep tables whole. Put the document title in each chunk, because "the limit is 30 days" means nothing alone.

**Search.** Two methods fail in opposite ways:

| Method | Good at | Bad at |
|---|---|---|
| Keyword (BM25) | Exact codes and names: `E42`, `KX-200` | Different words for the same thing |
| Vector (embeddings) | Meaning: "send it back" finds "returns" | Exact identifiers |

**Hybrid** search combines both, often with reciprocal rank fusion.

**Rerank.** A slower, more accurate model reorders the top results.

**Answer.** Tell the model to use only the documents, cite them, and say when the answer is not there. Then check the citations in code, as the lab does.

## What the evidence says

[Anthropic's tests](https://www.anthropic.com/engineering/contextual-retrieval) measured how often the right passage was missing from the top 20 results:

| Setup | Missed |
|---|---|
| Embeddings only | 5.7% |
| + a short explanation added to each chunk | 3.7% |
| + keyword search | 2.9% |
| + reranking | 1.9% |

Read this carefully. It is a vendor's test, and it measures *retrieval*, not correct answers. "67% fewer failures" means 5.7% became 1.9%.

Hybrid is a good starting point, not a law. In one [Microsoft forum report](https://learn.microsoft.com/en-us/answers/questions/5780377/semantic-ranker-is-a-documented-limitation-with-ve), adding hybrid search and reranking made a user's results worse.

**The lab shows the same thing.** On its 11 questions:

| Method | Right document first | In the top 3 |
|---|---|---|
| Keyword | 0.64 | 0.73 |
| Vector | 0.91 | 0.91 |
| Hybrid | 0.64 | 0.82 |

Three questions contain misspellings, which keyword search cannot match. Its near-random ranking then drags the hybrid down. The test set is tiny and the embedding is a toy, so this says nothing general about hybrid search. It says you must measure on your own data.

## Measure retrieval on its own

If the right passage was not found, no prompt will fix the answer. Measure in this order:

1. **Recall@k:** is the correct document in the top k?
2. **Faithfulness:** does the answer say only what the documents support?
3. **Correctness:** is it right, according to an expert?

Write 30 to 50 questions with the customer's experts, using real wording from tickets or search logs. Include questions the documents *cannot* answer.

## Real example: Morgan Stanley

OpenAI's account of [its work with Morgan Stanley](https://openai.com/index/morgan-stanley/) says every use case went through an evaluation framework before deployment, starting with summarisation, and that retrieval methods were tuned as the document library grew. It reports that over 98% of advisor teams use the assistant. That is a vendor's figure, but the order is the lesson: evaluation came before rollout.

## Real example: Air Canada

A website chatbot told a passenger he could claim a bereavement fare after travelling. The airline's actual policy said otherwise. In 2024 a Canadian tribunal [held the airline responsible](https://decisions.civilresolutionbc.ca/crt/crtd/en/525448/1/document.do) and awarded about C$812.

It was a small claim and not binding on other courts, and the airline did not explain how the bot worked. Still, plan on your customer being responsible for what the system says. Cite sources, link the policy, and send risky topics to a person.

## Permissions

Apply access rules **inside the search**, using the logged-in user's identity. Never retrieve everything and ask the model to hide some of it. Documents also need deleting from the index when they are deleted at the source.

## Common mistakes

- Changing the prompt when the problem is retrieval
- No answer path for "the documents do not say"
- Indexing outdated versions next to current ones

## Exercises

1. Add five questions to `GOLDEN` that use different words from the documents. Which method suffers?
2. Replace `TrigramEmbeddings` with a real embedding model. How do the numbers change?
3. Give keyword and vector search different weights in `hybrid`. Can you beat vector alone? Test on questions you did not tune on.
4. Add a question with no answer in the documents. What does a live model do?

**You are ready to move on when** you can tell from data whether a wrong answer came from search or from the model.

Next: [LangGraph](06-langgraph.md)
