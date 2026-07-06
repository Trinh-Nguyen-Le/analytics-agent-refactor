# Datapot Analytics Agent

> An end-to-end **analytics agent fleet** that takes a business domain from *first question* to
> *published Power BI report* — automating domain analysis, metric definition, data profiling,
> semantic modeling + DAX, and report/visual design, with best practices baked in at every stage.

**Status:** 🚧 Phase 0 — scaffolding. This repo currently ships the **framework, specs, standards,
templates, and sample-domain skeletons**. The executable runtime is tracked as follow-up issues
(see [docs/roadmap.md](docs/roadmap.md)).

Banking is the first reference domain; the framework is **multi-domain** by design (retail,
insurance, and more onboard through a single template + issue flow).

---

## Why this exists

Building a high-quality analytics product is a pipeline of distinct disciplines — management
consulting (logic trees), metric engineering, data analysis, semantic modeling, DAX, and report
UX. Each stage has its own best practices and failure modes. This repo encodes that pipeline as a
**fleet of specialized agents**, each owning one stage, coordinated by an orchestrator, and gated
by a QA/evaluator that enforces machine-checkable standards.

The design follows current (2024–2025) agent-engineering practice:

- **Orchestrator-workers + evaluator-optimizer** topology (Anthropic, *Building Effective Agents*).
- **Spec-driven**: every agent reads a ground-truth spec and a set of codified standards.
- **Progressive-disclosure skills** (`SKILL.md`) so agents load expertise only when needed.
- **Framework-agnostic**: agents are described in portable Markdown/YAML, runnable by Claude Code,
  CrewAI, LangGraph, or the Microsoft Agent Framework.

---

## The pipeline

```
 CONSULTING LAYER (authored here)                          EXECUTION (delegated → skills-for-fabric)
 1 Domain Analysis ─▶ 2 Metric Definition ─▶ 3 Data Profiling ─▶ 4 Clean & Transform ─▶ 5 Semantic Model ─▶ 6 Report & Visual
        the *-handoff skills validate one analytics-brief.yaml, then delegate stages 4-6
        QA / Evaluator (standards + BPA gate) runs after every stage · orchestrated end-to-end
```

| # | Stage | Owner agent | Primary output | Spec |
|---|-------|-------------|----------------|------|
| 1 | Business domain analysis | `domain-analyst` | MECE logic/issue tree, business-model canvas | [pipeline/01](framework/pipeline/01-domain-analysis.md) |
| 2 | Key metric definition | `metric-architect` | Driver/metric tree + metric catalog | [pipeline/02](framework/pipeline/02-metric-definition.md) |
| 3 | Data profiling & understanding | `data-profiler` | Data profile, field→entity map, quality flags | [pipeline/03](framework/pipeline/03-data-profiling.md) |
| 4 | Clean & transform *(delegated)* | `data-engineer` → skills-for-fabric | Cleaned/Gold data + transforms log | [skills/transform-handoff](framework/skills/transform-handoff/SKILL.md) |
| 5 | Semantic model + DAX *(delegated)* | `model-engineer` → skills-for-fabric | TMDL star schema + measures | [skills/model-handoff](framework/skills/model-handoff/SKILL.md) |
| 6 | Report + visual design *(delegated)* | `report-designer` → skills-for-fabric | PBIR pages, visuals, theme | [skills/report-handoff](framework/skills/report-handoff/SKILL.md) |
| × | QA / self-validation | `qa-validator` | Pass/fail against standards + BPA | [pipeline/README](framework/pipeline/README.md) |

Stages 1-3 (the consulting layer) are authored in this repo; stages 4-6 are thin delegators to
Microsoft's `skills-for-fabric`, connected by one validated `analytics-brief.yaml`. The orchestrator
decomposes a request, routes between stages, and runs the evaluator loop. See
[docs/architecture.md](docs/architecture.md) and [docs/integration-skills-for-fabric.md](docs/integration-skills-for-fabric.md).

---

## Dependency — skills-for-fabric (execution engine)

Stages 4-6 delegate execution to Microsoft's
[`skills-for-fabric`](https://github.com/microsoft/skills-for-fabric). It is **not copied** into this
repo; it is added as a **pinned git submodule** at `vendor/skills-for-fabric/` so it stays current
and maintainable (Microsoft owns and updates it).

**Set up once (maintainers):**
```bash
git submodule add https://github.com/microsoft/skills-for-fabric vendor/skills-for-fabric
git -C vendor/skills-for-fabric checkout <pinned-tag>   # e.g. v0.3.6
git commit -am "chore: pin skills-for-fabric submodule"
```

**Clone with the skills (everyone):**
```bash
git clone --recurse-submodules https://github.com/DatapotAnalytics/datapot-analytics-agent
# already cloned without the flag? then:
git submodule update --init --recursive
```

The `*-handoff` skills reference `vendor/skills-for-fabric/skills/…`; those paths resolve once the
submodule is initialized. Full mapping in
[docs/integration-skills-for-fabric.md](docs/integration-skills-for-fabric.md).

---

## Repository layout

```
datapot-analytics-agent/
├── AGENTS.md                 # Agent contract: mandatory rules, structure & operation guide
├── CLAUDE.md                 # Claude Code specifics (MCP, permissions) — defers to AGENTS.md
├── CONTRIBUTING.md           # How to add a domain / agent / standard
├── docs/                     # architecture, roadmap, glossary
├── framework/                # THE FLEET
│   ├── pipeline/             # 6 stage specs (inputs → outputs → gates)
│   ├── fleet/                # one role spec per agent
│   ├── skills/               # SKILL.md skills (progressive disclosure) + references/scripts
│   ├── standards/            # codified best practices (DAX, star schema, naming, BPA, schema)
│   └── templates/            # reusable artifact templates (canvas, metric tree, specs)
├── domains/                  # SAMPLE ANALYTICS — multi-domain
│   ├── _template/            # copy this to start a new domain (mirrors the 6 stages)
│   ├── banking/              # reference domain (links to the Eximbank PBIP reference impl)
│   ├── retail/               # placeholder
│   └── insurance/            # placeholder
├── tooling/                  # deterministic validators + MCP setup notes
│   ├── validators/           # stdlib PBIR/TMDL geometry + binding checks
│   └── mcp/                  # powerbi-modeling MCP setup & permission allowlist
└── vendor/
    └── skills-for-fabric/    # git submodule → Microsoft execution skills (see Dependency)
```

---

## Quickstart

### Use the fleet on a new domain

1. Read [AGENTS.md](AGENTS.md) and [docs/architecture.md](docs/architecture.md).
2. Copy the scaffold: `cp -r domains/_template domains/<your-domain>`.
3. Open a `new-domain` issue (`.github/ISSUE_TEMPLATE/new-domain.yml`) to register it.
4. Walk the 6 stages, each agent reading its spec in [framework/fleet/](framework/fleet/) and the
   matching skill in [framework/skills/](framework/skills/).
5. Gate every stage through the standards in [framework/standards/](framework/standards/).

### Validate Power BI artifacts

```bash
python tooling/validators/check_geometry.py <Report>/definition/pages
python tooling/validators/check_bindings.py <SemanticModel>/definition <Report>/definition/pages
```

Both are stdlib-only (no dependencies) and exit non-zero on hard errors — wire them into CI.

---

## Standards at a glance

| Standard | File |
|----------|------|
| Naming conventions (tables, columns, measures, files) | [standards/naming-conventions.md](framework/standards/naming-conventions.md) |
| Star-schema design rules | [standards/star-schema-rules.md](framework/standards/star-schema-rules.md) |
| DAX coding conventions (SQLBI 10) | [standards/dax-conventions.md](framework/standards/dax-conventions.md) |
| Tabular Editor BPA quality gate | [standards/tabular-editor-bpa-rules.md](framework/standards/tabular-editor-bpa-rules.md) |
| PBIP / TMDL structure | [standards/pbip-tmdl-structure.md](framework/standards/pbip-tmdl-structure.md) |
| Report & visual design | [standards/report-design-standards.md](framework/standards/report-design-standards.md) |
| Metric definition schema (JSON Schema) | [standards/metric-definition-schema.json](framework/standards/metric-definition-schema.json) |

---

## Roadmap

Phase 0 (this repo) is scaffolding. The executable runtime, BPA CI gate, banking PBIP migration,
and additional sample domains are tracked as issues — see [docs/roadmap.md](docs/roadmap.md) and the
repo's **Issues** tab (filter by the `roadmap` label).

---

## License

Proprietary — © Datapot Analytics. Internal use only. See [LICENSE](LICENSE).
