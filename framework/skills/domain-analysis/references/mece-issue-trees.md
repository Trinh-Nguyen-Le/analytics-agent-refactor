# MECE Issue Trees & Driver Trees

## MECE
**M**utually **E**xclusive (no overlap between branches) and **C**ollectively **E**xhaustive
(branches cover the whole problem). Every level of the tree must be MECE.

## Issue tree (qualitative)
Decompose a question into sub-questions:
```
Why is profit falling?
├── Is revenue falling?
│   ├── Fewer customers?
│   ├── Lower price?
│   └── Lower frequency / basket size?
└── Are costs rising?
    ├── Higher cost of goods?
    └── Higher operating cost?
```

## Driver tree (quantitative)
Each node is a formula; the tree is an equation expanded:
```
Profit = Revenue − Cost
Revenue = Price × Volume
Volume = Customers × Frequency × Basket Size
```
Leaves are atomic, source-able quantities → these become metric candidates in stage 2.

## Banking example
```
Net Interest Margin = Net Interest Income / Average Earning Assets
Net Interest Income = Interest Income − Interest Expense
Interest Income     = Loan Balance × Average Yield
Interest Expense    = Deposit Balance × Cost of Funds
```

## The Pyramid Principle (Minto)
Lead with the answer, then group supporting arguments MECE beneath it. Use it to structure both the
tree and the eventual report narrative.

## Output formats
Markdown indent, Mermaid `flowchart`, or nested YAML. Keep one canonical version per domain.
