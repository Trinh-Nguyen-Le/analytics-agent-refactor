---
name: data-profiling
description: >
  Profile source tables and columns, detect data-quality issues, determine grain, and map fields
  to business entities and metric operands. Use before semantic modeling, once metrics are defined,
  to understand the data well enough to model it correctly.
---

# Data Profiling

## When to use
Stage 2 produced a metric catalog with data dependencies; you have raw source data to understand.

## Instructions
1. **Inventory** every source table: name, row count, columns, types.
2. **Profile** each column with `scripts/profile_table.py` (cardinality, null %, min/max, distinct
   sample, candidate keys).
3. **Detect quality issues**: duplicates, mixed types, out-of-range, orphan keys, non-midnight
   datetimes, high-cardinality columns. Tag each ERR / WARN / INFO.
4. **Determine grain** of each fact-like table; identify dimension candidates and natural keys.
5. **Map** each column to the business entity and metric operand it feeds.
6. **Recommend model shape**: dims vs facts, surrogate keys, conformed dims, columns to hide /
   `SummarizeBy = None`, partitioning candidates.
7. Output to `domains/<domain>/03-data-profile/` using
   [data-profile template](../../templates/data-profile.md).

## Done-when
Every metric operand resolves to a profiled column (or is flagged a gap); all ERR issues
resolved or explicitly accepted.

## Scripts
- `scripts/profile_table.py` — stdlib CSV column profiler (no dependencies).
