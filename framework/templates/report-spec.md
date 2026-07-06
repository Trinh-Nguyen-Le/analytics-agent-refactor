# Report Spec — <Domain>

> Stage 5 output. One row per page; one block per page detailing visuals.

## Audience & purpose
<Who reads this and what decisions it supports.>

## Canvas & theme
- Page size: `<1280×720 | 1920×1080>` · grid: 4px snap
- Theme: `<theme name>` — palette, semantic colors, typography

## Page plan
| # | Page | Logic-tree branch | Headline measures |
|---|------|-------------------|-------------------|
| 1 | Overview | (root KPIs) |  |
| 2 |  |  |  |

## Page detail — <Page name>
| Zone | Visual | Chart type | Measures / fields | Question answered |
|------|--------|-----------|-------------------|-------------------|
| KPI strip |  | Card |  |  |
| Primary row |  | Line |  |  |
| Secondary row |  | Bar |  |  |

## Interactions
- Slicers: <fields>
- Cross-filter / drill-through: <rules; Edit Interactions exclusions>

## Accessibility
- [ ] WCAG AA contrast · [ ] alt text · [ ] tab order · [ ] no color-only encoding

## Validation
- [ ] `check_geometry.py` clean
- [ ] `check_bindings.py` resolves all field references
- [ ] Every visual maps to a logic-tree question
