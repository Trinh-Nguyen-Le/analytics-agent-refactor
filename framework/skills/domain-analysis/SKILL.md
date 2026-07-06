---
name: domain-analysis
description: >
  Decompose a business domain or question into a MECE logic/issue tree and a business-model
  canvas. Use at the start of a new analytics build, or when a stakeholder asks a strategic
  "why/how" question that must be structured before any data work.
---

# Domain Analysis

## When to use
A new domain is registered or a strategic question is posed and needs MECE structuring before
metrics, data, or modeling begin.

## Instructions
1. Write a single, decision-oriented **problem statement**.
2. Build a **logic/issue tree** (2–4 levels) where each level is **MECE** — mutually exclusive,
   collectively exhaustive. See `references/mece-issue-trees.md`.
3. Express **driver relationships as formulas** at the leaves
   (e.g., `Revenue = Price × Volume = Price × Customers × Frequency × Basket`).
4. Fill the **business-model canvas** ([template](../../templates/domain-canvas.md)).
5. List **assumptions and open questions** explicitly.
6. Output the tree using [logic-tree template](../../templates/logic-tree.md) into
   `domains/<domain>/01-domain-analysis/`.

## Done-when
Tree is MECE at every level; every branch ends in a measurable driver or an explicit open question.

## Resources
- `references/mece-issue-trees.md` — MECE, issue trees, driver trees, the Pyramid Principle.
