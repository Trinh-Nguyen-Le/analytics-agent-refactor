# Report & Visual Design (reference spec — now stage 6, delegated)

> **Stage 6 (delegated).** Owner: [`report-designer`](../fleet/report-designer.md) · Skill:
> [`report-handoff`](../skills/report-handoff/SKILL.md) → skills-for-fabric `powerbi-report-planning`.
> This doc is retained as a **reference spec** for the target artifact; the build itself is delegated.
> See [docs/integration-skills-for-fabric.md](../../docs/integration-skills-for-fabric.md).

Design the **PBIR report** — pages, visuals, layout, and theme — that communicates the metrics
clearly, accessibly, and on a disciplined grid.

## Trigger
Stage 4 produced a validated semantic model with all catalog measures.

## Inputs
- The semantic model + measures (stage 4).
- The metric catalog with KPI prioritization (stage 2).
- Audience / use-case (executive overview vs. analyst drill-down).

## Steps
1. **Story & page plan** — map headline KPIs to an overview page, then diagnostic pages following
   the logic tree (one branch per page).
2. **Visual selection** — choose the right chart per question (trend → line, composition → stacked
   bar/100%, comparison → bar, distribution → histogram, relationship → scatter, part-to-whole →
   donut sparingly). Avoid chart types that mislead.
3. **Layout on a grid** — title bar, KPI strip, primary row, secondary row, footer; snap to a 4px
   grid; consistent margins and alignment.
4. **Theme** — a single JSON theme: brand palette, semantic colors (good/bad), typography, defaults.
5. **Interactions** — slicers, cross-filtering, drill-through, "edit interactions" where a slicer
   shouldn't affect a visual.
6. **Accessibility** — color-contrast, alt text, tab order, no color-only encoding.

## Output artifact
- A PBIR report under `domains/<domain>/06-report/` (pages, visuals, theme, version.json).
- Conforms to [report-design-standards.md](../standards/report-design-standards.md).

## Standards
- [report-design-standards.md](../standards/report-design-standards.md) — layout, color, charts, a11y.
- Geometry + bindings must pass the validators in [tooling/validators/](../../tooling/validators/).

## Done-when
`qa-validator` confirms:
- `check_geometry.py` is clean (no schema/geometry/type errors),
- `check_bindings.py` resolves every field reference against the model,
- each visual answers a question traceable to the logic tree.
