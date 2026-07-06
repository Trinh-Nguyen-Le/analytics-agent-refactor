# Standards

Codified, machine- or review-checkable best practices. Every artifact the fleet produces must
satisfy the relevant standard. Agents load these as skill references; `qa-validator` enforces them.

| Standard | Applies to | Enforced by |
|----------|-----------|-------------|
| [naming-conventions.md](naming-conventions.md) | Tables, columns, measures, files, metrics | Review + BPA naming rules |
| [star-schema-rules.md](star-schema-rules.md) | Semantic model topology | Review + BPA |
| [dax-conventions.md](dax-conventions.md) | DAX measures (SQLBI 10) | Review + BPA |
| [tabular-editor-bpa-rules.md](tabular-editor-bpa-rules.md) | Whole model | BPA CLI (CI gate) |
| [pbip-tmdl-structure.md](pbip-tmdl-structure.md) | PBIP/TMDL file layout | Review + validators |
| [report-design-standards.md](report-design-standards.md) | PBIR report | Validators + review |
| [metric-definition-schema.json](metric-definition-schema.json) | Metric catalog entries | JSON Schema validation |

Sources: SQLBI DAX coding style, Microsoft Power BI guidance (star schema, DAX variables/references),
Tabular Editor / Microsoft Analysis-Services Best Practice Rules, and Microsoft TMDL/PBIP docs.
