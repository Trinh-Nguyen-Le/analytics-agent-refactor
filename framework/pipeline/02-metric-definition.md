# Stage 2 — Key Metric Definition

> Owner: [`metric-architect`](../fleet/metric-architect.md) · Skill: [`metric-tree-design`](../skills/metric-tree-design/SKILL.md)

Convert the logic tree's driver leaves into a **formal, validated metric catalog** — the contract
between business intent and the semantic model.

## Trigger
Stage 1 produced a MECE logic tree with candidate drivers.

## Inputs
- Logic/issue tree from stage 1.
- Business-model canvas (for owners, frequencies, targets).

## Steps
1. **Build the driver/metric tree** — each node a formula, decomposing top metrics into operands
   down to atomic, source-able quantities. Example:
   `Net Interest Margin = Net Interest Income / Average Earning Assets`.
2. **Define each metric** against the schema
   ([metric-definition-schema.json](../standards/metric-definition-schema.json)):
   `id`, `display_name`, `definition`, `formula`, `dax_expression` (intent — finalized in stage 4),
   `format_string`, `owner`, `domain`, `category`, `frequency`, `numerator_table`,
   `denominator_table`, `filters`.
3. **Deduplicate & reconcile** — ensure one canonical definition per metric; resolve naming clashes.
4. **Prioritize** — tag headline KPIs vs. supporting/diagnostic metrics.
5. **Flag data dependencies** — what each metric needs, to brief stage 3.

## Output artifact
- A metric tree (`metric-tree.yaml`) — template:
  [templates/metric-tree.yaml](../templates/metric-tree.yaml).
- A metric catalog (one validated entry per metric) — template:
  [templates/measure-spec.md](../templates/measure-spec.md).
- Saved under `domains/<domain>/02-metrics/`.

## Standards
- Every metric **validates** against the metric definition JSON Schema.
- Metric names follow [naming-conventions.md](../standards/naming-conventions.md).
- Driver tree decomposition is MECE; each leaf maps to a source quantity.

## Done-when
`qa-validator` confirms 100% schema validity and that every headline KPI traces through the tree to
atomic, source-able operands. The catalog's data dependencies brief stage 3.
