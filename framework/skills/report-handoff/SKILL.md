---
name: report-handoff
description: >-
  Delegate report + visual construction to the skills-for-fabric
  `powerbi-report-planning` skill (which in turn drives design, authoring, and
  management). Use at Stage 5, once an approved analytics-brief and a built
  semantic model exist. This skill does NOT author PBIR or design layouts — it
  pre-fills the planner's report-spec from the analytics-brief so the human
  clarification rounds become confirmations, then hands off. Triggers:
  "build the report", "create the dashboard", "turn the brief into pages".
---

# Report Handoff — Stage 5 delegator

> **Design principle:** we do **not** rebuild report planning/design/authoring.
> Microsoft's `powerbi-report-*` skills are far deeper. Our value is that the
> analytics-brief has *already answered* most of the planner's clarification
> rounds — so delegation is fast and localized (VN) by construction. This skill
> replaces the former `report-design` skill.

## When to use

At Stage 5, after `model-handoff` produced the semantic model and the
`analytics-brief.yaml` is validated. Use this to produce a PBIR report.

## Instructions

1. **Load + validate the brief** against
   [analytics-brief-schema.json](../../standards/analytics-brief-schema.json).
   Stop if invalid.
2. **Pre-fill the planner's `report-spec.md`** from the brief so
   `powerbi-report-planning` can skip/confirm rather than re-ask (mapping in
   [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md)):

   | report-spec field | from analytics-brief |
   |---|---|
   | Audience / Primary purpose | `audience.primary`, `audience.job_to_be_done` |
   | Narrative / Key questions | `narrative.core_story`, `narrative.key_questions[]` |
   | Page plan (archetypes) | `narrative.key_questions[].suggested_archetype` |
   | Model requirements (measures) | `metrics[]` |
   | Data caveats | `source_model.quality_flags[]` |
   | Delivery target | `delivery.target`, `delivery.workspace` |
   | Design identity (labels, format, theme) | `locale.*`, `theme.*` |

3. **Invoke** `vendor/skills-for-fabric/skills/powerbi-report-planning/SKILL.md`.
   Let it run its Define -> Inspect -> Spec -> Approve -> Build -> Validate ->
   Publish loop, calling `powerbi-report-design`, `powerbi-report-authoring`, and
   (if publishing) `powerbi-report-management` itself. Do not duplicate their work.
4. **Apply the VN overlay** — ensure the planner/design skill receives, and does
   not override: `locale.language` labels, `locale.currency_format` /
   `date_format`, and the `theme.theme_file`. Provide bilingual labels if
   `locale.bilingual: true`.
5. **Confirm at the approval gate.** The planner still requires human approval of
   the locked report-spec before building — surface it; do not bypass it.

## Done-when

- The planner's `_brief/report-spec.md` is approved.
- PBIR is generated and passes the execution layer's validation (files exist,
  JSON parses, Desktop opens/reloads, screenshots succeed).
- Every page traces back to a `narrative.key_questions[]` entry.
- If `delivery.target` includes publishing, the Fabric LRO returns `Succeeded`.

## Resources

- Contract: [analytics-brief-schema.json](../../standards/analytics-brief-schema.json)
- Execution skills: `vendor/skills-for-fabric/skills/powerbi-report-planning/SKILL.md`
  (+ `powerbi-report-design`, `powerbi-report-authoring`, `powerbi-report-management`)
- Integration + mapping: [docs/integration-skills-for-fabric.md](../../../docs/integration-skills-for-fabric.md)
- Our standards: [report-design-standards.md](../../standards/report-design-standards.md)
