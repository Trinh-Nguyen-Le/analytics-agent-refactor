# Star-Schema Design Rules

Source: [Microsoft Power BI star-schema guidance](https://learn.microsoft.com/power-bi/guidance/star-schema)
and Tabular Editor / Analysis-Services Best Practice Rules.

The `model-engineer` agent follows these before any DAX is written; `qa-validator` checks topology.

## Topology
1. **Star, not snowflake.** Dimensions connect directly to facts. The BPA
   `SNOWFLAKE_SCHEMA_ARCHITECTURE` rule flags any table that is both the *from* and *to* side of
   relationships. Denormalize snowflaked dimensions.
2. **Dimensions filter/group; facts summarize.** Don't mix the two roles in one table.
3. **One grain per fact table.** Never mix grains (e.g., transaction lines and daily snapshots) in
   the same fact.
4. **Surrogate integer keys** for dimension primary keys, not natural/business keys.
5. **Single-direction relationships** (one-to-many, dimension→fact). Bi-directional or many-to-many
   must be justified in the model decision log; the BPA flags excessive bidi (> ~30%).
6. **Role-playing dimensions** (e.g., multiple dates) via inactive relationships +
   `USERELATIONSHIP()`, not duplicate dimension tables.
7. **Junk dimensions** for low-cardinality flags/status columns grouped together.

## Date dimension
- A dedicated Date table marked **Mark as Date Table** with `DataCategory = Time`.
- Disable auto date/time. Remove `DateTableTemplate_*` and `LocalDateTable_*` (BPA
  `REMOVE_AUTO-DATE_TABLE`, `MODEL_SHOULD_HAVE_A_DATE_TABLE`).
- A single contiguous date column as the key.

## Columns & types
- **Hide foreign-key columns** and set `SummarizeBy = None`.
- **Avoid floating-point** data types; use Int64 / Decimal (BPA `AVOID_FLOATING_POINT_DATA_TYPES`).
- Set `IsAvailableInMDX = false` on hidden non-attribute columns.
- **Split date and time** when datetime columns carry non-midnight times (BPA `SPLIT_DATE_AND_TIME`).
- **Partition large tables** (> ~25M rows) (BPA `LARGE_TABLES_SHOULD_BE_PARTITIONED`).

## Checklist (qa-validator)
- [ ] No snowflakes · [ ] one grain per fact · [ ] surrogate keys
- [ ] single-direction relationships (bidi justified) · [ ] marked Date table, auto date/time off
- [ ] FK columns hidden + SummarizeBy None · [ ] no floating-point keys/measures
