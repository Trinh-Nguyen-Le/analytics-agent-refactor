# Metric Definition Schema (pointer)

The canonical schema lives at
[`framework/standards/metric-definition-schema.json`](../../../standards/metric-definition-schema.json).

Validate every catalog entry against it before hand-off. Example (Python):

```python
import json, jsonschema   # pip install jsonschema
schema = json.load(open("framework/standards/metric-definition-schema.json"))
metric = {
    "id": "net_interest_margin",
    "display_name": "Net Interest Margin",
    "definition": "Net interest income earned per unit of average earning assets.",
    "formula": "Net Interest Income / Average Earning Assets",
    "format_string": "0.00%",
    "owner": "CFO",
    "domain": "banking",
    "category": "profitability",
    "frequency": "monthly",
    "tier": "headline_kpi"
}
jsonschema.validate(metric, schema)   # raises on invalid
```

Do not duplicate the schema here — always read the canonical file so there is one source of truth.
