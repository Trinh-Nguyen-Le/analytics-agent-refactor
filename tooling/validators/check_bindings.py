#!/usr/bin/env python3
"""check_bindings.py — semantic-binding validator (SKETCH / PROTOTYPE).

Walks visual.json files and verifies that every measure / column ref points
at something that actually exists in the TMDL semantic model. Catches the
"ghost measure" class of defects that the JSON-schema layer can't.

Scope (working today):
  - Parse Metrics.tmdl for measure names (handles single-quoted + bare ids).
  - Parse every other tables/*.tmdl for the table name and its column ids.
  - Walk pages/*/visuals/*/visual.json query projections.
  - Flag queryRef values whose Entity.Property is not in the model.
  - Flag visualType not in the built-in allowlist (overlaps with check_geometry
    R022; kept here so this script is standalone).

Limits:
  - Does NOT resolve DAX inside measure expressions (e.g. CALCULATE).
  - Does NOT validate theme refs / static resources — that's `validate_pbip.py`.
  - Does NOT understand calculation groups.

Usage:
    python check_bindings.py <semantic-model-root> <pages-root>
        [--format markdown|json] [--quiet]

Exit codes:
  0 - clean
  1 - one or more binding errors
  2 - usage error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from dataclasses import dataclass, field, asdict

MEASURE_RE = re.compile(
    r"^\s*measure\s+(?:'([^']+)'|([A-Za-z_][\w\s%]*?))\s*=",
    re.MULTILINE,
)
COLUMN_RE = re.compile(
    r"^\s*column\s+(?:'([^']+)'|([A-Za-z_][\w]*))\s",
    re.MULTILINE,
)
TABLE_DECL_RE = re.compile(
    r"^\s*table\s+(?:'([^']+)'|([A-Za-z_][\w]*))",
    re.MULTILINE,
)

VALID_VISUAL_TYPES = {
    "actionButton", "areaChart", "barChart", "basicShape",
    "card", "cardVisual",
    "clusteredBarChart", "clusteredColumnChart", "columnChart",
    "debugVisual", "decompositionTreeVisual",
    "donutChart", "esriVisual", "filledMap", "funnel", "gauge",
    "hundredPercentStackedBarChart", "hundredPercentStackedColumnChart",
    "image", "keyDriversVisual", "kpi",
    "lineChart", "lineClusteredColumnComboChart",
    "lineStackedColumnComboChart",
    "map", "multiRowCard", "pieChart", "pivotTable",
    "pythonVisual", "qnaVisual", "ribbonChart",
    "scatterChart", "scriptVisual", "shapeMap", "slicer",
    "stackedAreaChart", "tableEx", "textbox", "treemap", "waterfallChart",
}


@dataclass
class Violation:
    rule: str
    severity: str
    scope: str
    file: str
    message: str
    suggestion: str = ""


@dataclass
class Model:
    measures: set[str] = field(default_factory=set)   # bare measure names
    tables: dict[str, set[str]] = field(default_factory=dict)  # table -> {columns}


def parse_tmdl_table(path: Path, model: Model) -> None:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    m = TABLE_DECL_RE.search(text)
    if not m:
        return
    table_name = m.group(1) or m.group(2)
    cols: set[str] = set()
    for cm in COLUMN_RE.finditer(text):
        cols.add(cm.group(1) or cm.group(2))
    model.tables.setdefault(table_name, set()).update(cols)

    # If this is the Metrics table, also collect measure names.
    if table_name == "Metrics":
        for mm in MEASURE_RE.finditer(text):
            model.measures.add((mm.group(1) or mm.group(2) or "").strip())


def parse_tmdl(semantic_root: Path) -> Model:
    model = Model()
    tables_dir = semantic_root / "definition" / "tables"
    if not tables_dir.exists():
        return model
    for tmdl in sorted(tables_dir.glob("*.tmdl")):
        parse_tmdl_table(tmdl, model)
    return model


def walk_projections(
    obj, visited: list[dict]
) -> None:
    """Recursively collect every dict that has a 'queryRef' key."""
    if isinstance(obj, dict):
        if "queryRef" in obj and isinstance(obj.get("queryRef"), str):
            visited.append(obj)
        for v in obj.values():
            walk_projections(v, visited)
    elif isinstance(obj, list):
        for item in obj:
            walk_projections(item, visited)


def check_visual_json(path: Path, model: Model,
                      out: list[Violation]) -> None:
    scope = f"{path.parent.parent.name}/{path.parent.name}"
    try:
        v = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        out.append(Violation(
            rule="B001", severity="ERROR", scope=scope, file=str(path),
            message=f"Invalid JSON: {e.msg} at line {e.lineno}",
            suggestion="Fix syntax error before re-validating.",
        ))
        return

    vt = ((v.get("visual") or {}).get("visualType")) or None
    if vt and vt not in VALID_VISUAL_TYPES:
        out.append(Violation(
            rule="B020", severity="WARN", scope=scope, file=str(path),
            message=f"visualType '{vt}' not in the built-in allowlist",
            suggestion="Check against https://learn.microsoft.com/javascript/api/overview/powerbi/create-add-visual",
        ))

    refs: list[dict] = []
    walk_projections(v.get("visual"), refs)

    for r in refs:
        qref = r["queryRef"]
        # Three shapes:
        #   "Metrics.<measure>"       — measure reference
        #   "<Table>.<Column>"        — column reference
        #   "Avg(<Table>.<Col>)" etc. — aggregation; not bound directly
        if qref.startswith(("Avg(", "Sum(", "Count(", "Min(", "Max(",
                            "Median(", "CountNonNull(", "CountDistinct(",
                            "StdDev(", "Var(")):
            # Pull the inner ref out of "Avg(Table.Col)".
            inner = re.match(
                r"^[A-Za-z]+\(([^)]+)\)$", qref
            )
            target = inner.group(1) if inner else None
        else:
            target = qref

        if not target or "." not in target:
            continue
        entity, _, prop = target.partition(".")

        if entity == "Metrics":
            if prop not in model.measures:
                # Try fuzzy-strip leading/trailing whitespace.
                if prop.strip() in model.measures:
                    continue
                out.append(Violation(
                    rule="B010", severity="ERROR", scope=scope, file=str(path),
                    message=f"Ghost measure ref: Metrics.{prop}",
                    suggestion="Either add the measure to Metrics.tmdl or fix the projection. "
                               "Compare exactly — case / accents matter.",
                ))
        else:
            cols = model.tables.get(entity)
            if cols is None:
                out.append(Violation(
                    rule="B011", severity="ERROR", scope=scope, file=str(path),
                    message=f"Ghost table ref: {entity} (in '{qref}')",
                    suggestion=f"Table '{entity}' not found in semantic model.",
                ))
            elif prop not in cols:
                out.append(Violation(
                    rule="B012", severity="ERROR", scope=scope, file=str(path),
                    message=f"Ghost column ref: {entity}.{prop}",
                    suggestion=f"Column '{prop}' not found on table '{entity}'.",
                ))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("semantic_root",
                    help="Path to <Name>.SemanticModel/ folder")
    ap.add_argument("pages_root",
                    help="Path to <Name>.Report/definition/pages/")
    ap.add_argument("--format", choices=("markdown", "json"),
                    default="markdown")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    semantic_root = Path(args.semantic_root)
    pages_root = Path(args.pages_root)
    if not semantic_root.is_dir() or not pages_root.is_dir():
        print("Bad paths.", file=sys.stderr)
        return 2

    model = parse_tmdl(semantic_root)
    out: list[Violation] = []
    for page_dir in sorted(pages_root.iterdir()):
        if not page_dir.is_dir():
            continue
        vdir = page_dir / "visuals"
        if not vdir.exists():
            continue
        for v in sorted(vdir.iterdir()):
            vj = v / "visual.json"
            if vj.exists():
                check_visual_json(vj, model, out)

    errs = sum(1 for x in out if x.severity == "ERROR")
    warns = sum(1 for x in out if x.severity == "WARN")

    if args.quiet:
        print(f"errors={errs} warnings={warns} "
              f"model_tables={len(model.tables)} "
              f"model_measures={len(model.measures)}")
    elif args.format == "json":
        print(json.dumps({
            "summary": {"errors": errs, "warnings": warns,
                        "model_measures": len(model.measures),
                        "model_tables": list(model.tables)},
            "violations": [asdict(v) for v in out],
        }, indent=2, ensure_ascii=False))
    else:
        print()
        print(f"# PBIR binding check")
        print()
        print(f"Model: {len(model.tables)} tables, {len(model.measures)} measures")
        print()
        print(f"Summary: **{errs} error(s)**, {warns} warning(s)")
        print()
        if not out:
            print("_No violations._")
            return 0
        print("| rule | sev | scope | message | suggestion |")
        print("|---|---|---|---|---|")
        for v in sorted(out, key=lambda x: (x.severity, x.scope, x.rule)):
            msg = v.message.replace("|", "\\|")
            sug = v.suggestion.replace("|", "\\|")
            print(f"| {v.rule} | {v.severity} | `{v.scope}` | {msg} | {sug} |")
        print()

    return 1 if errs > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
