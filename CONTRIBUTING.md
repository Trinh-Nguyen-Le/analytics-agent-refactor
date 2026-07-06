# Contributing

Thanks for helping build the Datapot Analytics Agent fleet. This guide covers the three most common
contributions: adding a **domain**, adding an **agent/skill**, and adding/updating a **standard**.

Read [AGENTS.md](AGENTS.md) first — it is the operating contract for this repo.

---

## Ground rules

- **Conventional Commits.** `feat:`, `fix:`, `docs:`, `perf:`, `refactor:`, `chore:`.
- **Specs and standards are the source of truth.** Code/artifacts follow them, not the reverse. If
  reality forces a change, update the standard in the same PR and note it in the decision log.
- **Validate before you push.** Run the relevant validator in [tooling/validators/](tooling/validators/).
- **No fake passes.** Don't stub data or skip checks to make CI green.

---

## Add a new domain

1. Open a **New domain** issue (`.github/ISSUE_TEMPLATE/new-domain.yml`) and fill every field.
2. Copy the scaffold:
   ```bash
   cp -r domains/_template domains/<domain-name>
   ```
3. Work the six stage folders in order, using the templates in
   [framework/templates/](framework/templates/):
   - `01-domain-analysis/` → logic tree + business-model canvas
   - `02-metrics/` → metric tree (`metric-tree.yaml`) validated against the metric schema
   - `03-data-profile/` → data profile + field→entity map
   - `04-transform/` → cleaned/Gold data + transforms log (delegated to skills-for-fabric)
   - `05-semantic-model/` → TMDL star schema + measures (delegated)
   - `06-report/` → PBIR pages + theme (delegated)
4. Register the domain in [domains/README.md](domains/README.md).
5. Gate every stage through [framework/standards/](framework/standards/).

---

## Add a new agent or skill

1. Add a role spec to [framework/fleet/](framework/fleet/) (`<agent>.md`) — describe its job,
   inputs, outputs, tools, and failure modes.
2. Add a skill folder under [framework/skills/](framework/skills/) with a `SKILL.md`
   (YAML frontmatter `name` + `description`, then instructions, resources, scripts).
3. Reference the skill from the relevant stage in [framework/pipeline/](framework/pipeline/).
4. Open a **New agent/skill** issue or PR linking the spec.

---

## Add or change a standard

1. Edit the relevant file in [framework/standards/](framework/standards/).
2. If it's machine-checkable, add/adjust a check in [tooling/](tooling/) and the CI workflow.
3. Document the rationale in the PR description.

---

## Pull requests

Use the [PR template](.github/PULL_REQUEST_TEMPLATE.md). Required: stages/agents affected, domain
tested, validator output, and any standard changes.
