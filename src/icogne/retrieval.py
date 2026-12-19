from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any

from .ledger import Ledger

TOKEN = re.compile(r"[\wÀ-ÿ]+", re.UNICODE)

def toks(text: str) -> list[str]:
    return [match.group(0).lower() for match in TOKEN.finditer(text)]

@dataclass(frozen=True)
class Hit:
    chunk_id: str
    text: str
    score: float
    doc_id: str
    doc_version: str

class Retriever:
    def __init__(self, ledger: Ledger) -> None: self.ledger = ledger
    def search(self, question: str, *, k: int = 5, roles: list[str] | None = None, as_of: float | None = None) -> list[Hit]:
        q = toks(question); qset: set[str] = set(q); rows = self.ledger.search_rows(as_of, roles)
        scored: list[Hit] = []
        docs: list[list[str]] = [toks(str(r["text"])) for r in rows]
        df = {term: sum(term in set(d) for d in docs) for term in qset}
        for r, terms in zip(rows, docs):
            if not terms: continue
            lexical = sum((1 + math.log1p(terms.count(term))) * math.log((len(rows)+1)/(df[term]+1)) for term in qset if term in terms)
            cosine = len(qset.intersection(terms)) / math.sqrt(max(1, len(qset)*len(set(terms))))
            score = lexical + cosine
            if score >= 0.05: scored.append(Hit(r["chunk_id"], r["text"], score, r["doc_id"], r["doc_version"]))
        return sorted(scored, key=lambda h: (-h.score, h.chunk_id))[:k]

class FakeGenerator:
    def answer(self, question: str, hits: list[Hit]) -> dict[str, Any]:
        if not hits: return {"text": "I do not have enough evidence to answer this question.", "claims": [], "abstained": True}
        claims: list[dict[str, Any]] = []
        for hit in hits[:2]:
            quote = hit.text.strip().replace("\n", " ")[:200]
            if quote: claims.append({"text": quote, "status": "supported", "evidence": [{"chunk_id": hit.chunk_id, "quote": quote}]})
        return {"text": " ".join(str(c["text"]) for c in claims), "claims": claims, "abstained": not claims}

class Agent:
    def __init__(self, ledger: Ledger, config_hash: str = "local") -> None:
        self.retriever, self.generator, self.config_hash = Retriever(ledger), FakeGenerator(), config_hash
    def query(self, question: str, *, roles: list[str] | None = None, as_of: float | None = None, k: int = 5) -> dict[str, Any]:
        hits = self.retriever.search(question, roles=roles, as_of=as_of, k=k)
        answer = self.generator.answer(question, hits)
        receipt = {"question": question, "as_of": as_of, "config_hash": self.config_hash, "retrieval": {"selected": [h.chunk_id for h in hits]}, "answer": answer, "abstention": {"decision": answer["abstained"], "threshold": 0.05}}
        return {"answer": answer, "hits": [h.__dict__ for h in hits], "receipt": receipt}
