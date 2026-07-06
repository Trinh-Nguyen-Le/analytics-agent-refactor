# Logic / Issue Tree — <Domain>

> Stage 1 output. Must be MECE at every level. Leaves are measurable drivers or explicit open
> questions. Driver relationships written as formulas where possible.

## Top question
**<The single decision-oriented question.>**

## Tree (Markdown indent)
```
<Top question>
├── <Sub-question A>            (MECE with B, C)
│   ├── <Driver A1> = <formula>
│   └── <Driver A2> = <formula>
├── <Sub-question B>
│   ├── <Driver B1> = <formula>
│   └── <Driver B2> = <formula>
└── <Sub-question C>
    └── <open question — needs data>
```

## Tree (Mermaid — optional)
```mermaid
flowchart TD
    Q[Top question] --> A[Sub-question A]
    Q --> B[Sub-question B]
    A --> A1[Driver A1]
    A --> A2[Driver A2]
```

## Driver leaves → metric candidates (hand-off to stage 2)
| Driver | Formula | Candidate metric id |
|--------|---------|---------------------|
|  |  |  |

## MECE check
- [ ] Each level mutually exclusive (no overlaps)
- [ ] Each level collectively exhaustive (no gaps)
- [ ] Every branch ends in a measurable driver or explicit open question
