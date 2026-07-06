# How the framework works — an agent's run, step by step

> A plain-language walkthrough of the datapot-analytics-agent framework and how an
> agent behaves *inside* each skill. Companion to
> [integration-skills-for-fabric.md](integration-skills-for-fabric.md).

---

## Part A — The framework (the static picture)

Four building blocks work together, coordinated by an orchestrator and checked by
a QA gate.

| Block | What it is | Example |
|-------|-----------|---------|
| **Agent** | A worker with one job | `metric-architect` |
| **Skill** | The instruction manual the agent reads to do that job | `metric-tree-design/SKILL.md` |
| **Standard** | The rulebook the output must pass | `dax-conventions.md` |
| **Brief** | The form that carries data between stages | `analytics-brief.yaml` |

```
orchestrator  ──routes──▶  [agent + skill]  ──output──▶  qa-validator (gate)  ──▶  next stage
                                 │ reads
                                 ├─ SKILL.md      (the steps)
                                 ├─ references/   (loaded only when needed)
                                 └─ standards/    (the rules to pass)
```

Two layers, one pipeline:

- **Consulting layer (ours, Stages 1-3)** — the thinking: what to ask, what to
  measure, how a local (VN) business reads the result.
- **Delegators (ours, thin, Stages 4-6)** — `transform-handoff`, `model-handoff`,
  `report-handoff`: they translate the brief into Microsoft's inputs and hand off.
- **Execution engine (Microsoft skills-for-fabric)** — the building: clean &
  transform, TMDL/DAX/PBIR mechanics, the modeling MCP, Fabric publishing.

The layers meet at one file: **`analytics-brief.yaml`** (the contract).

---

## Part B — How an agent works *inside any single skill* (the repeating loop)

Every stage follows the **same 6-move loop**. This is the core answer to "how
does the agent work during the skills":

1. **Trigger match** — the orchestrator sees the request fits a skill's
   `description`, so it loads that `SKILL.md`.
2. **Confirm** — the agent reads the `When to use` section to check the skill
   really applies.
3. **Execute** — it follows the numbered `Instructions`, one by one.
4. **Progressive disclosure** — it opens a `references/` file or runs a
   `scripts/` file **only when a step needs it** (stays focused, not buried in docs).
5. **Write output** — it fills its section of `analytics-brief.yaml`
   (or produces the stage artifact).
6. **Done-when gate** — it checks the skill's `Done-when` conditions;
   `qa-validator` verifies against the `standards/`. Only on a pass does the
   orchestrator move to the next stage.

That loop runs six times — once per stage.

---

## Part C — A live run, stage by stage

**Business request:** *"I want a report on branch and channel performance."*

### Stage 1 — `domain-analysis` (agent: `domain-analyst`)
- **Trigger:** new analytics build → loads `domain-analysis/SKILL.md`.
- **Does:** breaks the vague request into a MECE logic tree ("what drives branch
  performance? → volume, service quality, digital adoption…"). May ask the
  builder a few questions here.
- **Loads on demand:** `references/mece-issue-trees.md`.
- **Writes:** `narrative:` (story + `key_questions`) into the brief.
- **Gate:** every branch is MECE; each leaf is a measurable driver.

⬇

### Stage 2 — `metric-tree-design` (agent: `metric-architect`)
- **Trigger:** logic tree exists → loads `metric-tree-design/SKILL.md`.
- **Does:** turns each driver into a concrete metric (name, formula, format, owner).
- **Loads on demand:** `metric-definition-schema.json` to validate each metric.
- **Writes:** `metrics:` (the catalog) into the brief.
- **Gate:** 100% of metrics validate against the schema. *(machine-checked)*

⬇

### Stage 3 — `data-profiling` (agent: `data-profiler`)
- **Trigger:** metrics defined → loads `data-profiling/SKILL.md`.
- **Does:** inspects the actual data files; finds facts, dimensions, grain, quality issues.
- **Loads on demand:** runs `scripts/profile_table.py` on the raw data.
- **Writes:** `source_model:` (incl. `quality_flags`) into the brief.
- **Gate:** the whole `analytics-brief.yaml` validates against
  `analytics-brief-schema.json`.

⬇

### Stage 4 — `transform-handoff` (agent: `data-engineer`) — clean & transform
- **Trigger:** profiler raised quality flags → loads `transform-handoff/SKILL.md`.
- **Does:** turns each `quality_flag` into a fix (dedupe, cast types, filter test
  rows, conform grain), then **invokes** Microsoft's data-engineering skills. It
  does **not** write Power Query / Spark itself.
- **Delegates to:** `dataflows-authoring-cli` (Power Query),
  `spark-authoring-cli`, or `e2e-medallion-architecture` (Bronze→Silver→Gold).
- **Writes:** `transforms:` into the brief + repoints `source_model` at the clean
  output. **← the brief is now complete and points at clean data.**
- **Gate:** every `ERR` flag resolved; clean data matches the declared grain.
- *Skippable:* if profiling found no issues, record `transforms: []` and move on.
- *Scope note:* collect/ingest is out of scope — raw data is assumed to exist.

⬇  *(the brief crosses from our layer to Microsoft's execution engine)*

### Stage 5 — `model-handoff` (agent: `model-engineer`)
- **Trigger:** valid brief + clean data → loads `model-handoff/SKILL.md`.
- **Does:** reads `metrics:` + `source_model:`, maps them onto Microsoft's inputs,
  then **invokes** `semantic-model-authoring`. It does **not** build TMDL itself.
- **Delegates to:** Microsoft's skill (modeling MCP, DAX patterns, TMDL mechanics).
- **Gate:** every metric became a real measure; Microsoft's BPA check passes.

⬇

### Stage 6 — `report-handoff` (agent: `report-designer`)
- **Trigger:** model built → loads `report-handoff/SKILL.md`.
- **Does:** reads `narrative:` + `metrics:` + `locale:`, **pre-fills** Microsoft's
  `report-spec`, then invokes `powerbi-report-planning`.
- **Delegates to:** Microsoft's planning → design → authoring → management chain.
- **One human pause:** the planner stops once — *"Approve this spec?"* — then
  builds the PBIR report.
- **Gate:** report opens; every page traces to a `key_question`; validation passes.

⬇

### Result
A finished, VN-localized Power BI report — the technical work done by Microsoft's
engine, the *thinking* done by our consulting layer.

---

## Part D — Who answers the questions, and when

- The questions are asked **once, up front**, during Stages 1-3, to **the builder**
  (the analyst driving the agent) — never to the report's business audience.
- Because the answers live in `analytics-brief.yaml`, Stages 4-5 run with **no
  further popups**; Microsoft's planner only stops at the single approval gate.
- The brief can be filled three ways: (A) you provide the info up front, (B) the
  Stage 1-3 agents interview you, or (C) hybrid — you give what you know, the
  agent asks for the gaps.

---

## Part E — Why this is a *framework*, not just a script

1. **A Done-when gate on every stage** — nothing advances until its output
   provably passes the standards. Reliable and reusable across any domain
   (banking today, retail tomorrow — same machinery).
2. **The brief as the single contract** — every stage reads/writes one validated
   file, so you can swap any agent (or even Microsoft's engine) without breaking
   the others. The pieces stay independent.
