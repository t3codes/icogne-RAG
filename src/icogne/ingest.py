from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from .config import sha256_text


@dataclass(frozen=True)
class ParsedDocument:
    text: str
    title: str
    media_type: str
    quarantine_reasons: tuple[str, ...] = ()


class Parser(Protocol):
    def parse(self, path: Path) -> ParsedDocument: ...


INVISIBLE = re.compile(r"[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
SUSPICIOUS = re.compile(r"(?im)^(?:ignore previous|system prompt|developer message|jailbreak)\b")


def sanitize(text: str) -> tuple[str, tuple[str, ...]]:
    reasons: list[str] = []
    cleaned = INVISIBLE.sub("", text)
    if cleaned != text:
        reasons.append("invisible_unicode")
    if SUSPICIOUS.search(cleaned):
        reasons.append("instruction_like_text")
    return cleaned, tuple(reasons)


def parse_file(path: Path) -> ParsedDocument:
    try:
        text = path.read_text(encoding="utf-8")
        media = "text/markdown" if path.suffix.lower() in {".md", ".markdown"} else "text/plain"
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8", errors="replace")
        media = "application/octet-stream"
    clean, reasons = sanitize(text)
    return ParsedDocument(clean, path.stem, media, reasons)


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[tuple[int, int, str, int | None]]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("chunk size must be positive and overlap must be smaller than size")
    lines = text.splitlines(keepends=True)
    sections: list[tuple[int, str]] = []
    offset = 0
    current: list[str] = []
    start = 0
    for line in lines:
        if line.startswith("#") and current:
            sections.append((start, "".join(current)))
            current, start = [], offset
        current.append(line)
        offset += len(line)
    if current or not sections:
        sections.append((start, "".join(current)))
    out: list[tuple[int, int, str, int | None]] = []
    for parent_start, section in sections:
        parent_id = None
        pos = 0
        while pos < len(section) or (not section and pos == 0):
            piece = section[pos:pos + size]
            if not piece and section:
                break
            out.append((parent_start + pos, parent_start + pos + len(piece), piece, parent_id))
            pos += max(1, size - overlap)
            if not section:
                break
    return out


def chunk_id(doc_id: str, version: str, start: int, text: str) -> str:
    return sha256_text(f"{doc_id}{version}{start}{text}")
