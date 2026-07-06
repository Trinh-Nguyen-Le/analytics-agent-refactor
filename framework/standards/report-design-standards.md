# Report & Visual Design Standards

How the `report-designer` agent builds PBIR reports that are clear, consistent, and accessible.
Sources: data-visualization best practice + Microsoft Power BI report-design guidance.

## Layout — grid discipline
- Design on a fixed canvas (e.g., 1280×720 or 1920×1080) with a **4px snap grid** (8px alignment).
- Standard zones per page: **Title bar** (title left, slicers right) → **KPI strip** (cards) →
  **Primary row** (main visuals) → **Secondary row** (supporting) → **Footer** (hint/source).
- Consistent margins, gutters, and visual heights across pages. Align everything.

## Story & page plan
- Page 1 = executive overview (headline KPIs from the metric catalog).
- Following pages mirror the **logic tree** — one diagnostic branch per page.
- Each visual answers one question traceable back to the tree.

## Chart-to-question mapping
| Question type | Use | Avoid |
|---------------|-----|-------|
| Trend over time | Line / area | Bar with many categories |
| Comparison across categories | Bar / column | Pie with > 3 slices |
| Composition / part-to-whole | Stacked or 100% bar; donut sparingly | 3D, exploded pie |
| Distribution | Histogram / box | — |
| Relationship | Scatter | — |
| Single value vs target | KPI card / gauge | — |
- Don't dual-axis series of wildly different magnitudes (misleads). Don't use color-only encoding.

## Theme
- One JSON theme: brand palette + **semantic colors** (good = green, bad = red, neutral = gray),
  typography scale, and default visual properties. Apply consistently; no ad-hoc per-visual colors.

## Interactions
- Configure slicers and cross-filtering deliberately; use **Edit interactions** to stop a slicer
  affecting a visual it shouldn't. Use drill-through for detail pages.

## Accessibility
- Sufficient color contrast (WCAG AA); never encode meaning by color alone.
- Alt text on visuals; sensible tab order; readable font sizes (≥ 9pt, body ≥ 10–12pt).

## Validation (qa-validator)
- [ ] `check_geometry.py` clean (schema/geometry/types)
- [ ] `check_bindings.py` resolves all field references to the model
- [ ] Every visual maps to a logic-tree question · consistent theme · a11y checks pass
