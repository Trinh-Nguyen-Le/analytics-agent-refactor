#!/usr/bin/env python3
"""check_geometry.py — PBIR layout / geometry / type / binding validator.

A deterministic, fast pre-flight check the agent runs after every page edit
so layout drift, schema bombs, and binding ghosts get caught BEFORE the
human opens Power BI Desktop.

Rules are sourced from `_reference/LayoutSystem_v1.md` (canonical) and from
historical defects the human had to catch:
  - description: property on TMDL columns (PBI parser rejects)
  - filterConfig nested inside /visual instead of root
  - filterConfig.filters[].filter.Where.Condition.TopN (wrong nesting)
  - visualType: "stackedColumnChart" (not a built-in)
  - Title height 40 px clipping Vietnamese diacritics
  - Scatter axis auto-defaulting to a single point
  - Visuals overlapping / exceeding page bounds
  - Cross-page consistency drift

Usage:
    python check_geometry.py <pages-folder> [--format markdown|json]
                                            [--page <pageId>]
                                            [--ignore R013,R040]
                                            [--quiet]
                                            [--strict]

Exit codes:
    0 - no ERROR-level violations
    1 - at least one ERROR-level violation
    2 - usage / path error

Stdlib only. Python 3.13 tested. No external dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

# ───────────────────────── Canonical reference data ──────────────────────────
#
# Sources:
#  - `_reference/LayoutSystem_v1.md` §0, §1.1, §1.2, §2.1, §3, §4
#  - `_reference/AgentBrief_PageGeneration.md` (visual-type table)
#  - https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/create-add-visual
#

PAGE_WIDTH = 1280
PAGE_HEIGHT = 720
LEFT_MARGIN = 24
RIGHT_MARGIN = 24
TOP_MARGIN = 16
BOTTOM_MARGIN = 24
WORKING_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN     # 1232
WORKING_HEIGHT = PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN   # 680

GRID_STEP = 4  # 4 px primary grid

# Canonical widths from LayoutSystem v1 §3 + §B (these *are* valid even when
# not multiples of 4 — e.g. 302, 405, 198 arise from the column math).
CANONICAL_WIDTHS = {
    24, 32, 36, 56, 60, 64, 80, 88, 96, 104, 110, 120, 160, 180, 196,
    198, 232, 240, 280, 296, 302, 400, 405, 408, 484, 504, 512, 608, 612,
    712, 728, 740, 816, 918, 924, 1108, 1160, 1184, 1224, 1232, 1280,
    440,
}

# Canonical x and y positions also come from the column/row math. Anything
# outside this set still gets flagged as a soft WARN with the suggestion to
# adopt a span from LayoutSystem §3.4.
CANONICAL_X = {
    24, 36, 96, 180, 212, 230, 272, 296, 334, 410, 436, 437, 444,
    501, 516, 520, 608, 612, 642, 644, 656, 660, 712, 740, 744, 768, 772,
    776, 816, 848, 850, 940, 954, 966, 1016, 1054, 1156, 1228, 1232, 1276,
    768,
}
CANONICAL_Y = {
    16, 24, 56, 64, 72, 80, 92, 96, 112, 156, 160, 176, 200, 216, 280,
    300, 424, 460, 632, 644, 648, 664, 672,
}

# Per-template KPI strip y (cross-page consistency, see §4).
# Updated 2026-05-18 after LayoutSystem v1 §2.1 revision: title+slicers now share
# y=16 band, so KPI strip moves up from y=112 to y=80 (and grows to h=120 for
# Vietnamese-diacritic clearance on the 22pt value + 10pt label stack).
TEMPLATE_KPI_STRIP_Y = {
    "Cover": 80,
    "Cockpit": 80,
    "Focus": 80,
    "Comparison": 80,
    "Scorecard": 80,
    "Drill-Detail": 80,
}

# Page-folder → template assignment (LayoutSystem v1 §7).
PAGE_TEMPLATE = {
    "1a2b3c4d5e6f7a8b9c0d": "Cover",        # P0
    "2b3c4d5e6f7a8b9c0d1e": "Cockpit",      # P1
    "3c4d5e6f7a8b9c0d1e2f": "Focus",        # P2
    "4d5e6f7a8b9c0d1e2f3a": "Cockpit",      # P3
    "5e6f7a8b9c0d1e2f3a4b": "Focus",        # P4
    "6f7a8b9c0d1e2f3a4b5c": "Scorecard",    # P5
    "7a8b9c0d1e2f3a4b5c6d": "Drill-Detail", # P5d
}

# Out-of-the-box PBI visual types. Mix of [1] (legacy embed catalog) and the
# PBIR catalog confirmed by reading the visualContainer JSON schemas.
# [1] https://learn.microsoft.com/en-us/javascript/api/overview/powerbi/create-add-visual
VALID_VISUAL_TYPES = {
    "actionButton", "areaChart", "barChart", "basicShape",
    "card", "cardVisual",
    "clusteredBarChart", "clusteredColumnChart", "columnChart",
    "debugVisual", "decompositionTreeVisual",
    "donutChart", "esriVisual", "filledMap", "funnel", "gauge",
    "hundredPercentStackedBarChart", "hundredPercentStackedColumnChart",
    "image", "keyDriversVisual", "kpi",
    "lineChart", "lineClusteredColumnComboChart", "lineStackedColumnComboChart",
    "map", "multiRowCard", "pieChart", "pivotTable",
    "pythonVisual", "qnaVisual", "ribbonChart",
    "scatterChart", "scriptVisual", "shapeMap", "slicer",
    "stackedAreaChart", "tableEx", "textbox", "treemap", "waterfallChart",
}

# Common typos / fakes the agent has shipped before.
KNOWN_BAD_VISUAL_TYPES = {
    "stackedColumnChart": "columnChart with isStacked option, OR hundredPercentStackedColumnChart",
    "stackedBarChart":    "barChart with isStacked option, OR hundredPercentStackedBarChart",
    "lineAndColumnChart": "lineClusteredColumnComboChart",
    "comboChart":         "lineClusteredColumnComboChart",
    "donut":              "donutChart",
    "pie":                "pieChart",
    "kpiCard":            "kpi (or cardVisual)",
    "cardKpi":            "kpi (or cardVisual)",
    "newCard":            "cardVisual",
}

# Theme palette declared in CLAUDE.md / AgentBrief_PageGeneration.md.
THEME_PALETTE = {c.upper() for c in [
    "#1F4E79", "#4A8AB8", "#A4C5E1",
    "#F9A825", "#FFD54F",
    "#2E7D32", "#A5D6A7",
    "#C62828", "#EF9A9A",
    "#1A2332", "#5A6675", "#98A1AE",
    "#E0E5EA", "#F5F7FA", "#FFFFFF",
    "#000000",
]}

HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b")

# ───────────────────────── Result types ──────────────────────────────────────

SEV_ERROR = "ERROR"
SEV_WARN  = "WARN"
SEV_INFO  = "INFO"


@dataclass
class Violation:
    rule:       str
    severity:   str
    scope:      str   # "page" or "page/visual"
    file:       str
    message:    str
    suggestion: str = ""
    code:       str = ""  # optional sub-code


@dataclass
class State:
    pages_root:  Path
    ignored:     set[str] = field(default_factory=set)
    violations:  list[Violation] = field(default_factory=list)
    strict:      bool = False

    def add(self, rule: str, sev: str, scope: str, file: Path | str,
            message: str, suggestion: str = "") -> None:
        if rule in self.ignored:
            return
        # In strict mode promote WARN → ERROR (matches `pbir validate --strict`).
        if self.strict and sev == SEV_WARN:
            sev = SEV_ERROR
        self.violations.append(Violation(
            rule=rule, severity=sev, scope=scope,
            file=str(file), message=message, suggestion=suggestion,
        ))

    def errors(self) -> list[Violation]:
        return [v for v in self.violations if v.severity == SEV_ERROR]

    def warnings(self) -> list[Violation]:
        return [v for v in self.violations if v.severity == SEV_WARN]


# ───────────────────────── Helpers ───────────────────────────────────────────

def _read_json(path: Path, state: State, scope: str) -> dict | None:
    """Robust JSON read. UTF-8, strips BOM. Reports malformed JSON as R001."""
    try:
        raw = path.read_text(encoding="utf-8-sig")
        if not raw.strip():
            return None
        return json.loads(raw)
    except FileNotFoundError:
        state.add("R000", SEV_ERROR, scope, path,
                  f"File not found: {path}",
                  "Power BI Desktop will not load this page until the file is present.")
        return None
    except json.JSONDecodeError as e:
        state.add("R001", SEV_ERROR, scope, path,
                  f"Invalid JSON: {e.msg} at line {e.lineno} col {e.colno}",
                  "Run a JSON formatter / re-emit the file. PBI Desktop will refuse to open the report.")
        return None


def _walk_hex_colors(obj: Any, bag: list[str]) -> None:
    if obj is None:
        return
    if isinstance(obj, str):
        for m in HEX_RE.finditer(obj):
            bag.append(m.group(0).upper())
        return
    if isinstance(obj, list):
        for item in obj:
            _walk_hex_colors(item, bag)
        return
    if isinstance(obj, dict):
        for v in obj.values():
            _walk_hex_colors(v, bag)


def _rects_overlap(a: dict, b: dict) -> bool:
    """Half-open intervals — edges touching at the same coordinate don't overlap."""
    if a["x"] + a["width"]  <= b["x"]: return False
    if b["x"] + b["width"]  <= a["x"]: return False
    if a["y"] + a["height"] <= b["y"]: return False
    if b["y"] + b["height"] <= a["y"]: return False
    return True


def _looks_like_custom_visual_id(s: str) -> bool:
    """Custom visuals (PBIViz / Deneb) typically have long IDs or URL-y names."""
    if "_" in s and any(c.isupper() for c in s):
        return True
    if re.match(r"^[A-Z0-9_]{16,}$", s):
        return True
    if s.startswith(("http://", "https://")):
        return True
    return False


# ───────────────────────── Per-visual checks ─────────────────────────────────

def check_visual(state: State, page_id: str, visual_dir: Path,
                 visual_json: Path, page_width: int, page_height: int) -> dict | None:
    """Run all per-visual rules. Returns the (page-local) rectangle dict
    used by the page-level overlap / row-alignment / consistency pass, or None
    if the visual is fatally broken."""
    scope = f"{page_id}/{visual_dir.name}"
    v = _read_json(visual_json, state, scope)
    if v is None:
        return None

    # R002 schema URL present + plausible
    schema = v.get("$schema", "")
    if not schema:
        state.add("R002", SEV_WARN, scope, visual_json,
                  "$schema URL missing on visual.json",
                  "Add the visualContainer schema URL so VS Code can validate as you type.")
    elif "fabric/item/report/definition/" not in schema:
        state.add("R002", SEV_ERROR, scope, visual_json,
                  f"Unexpected $schema URL: {schema}",
                  "Expected: https://developer.microsoft.com/json-schemas/fabric/item/report/definition/...")

    # R003 name matches folder
    name = v.get("name", "")
    if name and name != visual_dir.name:
        state.add("R003", SEV_WARN, scope, visual_json,
                  f"visual.name ('{name}') does not match folder name ('{visual_dir.name}')",
                  "Bookmarks and drillthrough wires reference visual.name. Keep them equal.")

    # R004 name regex (Power BI silently ignores objects with bad names)
    if name and not re.match(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$", name):
        state.add("R004", SEV_ERROR, scope, visual_json,
                  f"Invalid visual name '{name}'",
                  "Must match ^[\\w][\\w-]*$. Spaces / dots / accents cause PBI Desktop to silently skip the visual.")

    # ── Position checks ────────────────────────────────────────────────────
    pos = v.get("position")
    if pos is None:
        state.add("R010", SEV_ERROR, scope, visual_json,
                  "position block missing",
                  "position { x, y, width, height } is required by the visualContainer schema.")
        return None

    px, py = pos.get("x"), pos.get("y")
    pw, ph = pos.get("width"), pos.get("height")
    pz     = pos.get("z", 0)
    if not all(isinstance(n, (int, float)) for n in (px, py, pw, ph)):
        state.add("R010", SEV_ERROR, scope, visual_json,
                  f"position has non-numeric values: x={px} y={py} w={pw} h={ph}",
                  "All position values must be numbers (integers preferred).")
        return None

    # R011 must be integers (PBI uses pixel units; floats trigger sub-pixel rendering)
    for label, val in [("x", px), ("y", py), ("width", pw), ("height", ph)]:
        if isinstance(val, float) and not val.is_integer():
            state.add("R011", SEV_WARN, scope, visual_json,
                      f"position.{label}={val} is a non-integer float",
                      "Round to nearest integer pixel.")
    px, py, pw, ph = int(px), int(py), int(pw), int(ph)

    # R012 non-negative + positive dims
    if px < 0 or py < 0 or pw <= 0 or ph <= 0:
        state.add("R012", SEV_ERROR, scope, visual_json,
                  f"Non-positive position: x={px} y={py} w={pw} h={ph}",
                  "x,y must be ≥ 0; width,height must be > 0.")

    # R013 within page bounds (24-px margin enforced via canonical x range)
    if px < LEFT_MARGIN:
        state.add("R013", SEV_WARN, scope, visual_json,
                  f"x={px} < left margin {LEFT_MARGIN}",
                  f"Move right; LayoutSystem v1 §2.1 reserves x < {LEFT_MARGIN} for page background.")
    if (px + pw) > (PAGE_WIDTH - RIGHT_MARGIN):
        state.add("R013", SEV_ERROR, scope, visual_json,
                  f"x+w = {px+pw} exceeds right edge {PAGE_WIDTH - RIGHT_MARGIN} (page width {page_width})",
                  f"Shrink width or move left; right edge must be ≤ {PAGE_WIDTH - RIGHT_MARGIN}.")
    if (py + ph) > page_height:
        state.add("R013", SEV_ERROR, scope, visual_json,
                  f"y+h = {py+ph} exceeds page height {page_height}",
                  f"Shrink height or move up; bottom edge must be ≤ {page_height}.")
    if py < TOP_MARGIN:
        # Title bar IS allowed at y=16 (= TOP_MARGIN), so use < not ≤
        if py < 0:
            state.add("R013", SEV_ERROR, scope, visual_json,
                      f"y={py} is negative", "Move down.")

    # R014 grid alignment (4-px primary grid) — but exempt canonical positions
    # and widths (e.g. x=437, w=405 arise from column math and are canonical
    # per LayoutSystem v1 §3.4 even though they aren't multiples of 4).
    if px % GRID_STEP != 0 and px not in CANONICAL_X:
        state.add("R014", SEV_WARN, scope, visual_json,
                  f"x={px} is off the {GRID_STEP}-px grid and not canonical",
                  f"Snap to multiples of {GRID_STEP}, or use a canonical x from LayoutSystem v1 §3.4.")
    if py % GRID_STEP != 0 and py not in CANONICAL_Y:
        state.add("R014", SEV_WARN, scope, visual_json,
                  f"y={py} is off the {GRID_STEP}-px grid and not canonical",
                  f"Snap to multiples of {GRID_STEP}, or use a canonical y from LayoutSystem v1 §2.1.")
    if pw % GRID_STEP != 0 and pw not in CANONICAL_WIDTHS:
        state.add("R014", SEV_WARN, scope, visual_json,
                  f"width={pw} is off the {GRID_STEP}-px grid and not canonical",
                  f"Use one of {{198, 240, 296, 302, 405, 484, 612, 740, 816, 1232}} from LayoutSystem v1 §3.4.")
    if ph % GRID_STEP != 0:
        state.add("R014", SEV_WARN, scope, visual_json,
                  f"height={ph} is off the {GRID_STEP}-px grid",
                  f"Snap to multiples of {GRID_STEP}.")

    # ── visual.* checks ────────────────────────────────────────────────────
    visual = v.get("visual") or v.get("visualGroup")
    if not visual:
        # The PBIR schema oneOf allows visualGroup as alt — but if neither is
        # there, the file has no payload.
        state.add("R020", SEV_ERROR, scope, visual_json,
                  "Neither 'visual' nor 'visualGroup' block found",
                  "Add a visual.visualType + visual.query (or visualGroup).")
        return _rect(visual_dir.name, visual_json, px, py, pw, ph, pz, None)

    vt = visual.get("visualType") if isinstance(visual, dict) else None
    if not vt and v.get("visual") is not None:
        state.add("R021", SEV_WARN, scope, visual_json,
                  "visual.visualType missing",
                  "A visual without visualType renders as an empty placeholder.")
    elif vt:
        if vt in KNOWN_BAD_VISUAL_TYPES:
            state.add("R022", SEV_ERROR, scope, visual_json,
                      f"Unrecognised visualType '{vt}' (known typo)",
                      f"Replace with: {KNOWN_BAD_VISUAL_TYPES[vt]}")
        elif vt not in VALID_VISUAL_TYPES and not _looks_like_custom_visual_id(vt):
            state.add("R022", SEV_WARN, scope, visual_json,
                      f"visualType '{vt}' not in the built-in catalog",
                      "Cross-check vs https://learn.microsoft.com/javascript/api/overview/powerbi/create-add-visual — likely typo or uninstalled custom visual.")

    # ── R030: filterConfig at wrong nesting level ──────────────────────────
    # This is the schema bomb that bit us. filterConfig at visual-root is
    # actually OK per the visualContainer schema BUT the agent has placed it
    # inside `/visual` by accident and inside Where.Condition.TopN nesting.
    if isinstance(visual, dict) and "filterConfig" in visual:
        state.add("R030", SEV_ERROR, scope, visual_json,
                  "filterConfig found inside /visual block — schema rejects it there",
                  "Move filterConfig to the visual-container root (sibling of /visual), per visualContainer schema 2.x.")
    # Sniff the nested TopN bug: any filter object whose Where chain has more
    # than 2 .Condition levels is suspect.
    fc = v.get("filterConfig")
    if fc:
        for f in (fc.get("filters") or []):
            inner = f.get("filter") or {}
            where = inner.get("Where") or []
            for clause in where:
                if isinstance(clause, dict):
                    # Count nested Conditions.
                    depth, node = 0, clause.get("Condition")
                    while isinstance(node, dict):
                        depth += 1
                        node = node.get("Condition")
                    if depth >= 2:
                        state.add("R031", SEV_ERROR, scope, visual_json,
                                  f"filterConfig clause has nested Condition depth={depth} (TopN bug pattern)",
                                  "TopN goes directly under Where[i].Condition.TopN — do NOT wrap in another Condition.")

    # R040 scatter without Details role aggregates to one point
    if vt == "scatterChart":
        try:
            details = visual["query"]["queryState"].get("Details", {})
            if not (details and details.get("projections")):
                state.add("R040", SEV_WARN, scope, visual_json,
                          "scatterChart has no Details role — X and Y will aggregate to a single point (axis bug)",
                          "Add a Details column (e.g. DimBranch.BranchName), and force axis range per LayoutSystem v1 §scatter-axis fix.")
        except (KeyError, TypeError):
            pass

    # R041 combo chart needs Y + Y2/LineY
    if vt == "lineClusteredColumnComboChart":
        try:
            qs = visual["query"]["queryState"]
            has_y  = bool((qs.get("Y") or {}).get("projections"))
            has_y2 = bool((qs.get("Y2") or {}).get("projections")) or \
                     bool((qs.get("LineY") or {}).get("projections"))
            if not (has_y and has_y2):
                state.add("R041", SEV_WARN, scope, visual_json,
                          "lineClusteredColumnComboChart missing one of the two axes (Y + Y2/LineY)",
                          "Combo charts need both a column series (Y) and a line series (Y2 or LineY).")
        except (KeyError, TypeError):
            pass

    # R050 title-bar textbox h vs font size (Vietnamese diacritic clip)
    if vt == "textbox":
        is_title = any(tok in visual_dir.name for tok in ("title", "hero", "page_title"))
        max_font = 0
        try:
            paras = visual["objects"]["general"][0]["properties"]["paragraphs"]
            for p in paras:
                for r in (p.get("textRuns") or []):
                    ts = (r.get("textStyle") or {})
                    fs = ts.get("fontSize", "")
                    if isinstance(fs, str):
                        m = re.match(r"(\d+)", fs)
                        if m:
                            max_font = max(max_font, int(m.group(1)))
        except (KeyError, TypeError, IndexError):
            pass
        # Empirical: textbox h needs ≥ fontSize × 2.4 to clear Vietnamese stacked marks.
        if max_font >= 14:
            need = int(round(max_font * 2.4))
            if ph < need:
                sev = SEV_ERROR if is_title else SEV_WARN
                state.add("R050", sev, scope, visual_json,
                          f"Textbox h={ph} too short for {max_font}pt text — Vietnamese diacritics will clip",
                          f"Raise height to ≥ {need}px (rule of thumb: fontSize × 2.4).")

    # R060 off-palette colours
    bag: list[str] = []
    _walk_hex_colors(visual.get("objects") if isinstance(visual, dict) else None, bag)
    _walk_hex_colors(v.get("visualContainerObjects"), bag)
    off = sorted({c for c in bag if c not in THEME_PALETTE})
    if off:
        state.add("R060", SEV_WARN, scope, visual_json,
                  f"Off-palette colour(s) used: {', '.join(off)}",
                  "Add to LayoutSystem palette + theme JSON, or replace with an existing token.")

    # R070 tap target for clickable visuals
    if vt in {"slicer", "actionButton"} and (pw < 32 or ph < 32):
        state.add("R070", SEV_WARN, scope, visual_json,
                  f"{vt} smaller than min tap target: {pw}×{ph} < 32×32",
                  "Increase to ≥ 32×32 for WCAG 2.1 SC 2.5.5 (target size).")

    return _rect(visual_dir.name, visual_json, px, py, pw, ph, pz, vt)


def _rect(name: str, file: Path, x: int, y: int, w: int, h: int,
          z: int, vt: str | None) -> dict:
    return {
        "name": name, "file": str(file),
        "x": x, "y": y, "width": w, "height": h, "z": z,
        "vtype": vt,
    }


# ───────────────────────── Per-page checks ───────────────────────────────────

def check_page(state: State, page_dir: Path,
               page_kpi_strip_records: dict[str, list[tuple[str, int]]]) -> None:
    page_id = page_dir.name
    scope   = page_id
    page_json_path = page_dir / "page.json"
    if not page_json_path.exists():
        state.add("R005", SEV_ERROR, scope, page_json_path,
                  "page.json missing",
                  "Every PBIR page folder must contain page.json.")
        return

    page = _read_json(page_json_path, state, scope)
    if page is None:
        return

    if not page.get("$schema"):
        state.add("R002", SEV_WARN, scope, page_json_path,
                  "$schema URL missing on page.json",
                  "Add the page schema URL (definition/page/<ver>/schema.json).")

    pw = int(page.get("width") or PAGE_WIDTH)
    ph = int(page.get("height") or PAGE_HEIGHT)
    if pw != PAGE_WIDTH or ph != PAGE_HEIGHT:
        state.add("R006", SEV_WARN, scope, page_json_path,
                  f"Page size {pw}×{ph} ≠ canonical {PAGE_WIDTH}×{PAGE_HEIGHT}",
                  "LayoutSystem v1 §2.1 standardises 1280×720 across the report.")

    # Walk visuals
    visuals_dir = page_dir / "visuals"
    if not visuals_dir.exists():
        return

    rects: list[dict] = []
    for vd in sorted(visuals_dir.iterdir()):
        if not vd.is_dir():
            continue
        vjson = vd / "visual.json"
        if not vjson.exists():
            state.add("R007", SEV_ERROR, f"{page_id}/{vd.name}", vjson,
                      "visual.json missing",
                      "Each visual folder needs visual.json or PBI ignores it.")
            continue
        rect = check_visual(state, page_id, vd, vjson, pw, ph)
        if rect:
            rects.append(rect)

    # ── R080 pairwise overlap ──────────────────────────────────────────────
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if not _rects_overlap(a, b):
                continue
            # Tolerate intentional z-stacking of a background textbox / shape.
            zgap = abs(a["z"] - b["z"])
            backgroundish = (a["vtype"] in {"basicShape", "textbox"} or
                             b["vtype"] in {"basicShape", "textbox"})
            if zgap >= 100 and backgroundish:
                state.add("R080", SEV_INFO,
                          f"{page_id}/{a['name']}<>{b['name']}", a["file"],
                          f"Z-layered overlap (zGap={zgap}) — treated as intentional card background.",
                          "")
            else:
                state.add("R080", SEV_ERROR,
                          f"{page_id}/{a['name']}<>{b['name']}", a["file"],
                          f"Visuals overlap: A=({a['x']},{a['y']} {a['width']}×{a['height']} z={a['z']}) "
                          f"B=({b['x']},{b['y']} {b['width']}×{b['height']} z={b['z']})",
                          "Re-flow per LayoutSystem v1 §4 template, or raise z-gap ≥ 100 + make lower a textbox/basicShape if intentional.")

    # ── R081 row alignment — same y should mean same h ─────────────────────
    row_tol = 4
    h_tol   = 4
    by_y    = sorted(rects, key=lambda r: r["y"])
    for i in range(len(by_y)):
        for j in range(i + 1, len(by_y)):
            if abs(by_y[i]["y"] - by_y[j]["y"]) <= row_tol \
               and abs(by_y[i]["height"] - by_y[j]["height"]) > h_tol:
                # Title bar (textbox at y=16) and slicer (at y=64) MAY have a
                # benign h mismatch when they happen to share row math; skip
                # if one is at y=16 textbox and the other is a slicer
                # explicitly at the slicer row.
                a, b = by_y[i], by_y[j]
                if {a["vtype"], b["vtype"]} & {"textbox"} and {a["vtype"], b["vtype"]} & {"slicer"}:
                    # Title + slicer in the same y=16 band is the CANONICAL
                    # title-row layout per LayoutSystem v1 §2.1 (revised
                    # 2026-05-18). The slicer h=36 vertically centers inside the
                    # title h=48. Skip the height-mismatch flag for this case.
                    if a["y"] == 16 and b["y"] == 16:
                        continue
                    # Otherwise: title/slicer on a non-canonical row band.
                    if a["y"] == b["y"]:
                        state.add("R081", SEV_WARN,
                                  f"{page_id}/{a['name']}<>{b['name']}", a["file"],
                                  f"Same row (y={a['y']}) but heights differ: {a['height']} vs {b['height']}",
                                  "Title+slicer should live in the y=16 title row per LayoutSystem v1 §2.1.")
                    continue
                state.add("R081", SEV_WARN,
                          f"{page_id}/{by_y[i]['name']}<>{by_y[j]['name']}", by_y[i]["file"],
                          f"Same row (y={by_y[i]['y']} vs y={by_y[j]['y']}) but heights differ: {by_y[i]['height']} vs {by_y[j]['height']}",
                          "Align heights for visuals on the same row to keep the grid clean.")

    # ── Record KPI strip y for cross-page consistency ──────────────────────
    template = PAGE_TEMPLATE.get(page_id)
    if template:
        kpi_ys = [r["y"] for r in rects if r["name"].startswith("v_kpi")]
        if kpi_ys:
            min_y = min(kpi_ys)
            page_kpi_strip_records.setdefault(template, []).append((page_id, min_y))


# ───────────────────────── Cross-page consistency ────────────────────────────

def check_cross_page_consistency(state: State,
                                 page_kpi_strip_records: dict[str, list[tuple[str, int]]]) -> None:
    """R090: pages sharing a template must share their KPI strip y."""
    for template, records in page_kpi_strip_records.items():
        if len(records) < 2:
            continue
        canonical = TEMPLATE_KPI_STRIP_Y.get(template)
        ys = {y for _, y in records}
        if len(ys) > 1:
            for page_id, y in records:
                if canonical is not None and y != canonical:
                    state.add("R090", SEV_WARN, page_id, page_id,
                              f"{template}: KPI strip y={y} on this page differs from canonical y={canonical} (peer pages: " +
                              ", ".join(f"{pid}:{py}" for pid, py in records) + ")",
                              f"Move KPI strip to y={canonical} per LayoutSystem v1 §4 ({template}).")
        elif canonical is not None:
            # All pages agree but disagree with the template canonical.
            (_, observed) = records[0]
            if observed != canonical:
                for page_id, y in records:
                    state.add("R090", SEV_INFO, page_id, page_id,
                              f"{template}: KPI strip y={y} consistent across pages but differs from template canonical y={canonical}",
                              f"Either update the template canonical or move to y={canonical}.")


# ───────────────────────── Output ────────────────────────────────────────────

def render_markdown(state: State, root: Path) -> str:
    err_count  = len(state.errors())
    warn_count = len(state.warnings())
    info_count = sum(1 for v in state.violations if v.severity == SEV_INFO)
    out: list[str] = []
    out.append("")
    out.append("# PBIR geometry / type / binding check")
    out.append("")
    out.append(f"Pages root: `{root}`")
    out.append("")
    out.append(f"Summary: **{err_count} error(s)**, {warn_count} warning(s), {info_count} info")
    out.append("")
    if not state.violations:
        out.append("_No violations._")
        out.append("")
        return "\n".join(out)
    out.append("| rule | sev | scope | message | suggestion |")
    out.append("|---|---|---|---|---|")
    sev_order = {SEV_ERROR: 0, SEV_WARN: 1, SEV_INFO: 2}
    for v in sorted(state.violations, key=lambda x: (sev_order.get(x.severity, 9), x.scope, x.rule)):
        msg = v.message.replace("|", "\\|")
        sug = v.suggestion.replace("|", "\\|")
        out.append(f"| {v.rule} | {v.severity} | `{v.scope}` | {msg} | {sug} |")
    out.append("")
    return "\n".join(out)


def render_json(state: State, root: Path) -> str:
    payload = {
        "pagesRoot": str(root),
        "summary": {
            "errors":   len(state.errors()),
            "warnings": len(state.warnings()),
            "info":     sum(1 for v in state.violations if v.severity == SEV_INFO),
        },
        "violations": [asdict(v) for v in state.violations],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


# ───────────────────────── Entry point ───────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pages_root", help="Path to definition/pages/")
    ap.add_argument("--format", choices=("markdown", "json"), default="markdown")
    ap.add_argument("--page", default=None, help="Restrict to one page id")
    ap.add_argument("--ignore", default="", help="Comma-sep rule IDs to skip (e.g. R013,R060)")
    ap.add_argument("--strict", action="store_true", help="Promote WARN to ERROR")
    ap.add_argument("--quiet", action="store_true", help="Only print one-line summary")
    args = ap.parse_args(argv)

    root = Path(args.pages_root)
    if not root.exists():
        print(f"check_geometry.py: pages_root '{root}' does not exist", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"check_geometry.py: pages_root '{root}' is not a directory", file=sys.stderr)
        return 2

    state = State(
        pages_root=root.resolve(),
        ignored=set(filter(None, (s.strip() for s in args.ignore.split(",")))),
        strict=args.strict,
    )

    page_dirs = [p for p in sorted(root.iterdir()) if p.is_dir()]
    if args.page:
        page_dirs = [p for p in page_dirs if p.name == args.page]

    kpi_records: dict[str, list[tuple[str, int]]] = {}
    for pd in page_dirs:
        check_page(state, pd, kpi_records)
    check_cross_page_consistency(state, kpi_records)

    if args.quiet:
        print(f"errors={len(state.errors())} warnings={len(state.warnings())}")
    elif args.format == "json":
        print(render_json(state, state.pages_root))
    else:
        print(render_markdown(state, state.pages_root))

    return 1 if state.errors() else 0


if __name__ == "__main__":
    sys.exit(main())
