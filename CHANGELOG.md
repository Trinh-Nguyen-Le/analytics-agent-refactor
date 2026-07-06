# Changelog

All notable changes to this project are documented here. Format loosely follows
[Keep a Changelog](https://keepachangelog.com/); the project uses Conventional Commits.

## [Unreleased]

### Changed
- **Refactor: consulting layer + skills-for-fabric delegation.** Repositioned the fleet as a
  consulting/orchestration layer on top of Microsoft's `skills-for-fabric` execution engine.
  Pipeline is now **6 stages** (added stage 4 Clean & Transform). Stages 4-6 are thin delegators
  connected by one validated handoff contract, `analytics-brief.yaml`.

### Added
- **Handoff contract** — `framework/standards/analytics-brief-schema.json` (reuses
  `metric-definition-schema.json` via `$ref`) + `framework/templates/analytics-brief.yaml`.
- **Delegator skills** — `framework/skills/transform-handoff`, `model-handoff`, `report-handoff`.
- **New agent role** — `framework/fleet/data-engineer.md` (stage 4).
- **Docs** — `docs/integration-skills-for-fabric.md` (architecture + field mapping) and
  `docs/how-the-agent-works.md` (step-by-step run).

### Removed
- **Superseded skills** — `framework/skills/dax-authoring` and `report-design` (replaced by
  `model-handoff` and `report-handoff`); `framework/fleet/dax-author.md` (DAX now delegated).

### Added (earlier)
- **Phase 0 scaffolding** — framework (pipeline, fleet, skills, standards, templates), multi-domain
  structure (`_template`, banking, retail, insurance), tooling (validators + MCP notes), docs
  (architecture, roadmap, glossary), and repo meta files (AGENTS.md, CLAUDE.md, CONTRIBUTING.md,
  issue/PR templates, CI workflow).
