# Naming Conventions

Consistent names make models self-documenting and BPA-checkable.

## Tables
- **Dimensions:** `Dim` + singular noun → `DimCustomer`, `DimProduct`, `DimDate`, `DimBranch`.
- **Facts:** `Fact` + business process → `FactTransaction`, `FactLoanOrigination`, `FactNPSSurvey`.
  Snapshot facts may use a descriptive name (e.g., `AccountSnapshots`).
- **Measure bucket:** a single `Metrics` table holds business measures.
- PascalCase, no spaces, no abbreviations in technical (model-facing) table names.

## Columns
- PascalCase, descriptive, no Hungarian prefixes: `CustomerName`, `OpenDate`, `BalanceAmount`.
- Foreign keys end in `Key` or `Id` and are hidden: `CustomerKey`, `BranchId`.
- Boolean/flag columns read as a predicate: `IsActive`, `IsDisbursed`.

## Measures
- **PascalCase with spaces**, business language: `Sales Amount`, `Net Interest Margin`,
  `Customer Count`, `NPS Score`. Ratios end in `%` where applicable: `Gross Margin %`.
- Group via `displayFolder`: `KPIs\`, `Ratios\`, `Income Statement\`.
- Every measure has `description` and `formatString` (see [dax-conventions.md](dax-conventions.md)).

## Metric IDs (catalog)
- `id` is `snake_case`, unique within a domain: `net_interest_margin`, `deposit_balance`.
- `display_name` is the measure's Title Case name.

## Files
- Repo docs/specs: `kebab-case.md`.
- TMDL tables: one file per table, named exactly as the table: `DimCustomer.tmdl`.
- Domains/skills folders: `kebab-case`.

## Do not
- Don't abbreviate inconsistently (`Cust` vs `Customer`).
- Don't put spaces in model-facing table/column names.
- Don't rename auto date tables (`LocalDateTable_*`, `DateTableTemplate_*`).
