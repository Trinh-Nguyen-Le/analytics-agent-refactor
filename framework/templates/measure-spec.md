# Metric / Measure Spec — <Display Name>

> One per metric. The top block (catalog fields) must validate against
> [metric-definition-schema.json](../standards/metric-definition-schema.json). The DAX block is
> finalized in stage 4.

## Catalog entry
| Field | Value |
|-------|-------|
| `id` | `<snake_case_id>` |
| `display_name` | `<Display Name>` |
| `definition` | `<plain-language meaning>` |
| `formula` | `<business/math formula>` |
| `format_string` | `<e.g. 0.00%>` |
| `owner` | `<role>` |
| `domain` | `<banking|retail|insurance>` |
| `category` | `<profitability|liquidity|growth|risk|satisfaction>` |
| `frequency` | `<daily|monthly|quarterly|...>` |
| `tier` | `<headline_kpi|supporting|diagnostic>` |
| `numerator_table` | `<FactTable>` |
| `denominator_table` | `<FactTable or —>` |
| `filters` | `<list or —>` |
| `target` | `<value or —>` |
| `parent_metric` | `<parent id or null>` |

## DAX implementation (stage 4)
```dax
<Display Name> =
VAR _x = ...
RETURN
    DIVIDE ( ..., ... )
```

- `displayFolder`: `<folder>`
- `description`: `<one-line business definition>`
- `formatString`: `<e.g. 0.00%>`

## Validation
- [ ] Catalog entry validates against the metric schema
- [ ] DAX follows the [SQLBI 10](../standards/dax-conventions.md)
- [ ] Name follows [naming conventions](../standards/naming-conventions.md)
