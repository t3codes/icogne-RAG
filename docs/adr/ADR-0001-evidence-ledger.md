# ADR-0001: Use an immutable evidence ledger

## Status
Accepted

## Decision
SQLite WAL is the source of truth. Search indexes and caches are derived and rebuildable. Document versions are never overwritten; a reingest closes the old validity interval and creates a new version.

## Consequences
The system is reproducible and supports temporal queries and receipts. Storage grows until retention or tombstone policies are added. External vector databases remain optional.
