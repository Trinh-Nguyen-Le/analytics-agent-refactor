# `powerbi-modeling` MCP — Setup & Permissions

Microsoft's [`@microsoft/powerbi-modeling`](https://www.npmjs.com/package/@microsoft/powerbi-modeling-mcp)
MCP server lets an agent edit a **live** Power BI semantic model via the local Analysis Services
instance (`msmdsrv.exe`) that Power BI Desktop spawns. It is the primary ACI (agent-computer
interface) for stages 4 and 5 when working against a live model.

## Precondition (every session)
1. Open the target `*.pbip` in Power BI Desktop.
2. Confirm the processes are running:
   ```powershell
   Get-Process | Where-Object { $_.ProcessName -match 'PBI|msmdsrv' } |
       Select-Object ProcessName, Id, StartTime | Format-Table -AutoSize
   ```
3. Connect via `connection_operations`, then enumerate the model.

If Power BI Desktop is closed, every MCP call fails — open it first.

## Known issue (VS Code host)
`dax_query_operations` *Execute* can be gated inside the VS Code agent host (the elicitation prompt
isn't surfaced → auto-decline). Workaround: run the agent from a standalone PowerShell terminal for
DAX `Execute`-heavy work. `Validate` / `Help` still work in-host.

## Permission allowlist
To avoid prompts, allow these tool families (project-local `settings.local.json` or user-wide):

```json
{
  "permissions": {
    "allow": [
      "mcp__powerbi-modeling__connection_operations",
      "mcp__powerbi-modeling__database_operations",
      "mcp__powerbi-modeling__model_operations",
      "mcp__powerbi-modeling__table_operations",
      "mcp__powerbi-modeling__column_operations",
      "mcp__powerbi-modeling__measure_operations",
      "mcp__powerbi-modeling__relationship_operations",
      "mcp__powerbi-modeling__partition_operations",
      "mcp__powerbi-modeling__calculation_group_operations",
      "mcp__powerbi-modeling__calendar_operations",
      "mcp__powerbi-modeling__culture_operations",
      "mcp__powerbi-modeling__dax_query_operations",
      "mcp__powerbi-modeling__function_operations",
      "mcp__powerbi-modeling__named_expression_operations",
      "mcp__powerbi-modeling__object_translation_operations",
      "mcp__powerbi-modeling__perspective_operations",
      "mcp__powerbi-modeling__query_group_operations",
      "mcp__powerbi-modeling__security_role_operations",
      "mcp__powerbi-modeling__trace_operations",
      "mcp__powerbi-modeling__transaction_operations",
      "mcp__powerbi-modeling__user_hierarchy_operations"
    ]
  }
}
```

## Source-of-truth reminder
MCP edits are **live but transient** until saved in Power BI Desktop. TMDL remains canonical — save
after MCP iteration so the committed files stay in sync.
