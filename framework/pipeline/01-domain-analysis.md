# Stage 1 — Business Domain Analysis

> Owner: [`domain-analyst`](../fleet/domain-analyst.md) · Skill: [`domain-analysis`](../skills/domain-analysis/SKILL.md)

Turn a vague business question into a **structured, MECE decomposition** of the domain and an
explicit business model — the foundation everything downstream depends on.

## Trigger
A new domain is registered, or a stakeholder asks a strategic question
("Why is net interest margin falling?", "How do we grow deposits?").

## Inputs
- Business question / objective.
- Domain context: who the org is, what it sells, who the customers are, the value chain.
- Any existing reports, KPIs, or strategy docs.

## Steps
1. **Frame the question** as a single, decision-oriented problem statement.
2. **Build a logic/issue tree** decomposing the question into sub-questions that are
   **Mutually Exclusive, Collectively Exhaustive (MECE)**. Go 2–4 levels deep.
3. **Sketch the business model** — value proposition, customer segments, revenue/cost drivers,
   key processes (use the business-model canvas template).
4. **Identify candidate drivers** at the leaves of the tree — these become metric candidates in
   stage 2 (e.g., `Revenue = Price × Volume = Price × Customers × Frequency × Basket`).
5. **State assumptions & open questions** explicitly.

## Output artifact
- A logic/issue tree (Markdown indent or Mermaid) — template:
  [templates/logic-tree.md](../templates/logic-tree.md).
- A business-model canvas — template:
  [templates/domain-canvas.md](../templates/domain-canvas.md).
- Saved under `domains/<domain>/01-domain-analysis/`.

## Standards
- Tree must be **MECE** at each level (no overlaps, no gaps).
- Each leaf is phrased as an answerable, ideally quantifiable, sub-question.
- Driver relationships are written as explicit formulas where possible.

## Done-when
`qa-validator` confirms the tree is MECE and every branch terminates in a measurable driver or an
explicit open question. The driver leaves are handed to stage 2.
