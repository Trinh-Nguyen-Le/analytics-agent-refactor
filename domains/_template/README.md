# Domain: <name>

> Copy of `domains/_template`. Fill each stage folder in order. Gate every stage through
> [../../framework/standards/](../../framework/standards/) via `qa-validator`. Stages 1-3 are
> authored here; stages 4-6 delegate to skills-for-fabric via a validated analytics-brief.

## Stages
| # | Folder | Owner agent | Output |
|---|--------|-------------|--------|
| 1 | [01-domain-analysis/](01-domain-analysis/) | domain-analyst | Logic tree + canvas |
| 2 | [02-metrics/](02-metrics/) | metric-architect | Metric tree + catalog |
| 3 | [03-data-profile/](03-data-profile/) | data-profiler | Data profile + mapping |
| 4 | [04-transform/](04-transform/) | data-engineer → skills-for-fabric | Cleaned/Gold data + transforms log |
| 5 | [05-semantic-model/](05-semantic-model/) | model-engineer → skills-for-fabric | TMDL model + measures |
| 6 | [06-report/](06-report/) | report-designer → skills-for-fabric | PBIR report |

## Status
- [ ] 1 Domain analysis
- [ ] 2 Metric definition
- [ ] 3 Data profiling
- [ ] 4 Clean & transform
- [ ] 5 Semantic model + DAX
- [ ] 6 Report + visual
