# Roadmap

Phase 0 (this repo) is **scaffolding**. The items below are mirrored as GitHub issues — filter by
the `roadmap` label. Milestones map to pipeline capability.

## Phase 0 — Scaffolding ✅ (this commit)
- Framework: pipeline, fleet, skills, standards, templates.
- Multi-domain structure: `_template`, banking (reference), retail, insurance.
- Tooling: stdlib validators + MCP notes. Docs + `.github` templates + CI.

## Phase 1 — Make it runnable
- [ ] **#runtime** Wire a concrete agent runtime (LangGraph or CrewAI) implementing the
      orchestrator-workers + evaluator-optimizer topology.
- [ ] **#agents** Author executable agent configs (YAML/`agents.yaml`+`tasks.yaml`) from the role specs.
- [ ] **#bpa-ci** Automate the Tabular Editor BPA gate in CI (severity ≥ 3 blocks).
- [ ] **#metric-validate** CI step validating every `metric-tree`/catalog against the JSON Schema.

## Phase 2 — Reference domain
- [ ] **#banking-migrate** Migrate a trimmed, teaching copy of the Eximbank PBIP into
      `domains/banking/01..06` following the six-stage structure.
- [ ] **#banking-trees** Publish the banking logic + metric trees as worked examples.

## Phase 3 — More domains
- [ ] **#retail** Build the retail sample end-to-end.
- [ ] **#insurance** Build the insurance sample end-to-end.

## Phase 4 — Hardening
- [ ] **#observability** Add tracing/observability (LangSmith / OpenTelemetry) to agent runs.
- [ ] **#hooks** Port the PostToolUse validator hook for live-editing safety.
- [ ] **#vpax** Integrate VertiPaq Analyzer stats into the data-profiler + BPA cardinality rules.

> Update this file and the matching issues together when scope changes.
