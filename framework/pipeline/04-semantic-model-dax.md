# Semantic Model + DAX (reference spec — now stage 5, delegated)

> **Stage 5 (delegated).** Owner: [`model-engineer`](../fleet/model-engineer.md) · Skill:
> [`model-handoff`](../skills/model-handoff/SKILL.md) → skills-for-fabric `semantic-model-authoring`.
> This doc is retained as a **reference spec** for the target artifact (star schema + DAX measures);
> the build itself is delegated. See [docs/integration-skills-for-fabric.md](../../docs/integration-skills-for-fabric.md).

Build the **star-schema semantic model as TMDL** and author the **DAX measures** that implement the
metric catalog, following SQLBI conventions and passing the Tabular Editor BPA gate.

## Trigger
Stage 3 produced a data profile + field→entity mapping with full metric coverage.

## Inputs
- Data profile and field→entity/metric mapping (stage 3).
- Metric catalog with intended formulas (stage 2).

## Steps

### 4a — Model engineering (`model-engineer`)
1. Design the **star schema**: dimensions (filtering/grouping) and facts (summarization), one grain
   per fact, surrogate integer keys, conformed dimensions.
2. Author as **TMDL** (`definition/tables/Dim*.tmdl`, `Fact*.tmdl`, `Metrics.tmdl`,
   `relationships.tmdl`, `expressions.tmdl`).
3. Configure: mark Date table (`DataCategory = Time`), disable auto date/time, hide FK columns and
   set `SummarizeBy = None`, single-direction relationships (justify any bidi), correct data types
   (avoid floating point), partition large tables.

### DAX authoring (delegated → skills-for-fabric `semantic-model-authoring`)
4. Implement each catalog metric as a measure in the `Metrics` table, following all 10
   [DAX conventions](../standards/dax-conventions.md): VAR for intermediates, DIVIDE() not `/`,
   qualified columns / unqualified measures, boolean filter args, SELECTEDVALUE(), one arg per line.
5. Set `displayFolder`, `description`, `formatString` on **every** measure.
6. Validate each measure (syntax + result sanity) before moving on.

## Output artifact
- A TMDL semantic model under `domains/<domain>/05-semantic-model/`.
- Conforms to [pbip-tmdl-structure.md](../standards/pbip-tmdl-structure.md).

## Standards
- [star-schema-rules.md](../standards/star-schema-rules.md) — topology, grain, keys.
- [dax-conventions.md](../standards/dax-conventions.md) — the SQLBI 10.
- [tabular-editor-bpa-rules.md](../standards/tabular-editor-bpa-rules.md) — quality gate.
- [naming-conventions.md](../standards/naming-conventions.md).

## Done-when
`qa-validator` confirms the model passes star-schema rules and **no BPA rule of severity ≥ 3 fires**,
and every metric in the catalog has a corresponding, validated measure. Hands the model to stage 5.
