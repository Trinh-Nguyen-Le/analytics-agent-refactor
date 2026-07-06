# Integration: datapot-analytics-agent × skills-for-fabric

> **Status: DRAFT for review.** This document proposes how the datapot consulting
> layer delegates technical execution to Microsoft's `skills-for-fabric`, instead
> of rebuilding it. Nothing here is wired into `AGENTS.md`/`CLAUDE.md` yet — the
> proposed edits are in [§6](#6-proposed-governance-edits).

## 1. The repositioning

Two repos, two layers, one pipeline:

- **datapot-analytics-agent = Consulting & Orchestration layer** (VN-localized).
  Owns the *human behavior* of building a report: what to ask, what to measure,
  how a local business reads the result. **This is our moat** — Microsoft has no
  equivalent of Stages 1-2.
- **skills-for-fabric = Execution engine.** Owns TMDL/DAX/PBIR mechanics, the
  modeling MCP, and Fabric publishing. Deep, official, actively maintained — so
  we **delegate, not duplicate**.

```
 Consulting layer (ours)                         Execution engine (Microsoft)
 ┌───────────────────────────────┐              ┌──────────────────────────────┐
 │ 1 domain-analysis     KEEP    │              │ dataflows / spark / medallion │
 │ 2 metric-tree-design  KEEP ★  │              │ semantic-model-authoring      │
 │ 3 data-profiling      KEEP    │   analytics  │ powerbi-report-planning       │
 │ 4 transform-handoff  NEW(thin)│  brief.yaml  │   → powerbi-report-design      │
 │      │  emits ───────────────────(contract)──▶   → powerbi-report-authoring   │
 │ 5 model-handoff      NEW(thin)│              │   → powerbi-report-management  │
 │ 6 report-handoff     NEW(thin)│              │ powerbi-modeling MCP          │
 └───────────────────────────────┘              └──────────────────────────────┘
```

## 2. Stage-by-stage decision

| Stage | Skill | Decision | Rationale |
|---|---|---|---|
| 1 | `domain-analysis` | **Keep + localize (VN)** | Our moat; no Microsoft equivalent |
| 2 | `metric-tree-design` | **Keep + localize (VN)** ★ | Our moat **and** it produces the handoff artifact |
| 3 | `data-profiling` | **Keep** | Emits `source_model` (+ quality flags) into the brief |
| 4 | **`transform-handoff`** (NEW) | **New thin delegator** | Clean & transform; delegates to `dataflows`/`spark`/`e2e-medallion` |
| 5 | `dax-authoring` → **`model-handoff`** | **Replace with thin delegator** | `semantic-model-authoring` is deeper |
| 6 | `report-design` → **`report-handoff`** | **Replace with thin delegator** | `powerbi-report-*` win decisively |

*Scope note: collect/ingest is intentionally out of scope — the framework
assumes the raw data already exists. `transform-handoff` covers only clean &
transform.*

The two former skills (`dax-authoring`, `report-design`) have been **removed**; `model-handoff`
and `report-handoff` replace them, and the `dax-author` fleet role was folded into `model-engineer`.

## 3. The handoff contract (the whole game)

Everything hinges on one artifact: **`analytics-brief.yaml`**, defined by
[framework/standards/analytics-brief-schema.json](../framework/standards/analytics-brief-schema.json)
and templated in
[framework/templates/analytics-brief.yaml](../framework/templates/analytics-brief.yaml).

- Stage 3 **emits** it; Stages 4-5 **consume** it. The execution layer never edits it.
- It **reuses** `metric-definition-schema.json` (via `$ref`) so the Stage 2
  catalog drops straight in — no second source of truth.
- Rule: **if the brief does not validate, do not hand off.** This is what keeps
  us from being tempted to rebuild Stages 4-5.

## 4. Field mapping (grounded in the real Microsoft shapes)

Verified against `skills-for-fabric/skills/powerbi-report-planning/SKILL.md`
(its `report-spec.md` output) and `semantic-model-authoring/SKILL.md`.

| analytics-brief field | Feeds | In skills-for-fabric |
|---|---|---|
| `audience.primary`, `audience.job_to_be_done`, `audience.tone` | report-spec Audience / Primary purpose / Tone (Round 1, pre-answered) | powerbi-report-planning |
| `narrative.core_story`, `narrative.key_questions[]` | report-spec Narrative + Page plan (Round 3) | powerbi-report-planning + -design |
| `narrative.key_questions[].suggested_archetype` | Page archetype routing | powerbi-report-design |
| `metrics[]` (catalog) | report-spec "Model requirements" (measures) + report metrics | semantic-model-authoring + planning |
| `source_model.facts` / `dimensions` / `relationships` / `grain` | Semantic model tables + relationships (Round 2 inventory) | semantic-model-authoring |
| `source_model.quality_flags[]` | Transform plan (what to clean) + report-spec "Data caveats" + planning "Risks" | transform-handoff + powerbi-report-planning |
| `transforms[]` | Clean & transform steps to apply (Power Query / Spark / medallion) | dataflows-authoring-cli / spark-authoring-cli / e2e-medallion-architecture |
| `locale.*` (language, currency_format, date_format) | Design identity: labels, format strings, theme | powerbi-report-design + semantic-model format strings |
| `theme.*` | Brand-forward design option | powerbi-report-design |
| `delivery.target`, `delivery.workspace` | Delivery target (Round 4) + publish | powerbi-report-management |

## 5. Wiring the dependency

**Decision (locked): Option A — git submodule, pinned.**

**Option A — git submodule (CHOSEN; pins a known-good version):**

```bash
cd datapot-analytics-agent
git submodule add https://github.com/microsoft/skills-for-fabric vendor/skills-for-fabric
git -C vendor/skills-for-fabric checkout <pinned-tag>   # e.g. v0.3.6
```

**Option B — sibling clone (what we have today):** reference
`../skills-for-fabric/`. Simpler, but the path is environment-specific and not
version-pinned.

The handoff skills reference `vendor/skills-for-fabric/...`; adjust the prefix if
you choose Option B.

## 6. Proposed governance edits

Add to `AGENTS.md` §5 (the fleet) — the two delegators and the delegation rule:

```markdown
| `model-handoff`  | 4 | Validate analytics-brief → delegate to skills-for-fabric semantic-model-authoring |
| `report-handoff` | 5 | Pre-fill report-spec from analytics-brief → delegate to skills-for-fabric powerbi-report-planning |

**Delegation rule:** Stages 1-3 are authored in this repo. Stages 4-5 are
DELEGATED to skills-for-fabric via a validated analytics-brief. Never author
TMDL/DAX/PBIR by hand when the execution skills are available.
```

Add to `CLAUDE.md` — where the execution layer lives + its MCP:

```markdown
## Execution layer (skills-for-fabric)
Stages 4-5 delegate to the skills under `vendor/skills-for-fabric/skills/`.
The `powerbi-modeling-mcp` server is provided by that repo's `powerbi-authoring`
plugin; see its `.mcp.json`. Preconditions for MCP-driven work are unchanged
(open the .pbip in Desktop first).
```

## 7. Phasing

1. **Wire it up** — add the submodule; keep this doc + the schema + template + two
   handoff skills (this draft). *Lowest risk; reversible.*
2. **Delegate** — accept `model-handoff`/`report-handoff`; delete the superseded
   `dax-authoring` and `report-design` skills.
3. **Localize** — build out the VN references in Stages 1-2 (the real long-term
   value and the course content).
4. **Gate** — point `qa-validator` at the execution layer's validators so
   end-to-end quality stays enforced.

## 8. Decisions & remaining questions

**Locked:**
- **Dependency:** git submodule, pinned (§5).
- **Brief scope:** **per-report** — one `analytics-brief.yaml` per report, mirroring
  the fabric-demo's `reports/NN-name/` pattern (not per-domain).

**Still open for review:**
- **Delete vs keep** the superseded `dax-authoring`/`report-design` skills in Phase 2?
- Should the brief carry a **page-level layout hint**, or leave 100% of layout to
  `powerbi-report-design` (current draft: we only hint `suggested_archetype`)?
