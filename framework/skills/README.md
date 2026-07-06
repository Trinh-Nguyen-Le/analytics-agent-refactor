# Skills

Each skill is a `SKILL.md` folder using the open Agent Skills format (YAML frontmatter `name` +
`description`, then instructions, resources, scripts). Skills use **progressive disclosure**: the
agent sees only `name` + `description` until a trigger matches, then loads the body, then loads
`references/` and `scripts/` on demand.

| Skill | Used by stage / agent |
|-------|-----------------------|
| [domain-analysis](domain-analysis/SKILL.md) | 1 · domain-analyst |
| [metric-tree-design](metric-tree-design/SKILL.md) | 2 · metric-architect |
| [data-profiling](data-profiling/SKILL.md) | 3 · data-profiler |
| [transform-handoff](transform-handoff/SKILL.md) | 4 · data-engineer → skills-for-fabric |
| [model-handoff](model-handoff/SKILL.md) | 5 · model-engineer → skills-for-fabric |
| [report-handoff](report-handoff/SKILL.md) | 6 · report-designer → skills-for-fabric |

**Consulting layer (1-3) vs delegators (4-6):** stages 1-3 are authored here; the `*-handoff`
skills are thin delegators that validate the [analytics-brief](../standards/analytics-brief-schema.json)
and hand execution to Microsoft's `skills-for-fabric`. See
[docs/integration-skills-for-fabric.md](../../docs/integration-skills-for-fabric.md).

Format reference: https://agentskills.io/ (adopted by Anthropic, Microsoft Agent Framework, CrewAI).
