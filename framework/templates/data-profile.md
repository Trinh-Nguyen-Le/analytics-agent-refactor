# Data Profile — <Domain>

> Stage 3 output. Profile sources, flag quality, determine grain, map fields to metrics.

## Source inventory
| Table | Rows | Columns | Grain | Role (dim/fact) |
|-------|-----:|--------:|-------|-----------------|
|  |  |  |  |  |

## Column profiles
> Generate with `framework/skills/data-profiling/scripts/profile_table.py`.

### <TableName>
| Column | Type | Null % | Distinct | Card. ratio | Candidate key | Min | Max | Quality |
|--------|------|-------:|---------:|------------:|:-------------:|-----|-----|---------|
|  |  |  |  |  |  |  |  | ERR/WARN/INFO |

## Quality issues
| Severity | Table.Column | Issue | Recommended action |
|----------|--------------|-------|--------------------|
| ERR |  |  |  |
| WARN |  |  |  |
| INFO |  |  |  |

## Field → entity / metric mapping
| Source column | Business entity | Metric operand(s) | Notes |
|---------------|-----------------|-------------------|-------|
|  |  |  |  |

## Recommended model shape
- Dimensions: <list>
- Facts (with grain): <list>
- Surrogate keys: <where needed>
- Hide + SummarizeBy None: <FK columns>
- Partitioning candidates: <tables > 25M rows>

## Coverage check
- [ ] Every metric operand from stage 2 resolves to a profiled column (or is a flagged gap)
- [ ] All ERR-level issues resolved or explicitly accepted
