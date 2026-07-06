# Domain: Banking

The **reference domain** for the fleet. A full Vietnamese banking analytics report (Eximbank
training) already exists as a Power BI Project and is the canonical worked example of all five
stages.

> **Reference implementation:** the Eximbank PBIP lives in the separate
> `DatapotAnalytics/datapot-bank-analytics-eximbank` repository — 11-table star schema (4 dims +
> 6 facts + `Metrics`), ~48 measures, a 7-page PBIR report, and stdlib validators. Migrating a
> trimmed, teaching-oriented copy into this folder (following the six-stage structure) is a tracked
> follow-up issue.

## What banking demonstrates
| Stage | Banking artifact (reference) |
|-------|------------------------------|
| 1 Domain analysis | Profitability / funding / credit / customer logic trees |
| 2 Metrics | NIM, deposit balance, loan origination, NPS, branch scorecard metrics |
| 3 Data profiling | 6 fact sources + dimension workbook profiled |
| 4 Semantic model + DAX | TMDL star schema, ~48 SQLBI-style measures |
| 5 Report | 7-page navy/amber themed PBIR on a 4px grid |

## Sample metric tree (illustrative)
See [../../framework/templates/metric-tree.yaml](../../framework/templates/metric-tree.yaml) — the
banking example block shows Net Interest Margin decomposed to interest income/expense drivers.

## Status
- [ ] Migrate trimmed reference model + report into `01..05` folders (follow-up issue)
