from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from .config import Settings
from .ingest import chunk_id, chunk_text, parse_file
from .ledger import Ledger
from .retrieval import Agent


def main() -> int:
    p = argparse.ArgumentParser(prog="icogne"); p.add_argument("--version", action="version", version="icogne 1.0.0")
    sub = p.add_subparsers(dest="cmd", required=True)
    ing = sub.add_parser("ingest"); ing.add_argument("path"); ing.add_argument("--doc-id"); ing.add_argument("--roles", nargs="*", default=[])
    q = sub.add_parser("query"); q.add_argument("question"); q.add_argument("--roles", nargs="*", default=[]); q.add_argument("--as-of", type=float); q.add_argument("--k", type=int, default=5)
    v = sub.add_parser("verify"); v.add_argument("receipt")
    sub.add_parser("demo")
    gaps = sub.add_parser("gaps"); gaps.add_argument("--doc-id", help="Verificar gaps de um documento específico")
    bench = sub.add_parser("bench"); bench.add_argument("--questions", help="Arquivo JSON com perguntas para benchmark"); bench.add_argument("--roles", nargs="*", default=[])
    args = p.parse_args()
    settings = Settings.from_env()
    ledger = Ledger(settings.ledger_path, database_url=settings.database_url)
    if args.cmd == "ingest":
        path = Path(args.path); parsed = parse_file(path); doc_id = args.doc_id or path.stem; pieces = chunk_text(parsed.text, settings.chunk_size, settings.chunk_overlap); version_seed = hashlib.sha256(parsed.text.encode()).hexdigest(); chunks = [{"chunk_id": chunk_id(doc_id, version_seed, s, text), "start": s, "end": e, "text": text, "section": parsed.title} for s,e,text,_ in pieces]; print(json.dumps({"doc_version": ledger.ingest(doc_id, str(path), parsed.text, chunks, title=parsed.title, roles=args.roles, quarantined=bool(parsed.quarantine_reasons)), "quarantine": parsed.quarantine_reasons}, indent=2)); return 0
    if args.cmd == "query":
        result = Agent(ledger, settings.config_hash).query(args.question, roles=args.roles, as_of=args.as_of, k=args.k); rid, digest = ledger.add_receipt(result["receipt"]); result.update(receipt_id=rid, receipt_hash=digest); print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    if args.cmd == "verify": print(json.dumps(ledger.verify_receipt(json.loads(Path(args.receipt).read_text())), indent=2)); return 0
    if args.cmd == "demo":
        text = "# icogne\nO sistema local usa um gerador determinístico falso.\nAs evidências são armazenadas em um ledger imutável."; seed = hashlib.sha256(text.encode()).hexdigest(); pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap); ledger.ingest("demo", "built-in", text, [{"chunk_id": chunk_id("demo", seed, s, t), "start": s, "end": e, "text": t} for s,e,t,_ in pieces]); print(json.dumps(Agent(ledger, settings.config_hash).query("O que o demo usa?"), indent=2)); return 0
    if args.cmd == "gaps":
        result = _gaps(ledger, args.doc_id)
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    if args.cmd == "bench":
        result = _bench(ledger, settings, args.questions, args.roles)
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    return 0


def _gaps(ledger: Ledger, doc_id: str | None = None) -> dict[str, Any]:
    """Identifica lacunas de cobertura no ledger."""
    rows = ledger.search_rows()
    docs: dict[str, list[Any]] = {}
    for r in rows:
        docs.setdefault(r["doc_id"], []).append(r)

    gaps: list[dict[str, Any]] = []
    for did, chunks in docs.items():
        versions = ledger._execute(
            "SELECT doc_version, valid_from, valid_to FROM versions WHERE doc_id=? ORDER BY valid_from DESC",
            (did,), fetch="all",
        )
        if ledger.use_postgres:
            versions = [dict(v) for v in versions]
        latest = versions[0] if versions else None
        gap_info = {
            "doc_id": did,
            "total_chunks": len(chunks),
            "latest_version": latest["doc_version"] if latest else None,
            "latest_valid_from": latest["valid_from"] if latest else None,
            "is_superseded": latest["valid_to"] is not None if latest else False,
            "has_quarantined": any(c["quarantined"] for c in chunks),
        }
        if doc_id is None or did == doc_id:
            gaps.append(gap_info)

    return {
        "total_documents": len(docs),
        "total_chunks": sum(len(c) for c in docs.values()),
        "documents": gaps,
        "message": "Gaps identificados: documentos sem versão recente, chunks quarentenados ou versões superssedas precisam de atenção.",
    }


def _bench(ledger: Ledger, settings: Settings, questions_file: str | None, roles: list[str]) -> dict[str, Any]:
    """Executa um benchmark simples de consultas."""
    if questions_file:
        questions = json.loads(Path(questions_file).read_text(encoding="utf-8"))
        if isinstance(questions, str):
            questions = [questions]
    else:
        questions = [
            "Qual é o prazo de vigência da apólice?",
            "Qual é o limite de cobertura?",
            "Como funciona o suporte?",
            "Quais são as cláusulas internas?",
            "O que é o icogne?",
        ]

    results: list[dict[str, Any]] = []
    total_time = 0.0
    total_hits = 0
    total_verified = 0

    for q in questions:
        start = time.time()
        agent = Agent(ledger, settings.config_hash)
        result = agent.query(q, roles=roles, k=5)
        elapsed = time.time() - start
        total_time += elapsed

        # Verificar recibo
        receipt = result["receipt"]
        rid, _ = ledger.add_receipt(receipt)
        saved = ledger.get_receipt(rid)
        assert saved is not None, f"Receipt {rid} não encontrado"
        verification = ledger.verify_receipt(saved)

        total_hits += len(result["hits"])
        if verification["verified"]:
            total_verified += 1

        results.append({
            "question": q,
            "elapsed_seconds": round(elapsed, 4),
            "hits": len(result["hits"]),
            "receipt_verified": verification["verified"],
            "abstained": result["answer"]["abstained"],
        })

    return {
        "total_questions": len(results),
        "total_time_seconds": round(total_time, 4),
        "average_time_seconds": round(total_time / len(results), 4) if results else 0,
        "total_hits": total_hits,
        "verified_receipts": total_verified,
        "results": results,
        "message": "Benchmark concluído. Compare resultados entre versões para detectar regressões.",
    }
