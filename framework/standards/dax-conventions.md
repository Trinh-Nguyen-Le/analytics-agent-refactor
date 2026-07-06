# DAX Coding Conventions (the SQLBI 10)

Source: [SQLBI DAX coding style](https://www.sqlbi.com/articles/dax-coding-style/) and Microsoft
Power BI guidance ([DAX variables](https://learn.microsoft.com/power-bi/guidance/dax-variables),
[column/measure references](https://learn.microsoft.com/power-bi/guidance/dax-column-measure-references),
[avoid FILTER as filter arg](https://learn.microsoft.com/power-bi/guidance/dax-avoid-avoid-filter-as-filter-argument)).

The `model-engineer` (via `model-handoff` → skills-for-fabric) loads this file before writing any measure; `qa-validator` enforces it
together with the [BPA gate](tabular-editor-bpa-rules.md).

---

## 1. Use VAR for every intermediate expression
Improves readability, enables debugging (swap `RETURN` for a var name), and evaluates each VAR once.

```dax
Sales YoY Growth % =
VAR SalesPriorYear =
    CALCULATE ( [Sales Amount], PARALLELPERIOD ( 'Date'[Date], -12, MONTH ) )
RETURN
    DIVIDE ( [Sales Amount] - SalesPriorYear, SalesPriorYear )
```

## 2. Fully qualify columns; never qualify measures
- ✅ `'Sales'[Quantity]` (column — table-prefixed)
- ✅ `[Sales Amount]` (measure — no prefix)
- ❌ `[Quantity]` (ambiguous column) · ❌ `Sales[Sales Amount]` (breaks if home table changes)

## 3. Use DIVIDE() not `/`
`DIVIDE ( n, d )` handles divide-by-zero gracefully; bare `/` errors or returns Infinity.

## 4. Use SELECTEDVALUE() not HASONEVALUE() + VALUES()
`SELECTEDVALUE ( 'Product'[Color], "Multiple" )` is cleaner and faster.

## 5. Prefer boolean filter args in CALCULATE over FILTER()
- ✅ `CALCULATE ( [Sales Amount], 'Product'[Color] = "Red" )`
- Use `FILTER()` **only** when the predicate references a measure, spans multiple tables, or needs
  nested CALCULATE. Wrap with `KEEPFILTERS()` when you must preserve existing context.

## 6. One function argument per line, 4-space indent
Follow the DAX Formatter standard. Open paren on the function line, each argument on its own line.

## 7. PascalCase measure names with spaces
`Sales Amount`, `Gross Margin %`, `Customer Count`. No abbreviations unless domain-standard.

## 8. Display folders on all measures
Group related measures: `Income Statement\`, `Balance Sheet\`, `KPIs\`, `Ratios\`.

## 9. FormatString required on every measure
e.g. `#,##0`, `0.00%`, `$ #,##0`, `#,##0;(#,##0)` for negatives.

## 10. Description required on every measure
A one-line business definition. Enforced by BPA metadata rule and the metric schema.

---

## Quick checklist (qa-validator)
- [ ] VARs used for repeated/intermediate logic
- [ ] Columns qualified, measures unqualified
- [ ] No bare `/`; DIVIDE used
- [ ] SELECTEDVALUE over HASONEVALUE+VALUES
- [ ] Boolean filter args (FILTER only when required)
- [ ] Formatted one-arg-per-line
- [ ] PascalCase name · displayFolder · description · formatString all set
