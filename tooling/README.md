# Tooling

Deterministic, dependency-light helpers the fleet and CI use to gate quality.

| Folder | What |
|--------|------|
| [validators/](validators/) | Stdlib PBIR/TMDL geometry + binding checks |
| [mcp/](mcp/) | `powerbi-modeling` MCP setup + permission allowlist |

Validators are stdlib-only Python (no install) and exit non-zero on hard errors — safe to wire into
CI. The BPA model gate (Tabular Editor CLI) is a tracked follow-up; see
[../framework/standards/tabular-editor-bpa-rules.md](../framework/standards/tabular-editor-bpa-rules.md).
