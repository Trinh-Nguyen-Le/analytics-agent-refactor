# CLAUDE.md — Claude Code specifics

This file covers **Claude Code / `powerbi-modeling` MCP** specifics only. For the agent contract,
pipeline, standards, and structure, read [AGENTS.md](AGENTS.md) first — it governs everything here.

> Precedence: where this file and AGENTS.md overlap, AGENTS.md wins for *what* to do; this file
> only adds *how* to do it inside Claude Code.

---

## Execution layer (skills-for-fabric)

Stages 4-6 delegate to Microsoft's `skills-for-fabric` (add as a git submodule at
`vendor/skills-for-fabric/`, or reference a sibling clone):
- Stage 4 clean & transform → `dataflows-authoring-cli` / `spark-authoring-cli` / `e2e-medallion-architecture`.
- Stage 5 semantic model → `semantic-model-authoring` (drives the `powerbi-modeling` MCP below).
- Stage 6 report → `powerbi-report-planning` (→ design / authoring / management).

The `*-handoff` skills in this repo validate the `analytics-brief.yaml` and invoke these. Full
mapping in [docs/integration-skills-for-fabric.md](docs/integration-skills-for-fabric.md).

---

## Working with a live Power BI model

The semantic-model and report stages can be driven against a live Analysis Services instance via
Microsoft's `@microsoft/powerbi-modeling` MCP server (the same one used in the Eximbank reference
project). See [tooling/mcp/powerbi-modeling.md](tooling/mcp/powerbi-modeling.md) for setup and the
permission allowlist.

**Precondition for every MCP-driven session:**

1. Open the target `*.pbip` in Power BI Desktop.
2. Confirm `PBIDesktop.exe` + `msmdsrv.exe` are running:
   ```powershell
   Get-Process | Where-Object { $_.ProcessName -match 'PBI|msmdsrv' } |
       Select-Object ProcessName, Id, StartTime | Format-Table -AutoSize
   ```
3. Connect via `connection_operations`, then enumerate the model.

If Power BI Desktop is closed, every MCP call fails — open it first instead of debugging the MCP.

**Known issue:** the MCP `dax_query_operations` *Execute* sub-operation can be gated inside the
VS Code agent host (elicitation prompt not surfaced → auto-decline). Workaround: run the agent from
a standalone PowerShell terminal for DAX `Execute`-heavy work. `Validate` / `Help` still work.

---

## Source-of-truth rules

- **TMDL files are canonical** and diff-reviewable. Treat them as the spec.
- **MCP edits are live but transient** until saved in Power BI Desktop. Use MCP for exploration,
  DAX testing, fast measure iteration, and refresh; save afterward so TMDL stays in sync.
- For irreversible changes (delete table, drop measure, alter relationship) — propose first.

---

## Conventions

- New measures always carry `displayFolder`, `description`, and `formatString`.
- Don't edit `LocalDateTable_*` / `DateTableTemplate_*` TMDL — Power BI manages them.
- Treat a `Metrics` table as the central measure bucket unless a measure clearly belongs to a fact.
- All file paths in agent output use Markdown links relative to the repo root.

---

## Validators (run before declaring a stage done)

```bash
python tooling/validators/check_geometry.py <Report>/definition/pages
python tooling/validators/check_bindings.py <SemanticModel>/definition <Report>/definition/pages
```
