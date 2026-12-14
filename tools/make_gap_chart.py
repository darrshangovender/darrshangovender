#!/usr/bin/env python3
"""Regenerate the two result charts for the profile README.

Reads the Gap_B block of closed-loop v0.3's results.json (nominal condition,
pooled, six arms, 0.05-level intervals), cross-checks it against the Gap_B
table in RESULTS.md when that file sits beside results.json, and writes

    assets/gap-nominal-light.svg
    assets/gap-nominal-dark.svg

No value is typed in here: positions, numbers and the arm list all come from
the file. Plain SVG shapes and text only, presentation attributes inline, no
<style>, no external fonts, no script, no animation, so GitHub renders it as
an image in both themes.

Usage (from the repository root):

    py tools/make_gap_chart.py
    py tools/make_gap_chart.py --results PATH/TO/closed-loop-v3/benchmarks/results.json
    py tools/make_gap_chart.py --check      # exit 1 if the files on disk differ

The default results path is the sibling checkout ../closed-loop-v3. Set
CLOSED_LOOP_V3_RESULTS to override it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RESULTS = ROOT.parent / "closed-loop-v3" / "benchmarks" / "results.json"

# Arm order and the plain-words tag for each, from v0.3's README. The numbers
# are never typed here. FROM_V02 marks where the v0.3 arms start.
ARMS = [
    ("V1", "calibrated once", "circle"),
    ("V2L", "recalibrates on outcomes", "square"),
    ("V3L", "drops unknown outcomes", "diamond"),
    ("VO", "true labels, not deployable", "tri_up"),
    ("VR", "censoring-aware repair", "tri_down"),
    ("VP", "learns from probe lives", "hexagon"),
]
FIRST_V03_ARM = "VO"

MINUS = chr(0x2212)
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

THEMES = {
    "light": dict(
        bg="#ffffff", border="#d1d9e0", ink="#1f2328", muted="#59636e",
        band="#0969da", band_op="0.10", band_edge="#0969da",
        mark="#0550ae", amber="#9a6700", rule="#8c959f",
    ),
    "dark": dict(
        bg="#0d1117", border="#30363d", ink="#e6edf3", muted="#9198a1",
        band="#388bfd", band_op="0.20", band_edge="#58a6ff",
        mark="#79c0ff", amber="#d29922", rule="#6e7681",
    ),
}

# Geometry (viewBox units).
W, H = 800, 664
PLOT_L, PLOT_R = 350.0, 770.0
V_MIN, V_MAX = -0.10, 0.04
ROW_Y0, ROW_DY = 176, 64
BAND = 0.03


def x_of(v: float) -> float:
    return PLOT_L + (v - V_MIN) / (V_MAX - V_MIN) * (PLOT_R - PLOT_L)


def fmt(v: float) -> str:
    s = f"{abs(v):.4f}"
    return (MINUS + s) if round(v, 4) < 0 else s


def num(v: float) -> str:
    """Compact coordinate text."""
    return f"{v:.1f}".rstrip("0").rstrip(".")


def load(results: Path):
    raw = results.read_bytes()
    data = json.loads(raw)
    block = data["conditions"]["nominal"]["gap_b"]
    rows = []
    for arm, _tag, _shape in ARMS:
        p = block[arm]["pooled"]
        assert p["alpha"] == 0.05, (arm, p["alpha"])
        rows.append(dict(arm=arm, est=p["estimate"], low=p["low"], high=p["high"], n=p["n"]))
    ns = {r["n"] for r in rows}
    assert len(ns) == 1, f"arms disagree on n: {ns}"
    return rows, ns.pop(), data.get("data", ""), hashlib.sha256(raw).hexdigest()[:16]


def cross_check(rows, md_path: Path) -> str:
    """Compare the rounded JSON values with the Gap_B table in RESULTS.md."""
    if not md_path.exists():
        return f"RESULTS.md not found beside results.json ({md_path}): cross-check skipped"
    text = md_path.read_text(encoding="utf-8")
    m = re.search(r"^## Gap_B[^\n]*\n(.*?)(?=^## )", text, re.S | re.M)
    if not m:
        raise SystemExit("cross-check: no 'Gap_B' section in RESULTS.md")
    pat = re.compile(
        r"^\|\s*nominal\s*\|\s*(\w+)\s*\|\s*(-?\d\.\d{4}) \((-?\d\.\d{4}) to (-?\d\.\d{4})\)\s*\|", re.M
    )
    md = {a: (float(e), float(lo), float(hi)) for a, e, lo, hi in pat.findall(m.group(1))}
    bad = []
    for r in rows:
        got = md.get(r["arm"])
        want = (round(r["est"], 4), round(r["low"], 4), round(r["high"], 4))
        if got is None or any(abs(a - b) > 1e-9 for a, b in zip(got, want)):
            bad.append((r["arm"], got, want))
    if bad:
        raise SystemExit(f"cross-check FAILED, RESULTS.md and results.json disagree: {bad}")
    return f"cross-check ok: {len(rows)} arms match the Gap_B table in {md_path.name}"


def marker(shape: str, cx: float, cy: float, c: dict) -> str:
    fill = f'fill="{c["mark"]}" stroke="{c["bg"]}" stroke-width="2"'
    r = 8.0
    if shape == "circle":
        return f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" {fill}/>'
    if shape == "square":
        return f'<rect x="{num(cx - r)}" y="{num(cy - r)}" width="{num(2 * r)}" height="{num(2 * r)}" {fill}/>'
    if shape == "diamond":
        d = r * 1.3
        pts = [(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)]
    elif shape == "tri_up":
        d = r * 1.25
        pts = [(cx, cy - d), (cx + d, cy + d * 0.8), (cx - d, cy + d * 0.8)]
    elif shape == "tri_down":
        d = r * 1.25
        pts = [(cx, cy + d), (cx + d, cy - d * 0.8), (cx - d, cy - d * 0.8)]
    elif shape == "hexagon":
        d = r * 1.15
        pts = [(cx - d, cy), (cx - d / 2, cy - d * 0.87), (cx + d / 2, cy - d * 0.87),
               (cx + d, cy), (cx + d / 2, cy + d * 0.87), (cx - d / 2, cy + d * 0.87)]
    else:
        raise ValueError(shape)
    return f'<polygon points="{" ".join(num(x) + "," + num(y) for x, y in pts)}" {fill}/>'


def build(rows, n_units: int, source_note: str, digest: str, theme: str) -> str:
    c = THEMES[theme]
    ink, muted = c["ink"], c["muted"]
    out: list[str] = []
    add = out.append

    last_row_y = ROW_Y0 + ROW_DY * (len(rows) - 1)
    band_top = ROW_Y0 - 38
    band_bot = last_row_y + 40
    axis_y = band_bot

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'role="img" aria-labelledby="t d" font-family="{FONT}">')
    add('<title id="t">Closed-loop minus open-loop lower-bound coverage on NASA C-MAPSS, six arms</title>')
    desc = "; ".join(
        f'{r["arm"]} {fmt(r["est"])} (0.05 interval {fmt(r["low"])} to {fmt(r["high"])})' for r in rows
    )
    add(f'<desc id="d">Nominal condition, pooled over {n_units} evaluation units, closed loop minus open loop, '
        f'paired by unit. {desc}. The band of plus and minus 0.03 and zero are marked. '
        f'C-MAPSS is simulated by NASA\'s engine model. Not field data. '
        f'Source: closed-loop-v3 benchmarks/results.json (sha256 {digest}), Gap_B, nominal, pooled.</desc>')
    add(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["bg"]}" stroke="{c["border"]}"/>')

    # Header.
    add(f'<text x="24" y="40" font-size="23" font-weight="700" fill="{ink}">'
        f'What closing the loop did to lower-bound coverage</text>')
    add(f'<text x="24" y="68" font-size="16" fill="{muted}">'
        f'Nominal condition, pooled over {n_units} units. Closed loop minus open loop, paired by unit.</text>')
    add(f'<rect x="24" y="82" width="4" height="26" fill="{c["amber"]}"/>')
    add(f'<text x="38" y="102" font-size="18" font-weight="700" fill="{ink}">'
        f"C-MAPSS, simulated by NASA's engine model. Not field data.</text>")

    # Band, its edges, zero line.
    xb0, xb1, x0 = x_of(-BAND), x_of(BAND), x_of(0.0)
    add(f'<rect x="{num(xb0)}" y="{band_top}" width="{num(xb1 - xb0)}" height="{band_bot - band_top}" '
        f'fill="{c["band"]}" fill-opacity="{c["band_op"]}"/>')
    for xe in (xb0, xb1):
        add(f'<line x1="{num(xe)}" y1="{band_top}" x2="{num(xe)}" y2="{band_bot}" stroke="{c["band_edge"]}" '
            f'stroke-width="1.5" stroke-dasharray="5 4"/>')
    add(f'<line x1="{num(x0)}" y1="{band_top}" x2="{num(x0)}" y2="{band_bot}" stroke="{ink}" stroke-width="2"/>')
    add(f'<text x="{num(xb0)}" y="{band_top - 8}" font-size="15" text-anchor="middle" fill="{muted}">{MINUS}0.03</text>')
    add(f'<text x="{num(xb1)}" y="{band_top - 8}" font-size="15" text-anchor="middle" fill="{muted}">+0.03</text>')
    add(f'<text x="{num((xb0 + xb1) / 2)}" y="{band_top - 8}" font-size="15" font-weight="700" '
        f'text-anchor="middle" fill="{ink}">band</text>')

    # Axis.
    add(f'<line x1="{num(PLOT_L)}" y1="{axis_y}" x2="{num(PLOT_R)}" y2="{axis_y}" stroke="{c["rule"]}" stroke-width="1.5"/>')
    for tv, label in ((-0.10, f"{MINUS}0.10"), (-0.05, f"{MINUS}0.05"), (0.0, "0"), (0.04, "+0.04")):
        xt = x_of(tv)
        add(f'<line x1="{num(xt)}" y1="{axis_y}" x2="{num(xt)}" y2="{axis_y + 6}" stroke="{c["rule"]}" stroke-width="1.5"/>')
        anchor = "start" if tv == V_MIN else ("end" if tv == V_MAX else "middle")
        weight = ' font-weight="700"' if tv == 0.0 else ""
        add(f'<text x="{num(xt)}" y="{axis_y + 26}" font-size="15" text-anchor="{anchor}"{weight} fill="{muted if tv else ink}">{label}</text>')
    add(f'<text x="{num(PLOT_L)}" y="{axis_y + 50}" font-size="16" fill="{ink}">closed loop covers less</text>')
    add(f'<text x="{num(PLOT_R)}" y="{axis_y + 50}" font-size="16" text-anchor="end" fill="{ink}">more</text>')

    # Group separator between the v0.2 arms and the v0.3 arms.
    first_v03 = [r["arm"] for r in rows].index(FIRST_V03_ARM)
    sep_y = ROW_Y0 + ROW_DY * first_v03 - ROW_DY / 2
    add(f'<line x1="24" y1="{num(sep_y)}" x2="{W - 24}" y2="{num(sep_y)}" stroke="{c["rule"]}" '
        f'stroke-width="1" stroke-dasharray="2 4"/>')
    add(f'<text x="330" y="{num(sep_y + 20)}" font-size="14" fill="{muted}">arms below were added in v0.3</text>')

    # Rows.
    shapes = {a: s for a, _t, s in ARMS}
    tags = {a: t for a, t, _s in ARMS}
    for i, r in enumerate(rows):
        cy = ROW_Y0 + ROW_DY * i
        xl, xh, xe = x_of(r["low"]), x_of(r["high"]), x_of(r["est"])
        add(f'<text x="24" y="{cy - 6}" font-size="22" font-weight="700" fill="{ink}">{r["arm"]}</text>')
        add(f'<text x="86" y="{cy - 6}" font-size="16" fill="{muted}">{tags[r["arm"]]}</text>')
        add(f'<text x="86" y="{cy + 17}" font-size="16" fill="{ink}">'
            f'{fmt(r["est"])} ({fmt(r["low"])} to {fmt(r["high"])})</text>')
        add(f'<line x1="{num(xl)}" y1="{cy}" x2="{num(xh)}" y2="{cy}" stroke="{c["mark"]}" stroke-width="3.5" stroke-linecap="butt"/>')
        for xc in (xl, xh):
            add(f'<line x1="{num(xc)}" y1="{cy - 8}" x2="{num(xc)}" y2="{cy + 8}" stroke="{c["mark"]}" stroke-width="3.5"/>')
        add(marker(shapes[r["arm"]], xe, cy, c))

    # Footer.
    fy = axis_y + 82
    add(f'<text x="24" y="{fy}" font-size="15" fill="{muted}">'
        f'Mark: estimate. Bar: interval at level 0.05, descriptive.</text>')
    add(f'<text x="24" y="{fy + 22}" font-size="15" fill="{muted}">'
        f'Registered verdicts use a stricter level and are in the table above.</text>')
    add("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", type=Path, default=Path(os.environ.get("CLOSED_LOOP_V3_RESULTS", DEFAULT_RESULTS)))
    ap.add_argument("--out", type=Path, default=ROOT / "assets")
    ap.add_argument("--check", action="store_true", help="do not write; exit 1 if files on disk differ")
    args = ap.parse_args()

    if not args.results.exists():
        print(f"results.json not found: {args.results}", file=sys.stderr)
        return 2
    rows, n_units, _data_note, digest = load(args.results)
    print(cross_check(rows, args.results.with_name("RESULTS.md")))
    for r in rows:
        print(f'  {r["arm"]:<4} {r["est"]:+.4f}  ({r["low"]:+.4f} to {r["high"]:+.4f})  n={r["n"]}')

    status = 0
    for theme in ("light", "dark"):
        svg = build(rows, n_units, _data_note, digest, theme)
        target = args.out / f"gap-nominal-{theme}.svg"
        if args.check:
            same = target.exists() and target.read_bytes() == svg.encode("utf-8")
            print(f"{target.name}: {'same' if same else 'DIFFERENT'}")
            status |= 0 if same else 1
        else:
            args.out.mkdir(parents=True, exist_ok=True)
            target.write_bytes(svg.encode("utf-8"))  # LF endings, UTF-8
            print(f"wrote {target} ({len(svg)} bytes)")
    return status


if __name__ == "__main__":
    sys.exit(main())
