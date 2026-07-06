# Glossary

| Term | Meaning |
|------|---------|
| **Agent fleet** | The set of specialized agents that together run the analytics pipeline. |
| **Orchestrator-workers** | Topology where a supervisor decomposes work and delegates to specialist workers. |
| **Evaluator-optimizer** | A generator agent paired with a critic agent that loops until quality passes. |
| **MECE** | Mutually Exclusive, Collectively Exhaustive — the property a good issue tree has at each level. |
| **Logic / issue tree** | Qualitative hierarchical decomposition of a business question. |
| **Driver / metric tree** | Quantitative tree where each node is a formula decomposing a metric into operands. |
| **Metric catalog** | The formal, schema-validated list of metric definitions for a domain. |
| **Star schema** | Dimensional model: fact tables surrounded by dimension tables. |
| **Grain** | The level of detail of one row in a fact table. |
| **Conformed dimension** | A dimension shared consistently across multiple facts. |
| **Surrogate key** | An integer key for a dimension, independent of business/natural keys. |
| **TMDL** | Tabular Model Definition Language — the text, canonical semantic-model format. |
| **PBIP** | Power BI Project — the folder-based, source-control-friendly Power BI format. |
| **PBIR** | Power BI Report definition (pages/visuals/theme) inside a PBIP. |
| **DAX** | Data Analysis Expressions — the formula language for Power BI measures. |
| **Measure** | A DAX calculation evaluated in filter context (vs. a stored column). |
| **BPA** | Best Practice Analyzer (Tabular Editor) — rule engine that flags model issues by severity. |
| **VPAX** | VertiPaq Analyzer export of model storage statistics (cardinality, sizes). |
| **MCP** | Model Context Protocol — how the agent talks to the live Power BI model. |
| **SKILL.md** | A progressive-disclosure agent-skill file (frontmatter + instructions + resources). |
| **AGENTS.md** | Repo-root contract describing rules, structure, and operations for agents. |
