from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import Settings
from .ingest import chunk_id, chunk_text, parse_file
from .ledger import Ledger
from .retrieval import Agent


def main() -> int:
    p = argparse.ArgumentParser(prog="icogne"); p.add_argument("--version", action="version", version="icogne 0.1.0")
    sub = p.add_subparsers(dest="cmd", required=True)
    ing = sub.add_parser("ingest"); ing.add_argument("path"); ing.add_argument("--doc-id"); ing.add_argument("--roles", nargs="*", default=[])
    q = sub.add_parser("query"); q.add_argument("question"); q.add_argument("--roles", nargs="*", default=[]); q.add_argument("--as-of", type=float); q.add_argument("--k", type=int, default=5)
    v = sub.add_parser("verify"); v.add_argument("receipt")
    sub.add_parser("demo"); sub.add_parser("gaps"); sub.add_parser("bench")
    args = p.parse_args(); settings = Settings.from_env(); ledger = Ledger(settings.ledger_path)
    if args.cmd == "ingest":
        path = Path(args.path); parsed = parse_file(path); doc_id = args.doc_id or path.stem; pieces = chunk_text(parsed.text, settings.chunk_size, settings.chunk_overlap); version_seed = __import__("hashlib").sha256(parsed.text.encode()).hexdigest(); chunks = [{"chunk_id": chunk_id(doc_id, version_seed, s, text), "start": s, "end": e, "text": text, "section": parsed.title} for s,e,text,_ in pieces]; print(json.dumps({"doc_version": ledger.ingest(doc_id, str(path), parsed.text, chunks, title=parsed.title, roles=args.roles, quarantined=bool(parsed.quarantine_reasons)), "quarantine": parsed.quarantine_reasons}, indent=2)); return 0
    if args.cmd == "query":
        result = Agent(ledger, settings.config_hash).query(args.question, roles=args.roles, as_of=args.as_of, k=args.k); rid, digest = ledger.add_receipt(result["receipt"]); result.update(receipt_id=rid, receipt_hash=digest); print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    if args.cmd == "verify": print(json.dumps(ledger.verify_receipt(json.loads(Path(args.receipt).read_text())), indent=2)); return 0
    if args.cmd == "demo":
        text = "# icogne\nThe local demo uses a deterministic fake generator.\nEvidence is stored in an immutable ledger."; seed = __import__("hashlib").sha256(text.encode()).hexdigest(); pieces = chunk_text(text, settings.chunk_size, settings.chunk_overlap); ledger.ingest("demo", "built-in", text, [{"chunk_id": chunk_id("demo", seed, s, t), "start": s, "end": e, "text": t} for s,e,t,_ in pieces]); print(json.dumps(Agent(ledger, settings.config_hash).query("What does the demo use?"), indent=2)); return 0
    if args.cmd == "gaps": print("No gap clustering data recorded yet."); return 0
    if args.cmd == "bench": print("Deterministic benchmark requires a golden set; no metrics were fabricated."); return 0
    return 0
