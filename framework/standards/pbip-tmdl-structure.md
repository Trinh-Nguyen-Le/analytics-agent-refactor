# PBIP / TMDL Structure

Source: [Power BI Projects (PBIP)](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)
and [TMDL overview](https://learn.microsoft.com/analysis-services/tmdl/tmdl-overview).

TMDL is the **canonical** semantic-model format in this repo: text-based, diff-reviewable, and
CI-friendly. The `model-engineer` authors TMDL via `model-handoff` (skills-for-fabric).

## Canonical folder layout
```
<Project>/
├── <Project>.pbip                       # entry point (open in Power BI Desktop)
├── <Project>.SemanticModel/
│   └── definition/
│       ├── model.tmdl
│       ├── relationships.tmdl
│       ├── expressions.tmdl             # Power Query (M) parameters / shared expressions
│       ├── functions.tmdl               # optional
│       ├── tables/
│       │   ├── DimDate.tmdl
│       │   ├── FactTransaction.tmdl
│       │   └── Metrics.tmdl             # central measure bucket
│       ├── cultures/en-US.tmdl          # optional
│       └── roles/<role>.tmdl            # RLS, optional
└── <Project>.Report/
    └── definition/                      # PBIR: pages/, report.json, version.json, theme
```

## TMDL syntax rules
- YAML-like **indentation** defines hierarchy; object type + name share a line:
  `table DimCustomer`, `measure 'Sales Amount'`.
- Names with spaces/dots/equals are **single-quoted**: `measure 'Net Interest Margin'`.
- A measure's expression follows on the same line or as an indented multi-line block.
- Immediate sub-properties: `formatString:`, `displayFolder:`, `description:`,
  `dataType:`, `summarizeBy:`, `isHidden:`.
- **One `.tmdl` file per table** — all its columns, measures, partitions, hierarchies inside.
- Relationships, expressions, cultures, and roles live in their own files.

## Source-of-truth rules
- **TMDL is the spec.** Commit it; review diffs.
- **MCP/live edits are transient** until saved back to TMDL in Power BI Desktop.
- Never hand-edit `LocalDateTable_*` / `DateTableTemplate_*` — Power BI manages them.

## Gitignore
- `*.abf`, `cache.abf`, `**/.pbi/localSettings.json`, `*.pbix`. Never commit raw data.
