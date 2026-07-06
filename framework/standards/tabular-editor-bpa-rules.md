# Tabular Editor — Best Practice Analyzer (BPA) Quality Gate

The BPA is the machine-checkable quality gate for the semantic model. The fleet uses Microsoft's /
Tabular Editor's published rule set as the baseline.

- **Microsoft rules:** https://github.com/microsoft/Analysis-Services/tree/master/BestPracticeRules
- **Community rules:** https://github.com/TabularEditor/BestPracticeRules

> The full `BPARules.json` is **not vendored** here to avoid drift — pull the latest at CI time
> (see below). This doc summarizes the rules the fleet treats as blocking and how the gate runs.

## Severity policy
BPA rules carry severity 1–5. The fleet's gate:

| Severity | Meaning | Gate action |
|---------:|---------|-------------|
| 1–2 | Cosmetic / minor | Warn, don't block |
| **3–4** | Real performance/correctness risk | **Block merge** |
| **5** | Will cause errors | **Block merge** |

`qa-validator` fails stage 4 if any rule of **severity ≥ 3** fires.

## Rules the fleet especially enforces
**Performance**
- `AVOID_FLOATING_POINT_DATA_TYPES`
- `REMOVE_AUTO-DATE_TABLE` · `MODEL_SHOULD_HAVE_A_DATE_TABLE`
- `SNOWFLAKE_SCHEMA_ARCHITECTURE`
- `AVOID_EXCESSIVE_BI-DIRECTIONAL_OR_MANY-TO-MANY_RELATIONSHIPS`
- `LARGE_TABLES_SHOULD_BE_PARTITIONED`
- `SPLIT_DATE_AND_TIME`
- `ISAVAILABLEINMDX_FALSE_NONATTRIBUTE_COLUMNS`

**DAX expressions**
- Use `DIVIDE()` not `/` · avoid `FILTER()` as a filter arg when a boolean suffices
- Use `SELECTEDVALUE()` not `HASONEVALUE()` + `VALUES()` · use `VAR` for repeated expressions

**Metadata**
- `SummarizeBy` set appropriately · display folders present · descriptions present on measures

## Running the gate (CI)
Requires Tabular Editor CLI (TE2 free or TE3) and, for cardinality-aware rules, a VPAX from
[VertiPaq Analyzer](https://github.com/sql-bi/VertiPaq-Analyzer).

```powershell
# Pseudo-CI step — pull latest rules, then analyze the model
TabularEditor.exe "<model>.SemanticModel" -A "BPARules.json" -V
```

If Tabular Editor isn't available in CI, the stdlib validators in
[../../tooling/validators/](../../tooling/validators/) still gate report geometry and bindings, and
`qa-validator` reviews the model against this doc manually. Automating the BPA CLI step is a
tracked follow-up issue.
