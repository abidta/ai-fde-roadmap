"""Lab 4 - Retrieval-augmented generation, measured.

Builds keyword search (BM25), vector search and a hybrid of both, then measures which
one finds the right document. Retrieval is measured on its own, before any generation:
if the right passage is not retrieved, no prompt can save the answer.

The offline "embedding" hashes character trigrams. It catches spelling variants but knows
nothing about meaning, so do not draw conclusions about real embeddings from its scores.
Run: python -m labs.lab04_rag
"""

import json
import math
import re
import zlib
from collections import Counter
from pathlib import Path

from langchain_core.embeddings import Embeddings
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from labs.common import banner, get_model

DOCS = json.loads((Path(__file__).parent / "data" / "kb.json").read_text())

# Each question is paired with the ID of the document that answers it.
GOLDEN = [
    ("How long do I have to send something back?", "returns"),
    ("What does E42 mean?", "e42"),
    ("KX-200 shows E17", "e17"),
    ("My parcel arrived broken", "damage"),
    ("when will my refund appear", "payment"),
    ("is express delivery next day", "shipping"),
    ("Can I change the delivery address?", "address"),
    ("Is limescale covered?", "warranty"),
    # Misspellings: exact keyword match fails here.
    ("waranty on electricals", "warranty"),
    ("damged pacel", "damage"),
    ("paymnt by giftcard", "payment"),
]


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    """Keyword ranking: rare words count more, long documents are penalised."""

    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self.docs = [Counter(tokens(t)) for t in texts]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / len(texts)
        self.k1, self.b, self.n = k1, b, len(texts)

    def score(self, query: str, i: int) -> float:
        total = 0.0
        for term in tokens(query):
            tf = self.docs[i][term]
            df = sum(1 for d in self.docs if d[term])
            idf = math.log(1 + (self.n - df + 0.5) / (df + 0.5))
            norm = self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avg)
            total += idf * tf * (self.k1 + 1) / (tf + norm)
        return total


class TrigramEmbeddings(Embeddings):
    """Offline stand-in. Swap in a real provider's Embeddings class; nothing else changes."""

    def embed_query(self, text: str) -> list[float]:
        vec = [0.0] * 512
        clean = f" {' '.join(tokens(text))} "
        for i in range(len(clean) - 2):
            vec[zlib.crc32(clean[i : i + 3].encode()) % 512] += 1
        length = math.sqrt(sum(v * v for v in vec)) or 1
        return [v / length for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(t) for t in texts]


class Retriever:
    def __init__(self, docs: list[dict], embeddings: Embeddings):
        self.docs, self.embeddings = docs, embeddings
        # Prefix the title so each chunk still makes sense on its own.
        texts = [f"{d['title']}. {d['text']}" for d in docs]
        self.bm25 = BM25(texts)
        self.vectors = embeddings.embed_documents(texts)

    def _rank(self, scores: list[float]) -> list[int]:
        return sorted(range(len(scores)), key=lambda i: -scores[i])

    def keyword(self, q: str) -> list[int]:
        # Drop documents that share no word with the query. Without this, a query that
        # matches nothing still returns every document, in meaningless file order.
        scores = [self.bm25.score(q, i) for i in range(len(self.docs))]
        return [i for i in self._rank(scores) if scores[i] > 0]

    def vector(self, q: str) -> list[int]:
        qv = self.embeddings.embed_query(q)
        return self._rank([sum(a * b for a, b in zip(qv, v)) for v in self.vectors])

    def hybrid(self, q: str, k: int = 60) -> list[int]:
        # Reciprocal rank fusion: combine positions, because raw scores are not comparable.
        fused = Counter()
        for ranking in (self.keyword(q), self.vector(q)):
            for position, i in enumerate(ranking):
                fused[i] += 1 / (k + position + 1)
        return self._rank([fused[i] for i in range(len(self.docs))])


def recall_at(retriever: Retriever, method: str, k: int) -> float:
    search = getattr(retriever, method)
    hits = sum(gold in [DOCS[i]["id"] for i in search(q)[:k]] for q, gold in GOLDEN)
    return hits / len(GOLDEN)


def policy(messages, tools):
    source = re.search(r'<doc id="(\w+)">\n(.*?)\n</doc>', messages[-1].text, re.DOTALL)
    return AIMessage(f"{source.group(2)} [{source.group(1)}]")


def answer(question: str, retriever: Retriever, k: int = 3) -> tuple[str, list[str]]:
    found = [DOCS[i] for i in retriever.hybrid(question)[:k]]
    context = "\n".join(f'<doc id="{d["id"]}">\n{d["text"]}\n</doc>' for d in found)
    reply = get_model(policy).invoke([
        SystemMessage(
            "Answer only from the documents. Cite the document id in [brackets]. "
            "If the documents do not contain the answer, say you do not know."
        ),
        HumanMessage(f"{context}\n\nQuestion: {question}"),
    ])
    # Check citations in code: every cited id must be one we actually supplied.
    cited = re.findall(r"\[(\w+)\]", reply.text)
    invented = set(cited) - {d["id"] for d in found}
    if invented:
        raise ValueError(f"Model cited documents it was not given: {invented}")
    return reply.text, cited


def main():
    banner("Lab 4: RAG")
    retriever = Retriever(DOCS, TrigramEmbeddings())
    print(f"{'method':<10}recall@1  recall@3")
    for method in ("keyword", "vector", "hybrid"):
        print(f"{method:<10}{recall_at(retriever, method, 1):<10.2f}{recall_at(retriever, method, 3):.2f}")
    print("\nQ: What does E42 mean?\nA:", answer("What does E42 mean?", retriever)[0])


if __name__ == "__main__":
    main()
