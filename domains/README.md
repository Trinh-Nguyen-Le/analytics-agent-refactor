# Domains

Sample analytics, one folder per business domain. The framework is **multi-domain**: every domain
follows the same six-stage pipeline and the same standards. Banking is the first reference domain.

## Registry
| Domain | Status | Notes |
|--------|--------|-------|
| [banking](banking/) | 🔵 Reference | Eximbank PBIP is the reference implementation (separate repo) |
| [retail](retail/) | ⚪ Placeholder | Onboarding via `new-domain` issue |
| [insurance](insurance/) | ⚪ Placeholder | Onboarding via `new-domain` issue |
| [_template](_template/) | — | Copy this to start a new domain |

## Add a domain
1. `cp -r _template <domain-name>`
2. Open a **New domain** issue (`.github/ISSUE_TEMPLATE/new-domain.yml`).
3. Work the six stage folders in order; gate each through [../framework/standards/](../framework/standards/).
4. Add a row to the registry above.

## Per-domain folder shape (from `_template`)
```
<domain>/
├── 01-domain-analysis/   logic tree + business-model canvas
├── 02-metrics/           metric-tree.yaml + metric catalog
├── 03-data-profile/      data profile + field→entity map
├── 04-transform/         cleaned/Gold data + transforms log (delegated)
├── 05-semantic-model/    TMDL star schema + measures (delegated)
└── 06-report/            PBIR pages + theme (delegated)
```
