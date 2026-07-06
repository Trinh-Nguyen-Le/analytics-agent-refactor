---
name: metric-tree-design
description: >
  Convert a logic tree's driver leaves into a driver/metric tree and a formal, schema-validated
  metric catalog. Use after domain analysis, before any data profiling or DAX, to define exactly
  what will be measured and how.
---

# Metric Tree Design

## When to use
Stage 1 produced a MECE logic tree; you need to formalize the metrics it implies.

## Instructions
1. Build the **driver/metric tree** in `metric-tree.yaml`
   ([template](../../templates/metric-tree.yaml)) — each node a formula decomposing to atomic operands.
2. For each metric, write a catalog entry conforming to
   [`metric-definition-schema.json`](../../standards/metric-definition-schema.json):
   `id`, `display_name`, `definition`, `formula`, `format_string`, `owner`, `domain`, `category`,
   `frequency`, plus optional `dax_expression`, `tier`, `numerator_table`, `denominator_table`,
   `filters`, `target`, `parent_metric`.
3. **Validate** every entry against the canonical schema in `standards/`
   (see `references/metric-schema-usage.md`). Reject on any failure.
4. **Deduplicate** — one canonical definition per metric; reconcile naming with
   [naming conventions](../../standards/naming-conventions.md).
5. **Tier** metrics: `headline_kpi` / `supporting` / `diagnostic`.
6. Emit the **data dependencies** (tables/columns each metric needs) to brief stage 3.

## Done-when
100% schema-valid; every headline KPI traces through the tree to atomic, source-able operands.

## Resources
- `references/metric-schema-usage.md` — how to validate against the canonical schema in `standards/`.
