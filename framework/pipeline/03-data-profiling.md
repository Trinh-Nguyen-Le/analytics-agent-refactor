# Stage 3 — Data Profiling & Data Understanding

> Owner: [`data-profiler`](../fleet/data-profiler.md) · Skill: [`data-profiling`](../skills/data-profiling/SKILL.md)

Understand the raw data well enough to model it: what tables and fields exist, their quality, their
grain, and how they map to the business entities and metrics defined upstream.

## Trigger
Stage 2 produced a metric catalog with data dependencies.

## Inputs
- Source data (CSV/Excel/database extracts/Power Query previews).
- Metric catalog (so profiling targets the fields the metrics actually need).

## Steps
1. **Inventory** every source table: name, row count, columns, types.
2. **Profile each column**: cardinality, null %, min/max/range, distinct sample values, distribution
   shape, candidate keys. (See `scripts/profile_table.py` in the skill.)
3. **Detect quality issues**: duplicates, mixed types, out-of-range values, orphaned keys, datetime
   columns with non-midnight times, high-cardinality columns that threaten model size.
4. **Determine grain** of each fact-like table; identify dimension candidates and natural keys.
5. **Map fields → business entities & metrics**: which column feeds which metric operand.
6. **Recommend model shape**: dims vs facts, surrogate keys, conformed dimensions, partitioning
   candidates (>25M rows), columns to hide / set `SummarizeBy = None`.

## Output artifact
- A data profile report — template: [templates/data-profile.md](../templates/data-profile.md).
- A field→entity/metric mapping table.
- Saved under `domains/<domain>/03-data-profile/`.

## Standards
- Every metric operand from stage 2 must resolve to a profiled source column (or be flagged as a gap).
- Quality flags use a consistent severity (ERR / WARN / INFO).
- Column statistics are VPAX-compatible where possible (feeds BPA rules in stage 4).

## Done-when
`qa-validator` confirms full coverage of the metric catalog's data dependencies and that all ERR-level
quality issues are either resolved or explicitly accepted. The mapping briefs stage 4.
