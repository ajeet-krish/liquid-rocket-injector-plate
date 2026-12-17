#!/usr/bin/env python3
"""Build the three standalone Rev B3 ASME Y14.5-2018 A3 drawing sheets."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
WORK_ROOT = ROOT / "build" / "drawings_work"
SOURCE_DESIGN = ROOT / "rocket_injector_thick_plate.sc"
FINAL_DIR = ROOT / "drawings"
CLI = "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
DATE = "2026-12-17"

MASS_DOME = "3186.492"
MASS_BAFFLE = "355.880"
MASS_FACEPLATE = "3654.009"
MASS_RING = "1467.903"
MASS_ORING = "3.080"
MASS_TOTAL = "8670.445"


def run_cli(design: Path, commands: list[dict[str, Any]], tag: str) -> list[Any]:
    design.parent.mkdir(parents=True, exist_ok=True)
    script_path = design.parent / f"{tag}.json"
    script_path.write_text(
        json.dumps({"commands": commands}, indent=2), encoding="utf-8"
    )
    proc = subprocess.run(
        [
            CLI,
            "run",
            str(script_path),
            "--in",
            str(design),
            "--save",
            str(design),
            "--results",
            "--quiet",
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(f"CLI step failed: {tag}", file=sys.stderr)
        print(proc.stderr[-4000:], file=sys.stderr)
        print(proc.stdout[-3000:], file=sys.stderr)
        raise SystemExit(1)
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        print(f"Could not parse CLI output for {tag}: {exc}", file=sys.stderr)
        print(proc.stdout[:3000], file=sys.stderr)
        raise


class SheetBuilder:
    def __init__(self, key: str, drawing_name: str, filename: str):
        self.key = key
        self.drawing_name = drawing_name
        self.filename = filename
        self.sheet_root = WORK_ROOT / key
        self.design = self.sheet_root / "variants" / "thick_plate.sc"
        self.drawings_dir = self.sheet_root / "drawings"
        if self.sheet_root.exists():
            shutil.rmtree(self.sheet_root)
        self.drawings_dir.mkdir(parents=True, exist_ok=True)
        self.design.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SOURCE_DESIGN, self.design)
        self.sheet_id = ""
        self.ids: dict[str, Any] = {}

    def open_cmd(self) -> dict[str, Any]:
        return {"command": "drawing.open", "params": {"drawing": self.drawing_name}}

    def run(
        self, commands: list[dict[str, Any]], tag: str, open_drawing: bool = True
    ) -> list[Any]:
        cmds = [self.open_cmd()] + commands if open_drawing else commands
        results = run_cli(self.design, cmds, f"{self.key}_{tag}")
        return results[1:] if open_drawing else results

    def create(self, commands: list[dict[str, Any]], tag: str) -> list[Any]:
        return self.run(commands, tag, open_drawing=False)


def note(
    anchor: dict[str, Any],
    at: list[float],
    content: str,
    cap: float = 2.2,
    align: str = "left",
) -> dict[str, Any]:
    return {
        "command": "drawing.note.add",
        "params": {
            "anchor": anchor,
            "at": at,
            "content": content,
            "cap_mm": cap,
            "align": align,
        },
    }


def dim_cmd(view_id: str, kind: dict[str, Any], **kwargs: Any) -> dict[str, Any]:
    params: dict[str, Any] = {"view": view_id, "kind": kind}
    params.update(kwargs)
    return {"command": "drawing.dimension.add", "params": params}


def line_stroke(a: list[float], b: list[float], style: str = "thin") -> dict[str, Any]:
    return {"stroke": {"path": [{"type": "line", "a": a, "b": b}], "line": style}}


def text_piece(
    at: list[float], text: str, cap: float = 2.1, align: str = "left"
) -> dict[str, Any]:
    return {
        "text": {"at": at, "content": [{"text": text}], "cap_mm": cap, "align": align}
    }


def circle_path(
    center: list[float], radius: float, style: str = "thin"
) -> dict[str, Any]:
    return {
        "stroke": {
            "path": [
                {
                    "type": "arc",
                    "center": center,
                    "radius": radius,
                    "start": 0,
                    "sweep": math.pi,
                },
                {
                    "type": "arc",
                    "center": center,
                    "radius": radius,
                    "start": math.pi,
                    "sweep": math.pi,
                },
            ],
            "line": style,
        }
    }


def arrow_line(
    a: list[float], b: list[float], head: float = 1.9, style: str = "thin"
) -> list[dict[str, Any]]:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length < 1e-6:
        return []
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip1 = [b[0] - ux * head + px * head * 0.55, b[1] - uy * head + py * head * 0.55]
    tip2 = [b[0] - ux * head - px * head * 0.55, b[1] - uy * head - py * head * 0.55]
    return [
        line_stroke(a, b, style),
        line_stroke(tip1, b, style),
        line_stroke(tip2, b, style),
    ]


def define_item_balloon(
    builder: SheetBuilder,
    name: str,
    number: str,
    center: list[float],
    tip: list[float],
    radius: float = 3.4,
    cap: float = 2.8,
) -> None:
    cx, cy = center
    dx, dy = tip[0] - cx, tip[1] - cy
    length = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    start = [cx + ux * radius, cy + uy * radius]
    tx, ty = tip[0], tip[1]
    a = 2.6
    ah = 0.95
    pieces: list[dict[str, Any]] = [
        circle_path(center, radius, "visible"),
        {
            "stroke": {
                "path": [{"type": "line", "a": start, "b": [tx, ty]}],
                "line": "thin",
            }
        },
        {
            "stroke": {
                "path": [
                    {
                        "type": "line",
                        "a": [tx - ux * a + px * ah, ty - uy * a + py * ah],
                        "b": [tx, ty],
                    }
                ],
                "line": "thin",
            }
        },
        {
            "stroke": {
                "path": [
                    {
                        "type": "line",
                        "a": [tx - ux * a - px * ah, ty - uy * a - py * ah],
                        "b": [tx, ty],
                    }
                ],
                "line": "thin",
            }
        },
        text_piece([cx, cy - cap * 0.52], number, cap=cap, align="centre"),
    ]
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": name, "pieces": pieces},
            }
        ],
        f"define_{name}",
    )[0]
    symbol_id = res["symbol"]
    builder.ids[name] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": [0, 0],
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        f"place_{name}",
    )[0]
    builder.ids[f"{name}_placement"] = res["placement"]


def place_sheet_symbol(
    builder: SheetBuilder, name: str, pieces: list[dict[str, Any]], tag: str
) -> None:
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": name, "pieces": pieces},
            }
        ],
        f"define_{tag}",
    )[0]
    symbol_id = res["symbol"]
    builder.ids[name] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": [0, 0],
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        f"place_{tag}",
    )[0]
    builder.ids[f"{name}_placement"] = res["placement"]


def build_bom_symbol(builder: SheetBuilder) -> None:
    widths = [10.0, 49.0, 10.0, 36.0, 21.0]
    row_h = 4.25
    rows = [
        ["ITEM", "PART NAME", "QTY", "MATERIAL", "UNIT MASS (g)"],
        ["1", "injector_dome (DOME/MANIFOLD)", "1", "316L SS", MASS_DOME],
        ["2", "baffle_plate (BAFFLE PLATE)", "1", "316L SS", MASS_BAFFLE],
        ["3", "injector_faceplate (SHOWERHEAD)", "1", "316L SS", MASS_FACEPLATE],
        ["4", "chamber_adapter_ring", "1", "316L SS", MASS_RING],
        ["5", "upper manifold seal", "1", "PTFE / FKM (Viton)", MASS_ORING],
        ["6", "lower chamber seal", "1", "Metallic C-Seal / FFKM", MASS_ORING],
        ["REF", "12X SHCS + NUTS/WASHERS", "12", "STEEL (REF)", "REF"],
    ]
    nrows = len(rows)
    table_w, table_h = sum(widths), row_h * nrows
    pieces: list[dict[str, Any]] = []
    pieces.append(
        {
            "stroke": {
                "path": [
                    {"type": "line", "a": [0, 0], "b": [table_w, 0]},
                    {"type": "line", "a": [table_w, 0], "b": [table_w, table_h]},
                    {"type": "line", "a": [table_w, table_h], "b": [0, table_h]},
                    {"type": "line", "a": [0, table_h], "b": [0, 0]},
                ],
                "line": "visible",
            }
        }
    )
    for r in range(1, nrows):
        y = r * row_h
        pieces.append(line_stroke([0, y], [table_w, y], "thin"))
    x = 0.0
    for w in widths[:-1]:
        x += w
        pieces.append(line_stroke([x, 0], [x, table_h], "thin"))
    for r, row in enumerate(rows):
        y = (nrows - 1 - r) * row_h + 1.35
        x = 0.0
        for c, cell in enumerate(row):
            align = "centre" if c in (0, 2, 4) else "left"
            tx = x + (widths[c] / 2.0 if align == "centre" else 1.2)
            cell_cap = 1.70
            pieces.append(text_piece([tx, y], cell, cap=cell_cap, align=align))
            x += widths[c]
    res = builder.run(
        [
            {
                "command": "drawing.symbol.define",
                "params": {"name": "BOM_TABLE", "pieces": pieces},
            }
        ],
        "bom_define",
    )[0]
    symbol_id = res["symbol"]
    builder.ids["bom_symbol"] = symbol_id
    res = builder.run(
        [
            {
                "command": "drawing.symbol.place",
                "params": {
                    "anchor": {"sheet": builder.sheet_id},
                    "at": [278.0, 74.0],
                    "symbol": symbol_id,
                    "scale": 1,
                    "angle": 0,
                },
            }
        ],
        "bom_place",
    )[0]
    builder.ids["bom_placement"] = res["placement"]


def repoint_scdwg_source(path: Path) -> None:
    with zipfile.ZipFile(path) as zf:
        entries = [(info, zf.read(info.filename)) for info in zf.infolist()]
    drawing = json.loads(
        next(data for info, data in entries if info.filename == "drawing.json")
    )
    for source in drawing.get("sources", []):
        if "path" in source:
            source["path"] = "../rocket_injector_thick_plate.sc"
    new_drawing = json.dumps(drawing, separators=(",", ":")).encode("utf-8")
    tmp = path.with_suffix(".scdwg.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        for info, data in entries:
            if info.filename == "drawing.json":
                data = new_drawing
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zf.writestr(zi, data)
    tmp.replace(path)


def finalize_sheet(sb: SheetBuilder, name: str, preview_png: bool = False) -> None:
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    scdwg = FINAL_DIR / f"{name}.scdwg"
    pdf = FINAL_DIR / f"{name}_revB3.pdf"
    png = FINAL_DIR / f"{name}_revB3.png"
    check_json = sb.sheet_root / f"{sb.key}_check.json"
    proc = subprocess.run(
        [CLI, "check", str(sb.design), "--json-out", str(check_json)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    check = json.loads(check_json.read_text(encoding="utf-8"))
    drawings = check.get("drawings", [])
    if not drawings:
        print(f"{name} drawing.check found no drawing", file=sys.stderr)
        raise SystemExit(1)
    for item in drawings:
        counts = item.get("check", {}).get("counts", [])
        print(f"{name} drawing.check counts: {counts}")
        findings = item.get("check", {}).get("findings", [])
        allowed = {"overridden"}
        bad = [f for f in findings if f.get("kind") not in allowed]
        if bad:
            print(f"{name} drawing.check findings ({len(bad)}):")
            print(json.dumps(bad[:20], indent=1))
    sb.run(
        [
            {
                "command": "drawing.save_file",
                "params": {"drawing": sb.drawing_name, "path": str(scdwg)},
            },
            {
                "command": "drawing.export",
                "params": {"sheet": sb.sheet_id, "format": "pdf", "path": str(pdf)},
            },
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(png),
                    "dpi": 300,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            },
        ],
        "final_exports",
    )
    repoint_scdwg_source(scdwg)
    print(f"{name} exported: {scdwg.name}, {pdf.name}, {png.name}")


def view_info(
    builder: SheetBuilder, view_id: str, tag: str = "vinspect"
) -> dict[str, Any]:
    res = builder.run(
        [{"command": "drawing.view.inspect", "params": {"view": view_id}}], tag
    )[0]
    return res


def parse_scale(text: str) -> float:
    a, b = text.split(":")
    return float(a) / float(b)


def model_to_paper(info: dict[str, Any], p3: list[float]) -> list[float]:
    xvec = info["direction"]["x"]
    yvec = info["direction"]["y"]
    u = p3[0] * xvec[0] + p3[1] * xvec[1] + p3[2] * xvec[2]
    v = p3[0] * yvec[0] + p3[1] * yvec[1] + p3[2] * yvec[2]
    ext = info["extents"]
    uc = (ext["min"][0] + ext["max"][0]) / 2.0
    vc = (ext["min"][1] + ext["max"][1]) / 2.0
    scale = parse_scale(info["settings"]["scale"]["value"])
    place = info["place"]["at"]
    return [place[0] + (u - uc) * scale, place[1] + (v - vc) * scale]


def crop_circle_detail(
    builder: SheetBuilder,
    scratch_png: Path,
    center_paper: list[float],
    radius_parent: float,
    target_center: list[float],
    target_radius_sheet: float,
    out_path: Path,
) -> None:
    img = Image.open(scratch_png).convert("L")
    ppm = img.width / 420.0
    cx, cy = center_paper
    box = (
        round((cx - radius_parent) * ppm),
        round((297.0 - (cy + radius_parent)) * ppm),
        round((cx + radius_parent) * ppm),
        round((297.0 - (cy - radius_parent)) * ppm),
    )
    crop = img.crop(box)
    target_px = int(round(2.0 * target_radius_sheet * 450.0 / 25.4))
    crop = crop.resize((target_px, target_px), Image.LANCZOS)
    white = Image.new("L", crop.size, 255)
    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).ellipse((1, 1, crop.size[0] - 1, crop.size[1] - 1), fill=255)
    out = Image.composite(crop, white, mask).filter(ImageFilter.MaxFilter(3))
    out.save(out_path)
    builder.run(
        [
            {
                "command": "drawing.image.add",
                "params": {
                    "file": str(out_path),
                    "rect_mm": [
                        target_center[0] - target_radius_sheet,
                        target_center[1] - target_radius_sheet,
                        target_center[0] + target_radius_sheet,
                        target_center[1] + target_radius_sheet,
                    ],
                    "sheet": builder.sheet_id,
                },
            }
        ],
        "detail_image",
    )


def dome_in_material(x: float, z: float) -> bool:
    r = abs(x)
    if z < 16.5 or z > 106.0:
        return False
    if z < 18.0:
        return 90.0 <= r <= 93.0
    if z < 32.0:
        if r < 60.0 or r > 93.0:
            return False
        if 76.5 <= r <= 85.5:
            return False
        if r > 91.5 and z > 30.5 and (r - 91.5) ** 2 + (z - 30.5) ** 2 > 1.5**2:
            return False
        return True
    if z < 39.0:
        if r < 60.0:
            return False
        if r <= 68.0:
            return True
        if z <= 36.0 and r <= 72.0 and (r - 72.0) ** 2 + (z - 36.0) ** 2 >= 16.0:
            return True
        return False
    if z <= 106.0:
        outer_dome = (
            68.0 * max(0.0, 1.0 - ((z - 39.0) / 32.0) ** 2) ** 0.5 if z <= 71.0 else 0.0
        )
        outer = max(outer_dome, 24.0)
        inner_dome = (
            60.0 * max(0.0, 1.0 - ((z - 39.0) / 24.0) ** 2) ** 0.5 if z <= 63.0 else 0.0
        )
        inner = max(inner_dome, 16.0)
        return inner <= r <= outer
    return False


def make_dome_hatch(
    map_pt,
    spacing: float = 2.8,
    clip_circle: tuple[float, float, float] | None = None,
    xlim=(-95.0, 95.0),
    zlim=(14.0, 107.0),
) -> list[dict[str, Any]]:
    segs: list[tuple[list[float], list[float]]] = []
    step_node = 0.25
    c = xlim[0] + zlim[0]
    cmax = xlim[1] + zlim[1]
    while c <= cmax:
        t = xlim[0]
        inside = False
        start_pt = None
        prev_ok = None
        while t <= xlim[1] + 1e-9:
            z = c - t
            ok = zlim[0] <= z <= zlim[1] and dome_in_material(t, z)
            if ok and clip_circle is not None:
                cx, cz, cr = clip_circle
                if (t - cx) ** 2 + (z - cz) ** 2 > cr * cr:
                    ok = False
            if ok and not inside:
                inside = True
                start_pt = [t, z]
                prev_ok = [t, z]
            elif ok and inside:
                prev_ok = [t, z]
            elif not ok and inside:
                inside = False
                if start_pt is not None and prev_ok is not None:
                    p0 = map_pt(start_pt[0], start_pt[1])
                    p1 = map_pt(prev_ok[0], prev_ok[1])
                    if (p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 > 0.1**2:
                        segs.append((p0, p1))
            t += step_node
        if inside and start_pt is not None and prev_ok is not None:
            p0 = map_pt(start_pt[0], start_pt[1])
            p1 = map_pt(prev_ok[0], prev_ok[1])
            if (p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 > 0.1**2:
                segs.append((p0, p1))
        c += spacing * (2.0**0.5)
    pieces: list[dict[str, Any]] = []
    for a, b in segs:
        pieces.append(line_stroke(list(a), list(b), "thin"))
    return pieces


# ---------------------------------------------------------------------------
# SHEET 1 : ASSEMBLY
# ---------------------------------------------------------------------------
def build_sheet1() -> None:
    sb = SheetBuilder("sheet1", "INJ-101-ASSY", "inj_101_assy")
    title_overrides = {
        "title": "LIQUID ROCKET INJECTOR ASSEMBLY",
        "identification_number": "INJ-101-ASSY",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "1 OF 3",
        "material": "316L SS + PTFE/FKM / C-SEAL",
        "finish": "SEE NOTES",
        "mass": f"{MASS_TOTAL} g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "1:1",
        "document_type": "ASSEMBLY",
        "document_status": "FOR MFG",
        "language": "EN",
        "revision": "Rev B3",
        "department": "MECHANICAL ENG",
    }
    top_pos = [300.0, 203.0]
    sec_pos = [114.0, 205.0]
    bottom_pos = [76.0, 91.0]

    commands = [
        {
            "command": "drawing.create",
            "params": {
                "name": sb.drawing_name,
                "template": "iso-a3-part",
                "first_sheet_paper": {
                    "size": {"standard": "a3"},
                    "orientation": "landscape",
                    "dpi": 300,
                },
                "projection": "third",
                "units": "mm",
            },
        },
        {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
        {
            "command": "drawing.view.base",
            "params": {
                "sheet": "Sheet 1",
                "view": "top",
                "scale": "0.65:1",
                "position_mm": top_pos,
                "visual_style": "visible",
                "tangent_edges": "hide",
            },
        },
    ]
    res = sb.create(commands, "views_top")
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    top_id = res[2]["view"]
    sb.ids["sheet1"] = sb.sheet_id
    sb.ids["top"] = top_id

    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "bottom",
                    "scale": "0.55:1",
                    "position_mm": bottom_pos,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
            {
                "command": "drawing.view.section",
                "params": {
                    "parent": top_id,
                    "line": {
                        "kind": "full",
                        "points": [[-102, 0], [102, 0]],
                        "arrows": "left",
                    },
                    "place": {"at": sec_pos},
                },
            },
            {
                "command": "drawing.sheet.set",
                "params": {
                    "sheet": sb.sheet_id,
                    "title_block_overrides": title_overrides,
                },
            },
        ],
        "views_bottom_section",
    )
    bottom_id = res[0]["view"]
    section_id = res[1]["view"]
    sb.ids["bottom"] = bottom_id
    sb.ids["section"] = section_id
    # section scale 1:1
    sb.run(
        [
            {
                "command": "drawing.view.edit",
                "params": {
                    "view": section_id,
                    "set": {"scale": "1:1", "place": {"at": sec_pos}},
                },
            }
        ],
        "section_scale",
    )
    # iso reference upper right
    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "iso_front_right",
                    "scale": "0.20:1",
                    "position_mm": [383.0, 245.0],
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            }
        ],
        "views_iso",
    )
    iso_id = res[0]["view"]
    sb.ids["iso"] = iso_id

    build_bom_symbol(sb)

    top_info = view_info(sb, top_id, "vinspect_top")
    sec_info = view_info(sb, section_id, "vinspect_sec")
    bottom_info = view_info(sb, bottom_id, "vinspect_bottom")
    for nm, inf in [("top", top_info), ("sec", sec_info), ("bottom", bottom_info)]:
        print(
            nm,
            "boundary",
            inf.get("boundary_mm"),
            "extents",
            inf.get("extents"),
            "place",
            inf.get("place"),
            "scale",
            inf.get("settings", {}).get("scale", {}).get("value"),
        )

    # helper to map section model Z
    def sp(x: float, z: float) -> list[float]:
        return model_to_paper(sec_info, [x, 0.0, z])

    def tp(x: float, y: float) -> list[float]:
        return model_to_paper(top_info, [x, y, 0.0])

    # ---- Dimensions ----
    dim_specs: list[tuple[str, dict[str, Any]]] = []
    # Top view: outer flange OD, bolt circle BCD, bolt hole diameter callout via radial, inlet OD/ID.
    dim_specs += [
        (
            "flange_od",
            dim_cmd(
                top_id,
                {"overall": {"body": "injector_dome", "direction": "horizontal"}},
                line_through_mm=[top_pos[0], top_pos[1] + 75.0],
                decimals=1,
                override_text="Ø186.0",
            ),
        ),
        (
            "inlet_od",
            dim_cmd(
                top_id,
                {"radial": {"edge": [24.0, 0.0, 106.0]}},
                override_text="Ø48.0",
                text_to_mm=[top_pos[0] + 25.0, top_pos[1] + 18.0],
                decimals=1,
            ),
        ),
        (
            "inlet_id",
            dim_cmd(
                top_id,
                {"radial": {"edge": [16.0, 0.0, 106.0]}},
                override_text="Ø32.0",
                text_to_mm=[top_pos[0] - 22.0, top_pos[1] + 18.0],
                decimals=1,
            ),
        ),
        (
            "bolt_hole",
            dim_cmd(
                top_id,
                {"radial": {"edge": [74.045, -42.75, 32.0]}},
                override_text="12X Ø9.0 THRU",
                text_to_mm=[346.0, 130.0],
                decimals=1,
            ),
        ),
    ]
    # Section A-A: overall height, flange thickness, faceplate thickness, ring thickness, chamber bore.
    dim_specs += [
        (
            "overall_h",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "chamber_adapter_ring", "index": 2},
                        "b": {"body": "injector_dome", "index": 12},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[223.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "flange_t",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_dome", "index": 27},
                        "b": {"body": "injector_dome", "index": 2},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[214.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "faceplate_t",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_faceplate", "index": 2},
                        "b": {"body": "injector_faceplate", "index": 21},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[214.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "ring_t",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "chamber_adapter_ring", "index": 2},
                        "b": {"body": "chamber_adapter_ring", "index": 15},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[214.0, sec_pos[1]],
                decimals=1,
            ),
        ),
    ]
    dim_results = sb.run([c for _, c in dim_specs], "dimensions")
    for (key, _), r in zip(dim_specs, dim_results):
        sb.ids[key] = r.get("dimension", r)

    # ---- Notes ----
    notes_text = (
        "GENERAL ASSEMBLY NOTES:\n"
        "1. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM; ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC.\n"
        "2. CLEAN ALL WETTED PROPELLANT SURFACES FOR OXYGEN/PROPELLANT SERVICE PER ASTM G93 LEVEL A.\n"
        "3. INSTALL UPPER PTFE/FKM (VITON) SEAL AND LOWER METALLIC C-SEAL / FFKM CLEAN AND DRY INTO GLANDS; TORQUE 12X FLANGE FASTENERS IN STAR SEQUENCE.\n"
        "4. PROOF-PRESSURE TEST HYDROSTATICALLY AND LEAK-TEST WITH GN2 WITH ZERO PRESSURE DECAY OVER 15 MIN.\n"
        "5. BRAZE OR TACK-WELD BAFFLE PLATE TO Ø116.0 SHOULDER AFTER CNC MACHINING TO REACT FORWARD PROPELLANT DELTA-P (DO NOT RELY ON SLIP FIT ALONE).\n"
        "6. SHOWN: THICK-PLATE BAFFLED CONFIGURATION (INTERCHANGEABLE WITH BASELINE FACEPLATE ON IDENTICAL 12-BOLT FLANGE)."
    )
    sb.run(
        [
            note({"sheet": sb.sheet_id}, [14, 26], notes_text, cap=1.30, align="left"),
            note(
                {"sheet": sb.sheet_id},
                [300, 136],
                "TOP VIEW (+Z)  SCALE 0.65:1",
                cap=2.0,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [76, 35.5],
                "BOTTOM VIEW (-Z)  SCALE 0.55:1",
                cap=1.8,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [383, 269],
                "ISOMETRIC REFERENCE",
                cap=1.6,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [383, 265.5],
                "SCALE 0.20:1",
                cap=1.5,
                align="center",
            ),
        ],
        "notes",
    )

    # Bottom view summary callout leader note anchored to an orifice edge.
    sb.run(
        [
            {
                "command": "drawing.note.add",
                "params": {
                    "anchor": {"edge": {"view": bottom_id, "edge": [51.6, 0.0, 0.0]}},
                    "at": [60, 32],
                    "content": "49X ORIFICES ON 3 CONCENTRIC RINGS + CENTER;\nSEE INJ-101-002",
                    "cap_mm": 1.75,
                    "align": "left",
                },
            }
        ],
        "bottom_callout",
    )

    # Manual dimension symbol for inlet neck height 35.0 on Section A-A.
    attrs: list[dict[str, Any]] = []
    # extension lines anchored at the neck top and the outer neck-to-dome fillet shoulder
    p_top = sp(24, 106)
    p_shoulder = sp(24, 71)
    line_x = 160.0
    attrs.append(
        line_stroke([p_top[0] + 1.0, p_top[1]], [line_x + 2, p_top[1]], "thin")
    )
    attrs.append(
        line_stroke([p_shoulder[0], p_shoulder[1]], [line_x + 2, p_shoulder[1]], "thin")
    )
    attrs.append(line_stroke([line_x, p_top[1]], [line_x, p_shoulder[1]], "thin"))
    attrs += arrow_line([line_x, p_top[1] + 6], [line_x, p_top[1]], 1.7, "thin")
    attrs += arrow_line(
        [line_x, p_shoulder[1] - 6], [line_x, p_shoulder[1]], 1.7, "thin"
    )
    attrs.append(
        text_piece(
            [line_x + 2.5, (p_top[1] + p_shoulder[1]) / 2 - 1.0],
            "35.0",
            cap=2.0,
            align="left",
        )
    )
    attrs.append(
        text_piece(
            [line_x + 2.5, (p_top[1] + p_shoulder[1]) / 2 - 4.0],
            "INLET NECK",
            cap=1.5,
            align="left",
        )
    )
    place_sheet_symbol(sb, "INLET_NECK_HEIGHT", attrs, "inlet_neck_dim")

    # Item balloons on Section A-A (custom symbols) pointing at each component.
    # component model points mapped to paper
    section_hatch = make_dome_hatch(sp, spacing=2.8)
    place_sheet_symbol(sb, "DOME_SECTION_HATCH", section_hatch, "dome_section_hatch")

    balloons = [
        ("BALLOON_1", "1", [82, 206], sp(-53, 50)),  # dome inner wall
        ("BALLOON_2", "2", [134, 206], sp(30, 39)),  # baffle plate
        ("BALLOON_3", "3", [80, 184], sp(-30, 12)),  # faceplate body clear of orifices
        ("BALLOON_4", "4", [70, 154.5], sp(-62, -3.5)),  # chamber adapter ring
        ("BALLOON_5", "5", [160, 185], sp(66, 16.9)),  # upper seal
        ("BALLOON_6", "6", [160, 154.5], sp(66, 1.1)),  # lower seal
    ]
    for name, number, center, tip in balloons:
        define_item_balloon(sb, name, number, center, tip)

    # Chamber bore diameter Ø120.0 in the lower open bore of the section.
    bore_pieces: list[dict[str, Any]] = []
    bx0, bx1 = sp(-60, -9)[0], sp(60, -9)[0]
    by = sp(0, -9)[1]
    bore_pieces.append(line_stroke([bx0, by], [bx1, by], "thin"))
    bore_pieces += arrow_line([bx0 + 8, by], [bx0, by], 1.8, "thin")
    bore_pieces += arrow_line([bx1 - 8, by], [bx1, by], 1.8, "thin")
    bore_pieces.append(
        text_piece([(bx0 + bx1) / 2.0, by + 1.4], "Ø120.0", cap=2.0, align="centre")
    )
    place_sheet_symbol(sb, "CHAMBER_BORE_DIM", bore_pieces, "chamber_bore_dim")

    # Bolt-circle pitch circle and BCD callout on Top View.
    bcd_pieces: list[dict[str, Any]] = []
    bcd_pieces.append(circle_path([top_pos[0], top_pos[1]], 81.0 * 0.65, "thin"))
    hole_x = top_pos[0] + 85.5 * 0.65
    hole_y = top_pos[1]
    bcd_pieces += arrow_line([366.0, 197.0], [hole_x + 0.5, hole_y], 1.8, "thin")
    bcd_pieces.append(text_piece([367.0, 192.0], "Ø162.0 BCD", cap=1.85, align="left"))
    bcd_pieces.append(
        text_piece([367.0, 188.0], "12X EQ SPACED 30°", cap=1.65, align="left")
    )
    place_sheet_symbol(sb, "PITCH_BCD_CALLOUT", bcd_pieces, "pitch_bcd")

    # Preview
    preview = sb.sheet_root / "preview_sheet1.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(preview),
                    "dpi": 150,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "preview_export",
    )
    print("Sheet1 preview:", preview)
    finalize_sheet(sb, "INJ-101-ASSY")


def build_sheet2() -> None:
    sb = SheetBuilder("sheet2", "INJ-101-001", "inj_101_001")
    title_overrides = {
        "title": "INJECTOR DOME / MANIFOLD",
        "identification_number": "INJ-101-001",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "2 OF 3",
        "material": "316L STAINLESS STEEL",
        "finish": "SEE NOTES",
        "mass": f"{MASS_DOME} g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "1:1",
        "document_type": "PART DRAWING",
        "document_status": "FOR MFG",
        "language": "EN",
        "revision": "Rev B3",
        "department": "MECHANICAL ENG",
    }
    hide_others = [
        {"body": b}
        for b in (
            "baffle_plate",
            "injector_faceplate",
            "chamber_adapter_ring",
            "oring_upper",
            "oring_lower",
        )
    ]
    top_pos = [95.0, 205.0]
    sec_pos = [285.0, 205.0]
    detail_center = [333.0, 113.5]
    detail_model_center = [79.6, 24.9]
    detail_model_r = 13.5
    detail_scale = 2.5
    iso_pos = [225.0, 112.0]

    commands = [
        {
            "command": "drawing.create",
            "params": {
                "name": sb.drawing_name,
                "template": "iso-a3-part",
                "first_sheet_paper": {
                    "size": {"standard": "a3"},
                    "orientation": "landscape",
                    "dpi": 300,
                },
                "projection": "third",
                "units": "mm",
            },
        },
        {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
        {
            "command": "drawing.view.base",
            "params": {
                "sheet": "Sheet 1",
                "view": "top",
                "scale": "0.70:1",
                "position_mm": top_pos,
                "hide_bodies": hide_others,
                "visual_style": "visible",
                "tangent_edges": "hide",
            },
        },
    ]
    res = sb.create(commands, "views_top")
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    top_id = res[2]["view"]
    sb.ids["sheet2"] = sb.sheet_id
    sb.ids["top"] = top_id

    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "iso_front_right",
                    "scale": "0.34:1",
                    "position_mm": iso_pos,
                    "hide_bodies": hide_others,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
            {
                "command": "drawing.view.section",
                "params": {
                    "parent": top_id,
                    "line": {
                        "kind": "full",
                        "points": [[-102, 0], [102, 0]],
                        "arrows": "left",
                    },
                    "place": {"at": sec_pos},
                },
            },
            {
                "command": "drawing.sheet.set",
                "params": {
                    "sheet": sb.sheet_id,
                    "title_block_overrides": title_overrides,
                },
            },
        ],
        "views_iso_section",
    )
    iso_id = res[0]["view"]
    section_id = res[1]["view"]
    sb.ids["iso"] = iso_id
    sb.ids["section"] = section_id
    sb.run(
        [
            {
                "command": "drawing.view.edit",
                "params": {
                    "view": section_id,
                    "set": {
                        "scale": "1:1",
                        "place": {"at": sec_pos},
                        "label": {"letter": "B"},
                    },
                },
            }
        ],
        "section_scale",
    )

    top_info = view_info(sb, top_id, "vinspect_top")
    sec_info = view_info(sb, section_id, "vinspect_sec")
    sp = lambda x, z: model_to_paper(sec_info, [x, 0.0, z])
    tp = lambda x, y: model_to_paper(top_info, [x, y, 0.0])

    # Detail D boundary on Section B-B and clean 3:1 detail raster.
    sec_center_paper = sp(detail_model_center[0], detail_model_center[1])
    scratch_png = sb.sheet_root / "scratch_section_600.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(scratch_png),
                    "dpi": 600,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "scratch_export",
    )
    parent_border: list[dict[str, Any]] = [
        circle_path(sec_center_paper, detail_model_r, "thin")
    ]
    parent_border.append(
        text_piece(
            [sec_center_paper[0] + detail_model_r + 0.8, sec_center_paper[1] + 7.5],
            "DETAIL D",
            cap=1.75,
            align="left",
        )
    )
    place_sheet_symbol(sb, "DETAIL_D_BOUNDARY", parent_border, "detail_d_boundary")
    detail_png = sb.sheet_root / "detail_d_crop.png"
    crop_circle_detail(
        sb,
        scratch_png,
        sec_center_paper,
        detail_model_r,
        detail_center,
        detail_model_r * detail_scale,
        detail_png,
    )
    place_sheet_symbol(
        sb,
        "DETAIL_D_BORDER",
        [circle_path(detail_center, detail_model_r * detail_scale, "visible")],
        "detail_d_border",
    )

    # ---- Dimensions ----
    dim_specs: list[tuple[str, dict[str, Any]]] = [
        (
            "flange_od",
            dim_cmd(
                top_id,
                {"overall": {"body": "injector_dome", "direction": "horizontal"}},
                line_through_mm=[top_pos[0], top_pos[1] + 70.0],
                decimals=1,
                override_text="Ø186.0",
            ),
        ),
        (
            "bolt_hole",
            dim_cmd(
                top_id,
                {"radial": {"edge": [0.0, -85.5, 32.0]}},
                override_text="12X Ø9.0 THRU",
                text_to_mm=[112.0, 126.0],
                decimals=1,
            ),
        ),
        (
            "inlet_od",
            dim_cmd(
                top_id,
                {"radial": {"edge": [24.0, 0.0, 106.0]}},
                override_text="Ø48.0",
                text_to_mm=[top_pos[0] + 25.0, top_pos[1] + 18.0],
                decimals=1,
            ),
        ),
        (
            "inlet_id",
            dim_cmd(
                top_id,
                {"radial": {"edge": [16.0, 0.0, 106.0]}},
                override_text="Ø32.0",
                text_to_mm=[top_pos[0] - 22.0, top_pos[1] + 18.0],
                decimals=1,
            ),
        ),
        (
            "overall_h",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_dome", "index": 28},
                        "b": {"body": "injector_dome", "index": 12},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[386.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "flange_t",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_dome", "index": 27},
                        "b": {"body": "injector_dome", "index": 2},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[186.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "shoulder_pos",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_dome", "index": 27},
                        "b": {"body": "injector_dome", "index": 24},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[174.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "inlet_bore_id",
            dim_cmd(
                section_id,
                {"cylinder": {"face": {"body": "injector_dome", "index": 8}}},
                decimals=1,
            ),
        ),
        (
            "pilot_dia",
            dim_cmd(
                section_id,
                {"cylinder": {"face": {"body": "injector_dome", "index": 29}}},
                offset_mm=-5.0,
                decimals=1,
                override_text="Ø180.0 H7 (+0.040/-0.000)",
            ),
        ),
    ]
    dim_results = sb.run([c for _, c in dim_specs], "dimensions")
    for (key, _), r in zip(dim_specs, dim_results):
        sb.ids[key] = r.get("dimension", r)

    # ---- Notes ----
    notes_text = (
        "MANUFACTURING NOTES:\n"
        "1. GENERAL TOLERANCES: ISO 2768-mK.\n"
        "2. SURFACE FINISH: Ra 0.8 um ON DATUM A SEALING FACE AND DATUM B PILOT DIAMETER;\n"
        "   Ra 3.2 um ALL OTHER MACHINED SURFACES.\n"
        "3. CNC MACHINED FROM 316L STAINLESS STEEL BILLET; SEPARATE DROP-IN BAFFLE PLATE\n"
        "   SEATS ON INTERNAL SHOULDER.\n"
        "4. INTERNAL DOME CONTOUR: RADIAL SEMI-AXIS 60.0, CROWN 24.0; CAVITY APEX 45.0\n"
        "   ABOVE FLANGE FACE. BAFFLE SEAT SHOULDER: Ø116.0 x 2.0 WIDE x 2.0 THK AT Z = 39.0;\n"
        "   BRAZE OR TACK-WELD BAFFLE PLATE TO Ø116.0 SHOULDER AFTER CNC MACHINING\n"
        "   TO REACT FORWARD PROPELLANT DELTA-P (DO NOT RELY ON SLIP FIT ALONE).\n"
        "5. PASSIVATE PER AMS 2700. BREAK SHARP OUTER EDGES 0.3 mm MAX.\n"
        "   MATING SEALS: UPPER PTFE/FKM (VITON); LOWER METALLIC C-SEAL / FFKM.\n"
        "6. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM.\n"
        "7. ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018."
    )
    sb.run(
        [
            note({"sheet": sb.sheet_id}, [14, 32], notes_text, cap=1.32, align="left"),
            note(
                {"sheet": sb.sheet_id},
                [78, 135],
                "TOP VIEW (+Z)  SCALE 0.70:1",
                cap=1.80,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [333, 152.5],
                "DETAIL D  (SCALE 2.5:1)",
                cap=1.70,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [225, 143],
                "ISOMETRIC REFERENCE",
                cap=1.55,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [225, 139.5],
                "SCALE 0.34:1",
                cap=1.35,
                align="center",
            ),
        ],
        "notes",
    )

    # ---- BCD pitch circle and callout clear of the bolt holes (below Top View) ----
    bcd_pieces: list[dict[str, Any]] = [circle_path(top_pos, 81.0 * 0.70, "thin")]
    bcd_pieces += arrow_line(
        [42.0, 129.0],
        [
            top_pos[0] + 81.0 * 0.70 * math.cos(math.radians(-120)),
            top_pos[1] + 81.0 * 0.70 * math.sin(math.radians(-120)),
        ],
        1.6,
        "thin",
    )
    bcd_pieces.append(text_piece([22.0, 127.5], "Ø162.0 BCD", cap=1.55, align="left"))
    bcd_pieces.append(
        text_piece([22.0, 123.8], "12X EQ SPACED 30°", cap=1.40, align="left")
    )
    place_sheet_symbol(sb, "PITCH_BCD_CALLOUT", bcd_pieces, "pitch_bcd")

    # ---- Manual dimensions on Section B-B ----
    manual: list[dict[str, Any]] = []
    # inlet neck height 35.0 on the left of the neck
    top_pt = sp(-24, 106)
    apex_pt = sp(0, 71)
    line_x = 244.0
    manual.append(
        line_stroke([top_pt[0] - 1, top_pt[1]], [line_x - 2, top_pt[1]], "thin")
    )
    manual.append(
        line_stroke([apex_pt[0], apex_pt[1]], [line_x - 2, apex_pt[1]], "thin")
    )
    manual.append(line_stroke([line_x, top_pt[1]], [line_x, apex_pt[1]], "thin"))
    manual += arrow_line([line_x, top_pt[1] + 6], [line_x, top_pt[1]], 1.5, "thin")
    manual += arrow_line([line_x, apex_pt[1] - 6], [line_x, apex_pt[1]], 1.5, "thin")
    manual.append(
        text_piece(
            [line_x - 2.5, (top_pt[1] + apex_pt[1]) / 2 + 1.0],
            "35.0",
            cap=1.75,
            align="right",
        )
    )
    manual.append(
        text_piece(
            [line_x - 2.5, (top_pt[1] + apex_pt[1]) / 2 - 2.2],
            "INLET NECK",
            cap=1.25,
            align="right",
        )
    )
    # wall thickness 8.0 at z=36 (left wall)
    wx0 = sp(-68, 36)[0]
    wx1 = sp(-60, 36)[0]
    wy = sp(0, 36)[1]
    manual.append(line_stroke([wx0, wy], [wx1, wy], "thin"))
    manual += arrow_line([wx0 + 4, wy], [wx0, wy], 1.3, "thin")
    manual += arrow_line([wx1 - 4, wy], [wx1, wy], 1.3, "thin")
    manual.append(text_piece([wx0 - 3.0, wy + 0.3], "8.0 WALL", cap=1.5, align="right"))
    # internal cavity Ø120 at z=30
    cy = sp(0, 30)[1]
    c0, c1 = sp(-60, 30)[0], sp(60, 30)[0]
    manual.append(line_stroke([c0, cy], [c1, cy], "thin"))
    manual += arrow_line([c0 + 8, cy], [c0, cy], 1.6, "thin")
    manual += arrow_line([c1 - 8, cy], [c1, cy], 1.6, "thin")
    manual.append(
        text_piece([(c0 + c1) / 2, cy + 1.6], "Ø120.0", cap=1.75, align="centre")
    )
    # baffle seat shoulder Ø116 at z=40
    sy = sp(0, 40)[1]
    s0, s1 = sp(-58, 40)[0], sp(58, 40)[0]
    manual.append(line_stroke([s0, sy], [s1, sy], "thin"))
    manual += arrow_line([s0 + 7, sy], [s0, sy], 1.5, "thin")
    manual += arrow_line([s1 - 7, sy], [s1, sy], 1.5, "thin")
    manual.append(
        text_piece(
            [(s0 + s1) / 2, sy + 7.2],
            "Ø116.0 BAFFLE SEAT SHOULDER",
            cap=1.50,
            align="centre",
        )
    )
    # inlet stub end prep leader note
    tx, ty = sp(24, 106)
    manual.append(line_stroke([tx + 1, ty], [330.0, 252.0], "thin"))
    manual += arrow_line([tx + 1, ty], [tx - 0.5, ty], 1.5, "thin")
    manual.append(text_piece([330.5, 250.5], "INLET STUB END:", cap=1.45, align="left"))
    manual.append(
        text_piece([330.5, 247.3], "Ø48.0 OD / Ø32.0 ID BORE", cap=1.35, align="left")
    )
    manual.append(
        text_piece(
            [330.5, 244.3], "FLAT FACE; BREAK EDGES 0.3 MAX", cap=1.25, align="left"
        )
    )
    place_sheet_symbol(sb, "SECTION_B_MANUAL_DIMS", manual, "section_b_manual")

    # ---- GD&T ----
    gdt = sb.run(
        [
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": section_id,
                    "letters": "A",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_dome", "index": 27},
                            "end": [-82, -43.25],
                        }
                    },
                    "at": [-105, -55],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": section_id,
                    "letters": "B",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_dome", "index": 29},
                            "end": [-37, -50.75],
                        }
                    },
                    "at": [-37, -64],
                },
            },
        ],
        "gdt_datums",
    )
    for label, r in zip(("A", "B"), gdt):
        sb.ids[f"datum_{label}"] = r.get("datum", r)
    gdt_frames = sb.run(
        [
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "flatness",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_dome", "index": 27},
                            "end": [-70, -43.25],
                        }
                    },
                    "tolerance_mm": 0.025,
                    "at": [-118, -68],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "perpendicularity",
                    "controls": {"dimension": sb.ids["pilot_dia"]},
                    "tolerance_mm": 0.025,
                    "diameter": True,
                    "datums": [{"letters": "A"}],
                    "at": [-16, -65],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["inlet_bore_id"]},
                    "tolerance_mm": 0.10,
                    "diameter": True,
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [-15, 46],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "parallelism",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_dome", "index": 2},
                            "end": [-88, -29.25],
                        }
                    },
                    "tolerance_mm": 0.05,
                    "datums": [{"letters": "A"}],
                    "at": [-105, -18],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": top_id,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["bolt_hole"]},
                    "tolerance_mm": 0.20,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [14, -91],
                },
            },
        ],
        "gdt_frames",
    )
    for idx, r in enumerate(gdt_frames):
        sb.ids[f"gdt_frame_{idx}"] = r.get("frame", r)

    # ---- Detail D annotations ----
    def dpt(x: float, z: float) -> list[float]:
        return [
            detail_center[0] + (x - detail_model_center[0]) * detail_scale,
            detail_center[1] + (z - detail_model_center[1]) * detail_scale,
        ]

    dpieces: list[dict[str, Any]] = []
    lx = 374.5
    # flat seating land
    dpieces += arrow_line([lx - 1.0, 146.0], dpt(80.0, 32.0), 1.5, "thin")
    dpieces.append(
        text_piece([lx, 146.5], "FLAT SEATING LAND 21.0 WIDE", cap=1.15, align="left")
    )
    # root fillet
    dpieces += arrow_line([lx - 1.0, 141.0], dpt(69.17, 33.17), 1.5, "thin")
    dpieces.append(text_piece([lx, 141.5], "R4.0 ROOT FILLET", cap=1.25, align="left"))
    # 9.0 radial clearance
    dpieces += arrow_line([lx - 1.0, 136.0], dpt(72.0, 32.0), 1.4, "thin")
    dpieces.append(
        text_piece([lx, 136.5], "9.0 CL TO FILLET TANGENCY", cap=1.10, align="left")
    )
    # pilot step: point directly onto the 1.5 mm vertical pilot cylinder in Detail D
    dpieces += arrow_line([lx - 1.0, 96.0], dpt(90.0, 17.25), 1.5, "thin")
    dpieces.append(
        text_piece([lx, 96.5], "PILOT STEP 1.5 x 3.0 RADIAL", cap=1.05, align="left")
    )
    dpieces.append(
        text_piece([lx, 92.3], "Ø180.0 H7 (+0.040/-0.000)", cap=0.95, align="left")
    )
    place_sheet_symbol(sb, "DETAIL_D_ANNOT", dpieces, "detail_d_annot")

    # ---- Section hatching (dome material) ----
    section_hatch = make_dome_hatch(sp, spacing=2.8)
    place_sheet_symbol(sb, "DOME_SECTION_HATCH", section_hatch, "dome_section_hatch")
    detail_hatch = make_dome_hatch(
        lambda x, z: [dpt(x, z)[0], dpt(x, z)[1]],
        spacing=2.8,
        clip_circle=(detail_model_center[0], detail_model_center[1], detail_model_r),
        xlim=(
            detail_model_center[0] - detail_model_r,
            detail_model_center[0] + detail_model_r,
        ),
        zlim=(
            detail_model_center[1] - detail_model_r,
            detail_model_center[1] + detail_model_r,
        ),
    )
    place_sheet_symbol(sb, "DETAIL_D_HATCH", detail_hatch, "detail_d_hatch")

    preview = sb.sheet_root / "preview_sheet2.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(preview),
                    "dpi": 150,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "preview_export",
    )
    print("Sheet2 preview:", preview)
    finalize_sheet(sb, "INJ-101-001")


def build_sheet3() -> None:
    sb = SheetBuilder("sheet3", "INJ-101-002", "inj_101_002")
    title_overrides = {
        "title": "SHOWERHEAD FACEPLATE",
        "identification_number": "INJ-101-002",
        "created_by": "Ajeet Krishnasamy",
        "approved_by": "N/A",
        "date_of_issue": DATE,
        "sheet": "3 OF 3",
        "material": "316L STAINLESS STEEL",
        "finish": "SEE NOTES",
        "mass": f"{MASS_FACEPLATE} g",
        "legal_owner": "Ajeet Krishnasamy",
        "general_tolerances": "ISO 2768-mK",
        "scale": "AS NOTED",
        "document_type": "PART DRAWING",
        "document_status": "FOR MFG",
        "language": "EN",
        "revision": "Rev B3",
        "department": "MECHANICAL ENG",
    }
    hide_others = [
        {"body": b}
        for b in (
            "injector_dome",
            "baffle_plate",
            "chamber_adapter_ring",
            "oring_upper",
            "oring_lower",
        )
    ]
    bottom_pos = [112.0, 142.0]
    bottom_scale = 0.70
    sec_scale = 1.0
    sec_pos = [238.0, 252.0]
    detail_center = [326.0, 139.0]
    detail_model_center = [70.0, 9.0]
    detail_model_r = 13.5
    detail_scale = 3.0
    iso_pos = [365.0, 210.0]

    commands = [
        {
            "command": "drawing.create",
            "params": {
                "name": sb.drawing_name,
                "template": "iso-a3-part",
                "first_sheet_paper": {
                    "size": {"standard": "a3"},
                    "orientation": "landscape",
                    "dpi": 300,
                },
                "projection": "third",
                "units": "mm",
            },
        },
        {"command": "drawing.gdt.standard", "params": {"standard": "asme"}},
        {
            "command": "drawing.view.base",
            "params": {
                "sheet": "Sheet 1",
                "view": "bottom",
                "scale": "0.70:1",
                "position_mm": bottom_pos,
                "hide_bodies": hide_others,
                "visual_style": "visible",
                "tangent_edges": "hide",
            },
        },
    ]
    res = sb.create(commands, "views_bottom")
    drawing = res[0]
    sb.sheet_id = drawing["sheets"][0]["id"]
    bottom_id = res[2]["view"]
    sb.ids["sheet3"] = sb.sheet_id
    sb.ids["bottom"] = bottom_id

    res = sb.run(
        [
            {
                "command": "drawing.view.base",
                "params": {
                    "sheet": sb.sheet_id,
                    "view": "iso_front_right",
                    "scale": "0.30:1",
                    "position_mm": iso_pos,
                    "hide_bodies": hide_others,
                    "visual_style": "visible",
                    "tangent_edges": "hide",
                },
            },
            {
                "command": "drawing.view.section",
                "params": {
                    "parent": bottom_id,
                    "line": {
                        "kind": "full",
                        "points": [[-96, 0], [96, 0]],
                        "arrows": "left",
                    },
                    "place": {"at": sec_pos},
                },
            },
            {
                "command": "drawing.sheet.set",
                "params": {
                    "sheet": sb.sheet_id,
                    "title_block_overrides": title_overrides,
                },
            },
        ],
        "views_iso_section",
    )
    iso_id = res[0]["view"]
    section_id = res[1]["view"]
    sb.ids["iso"] = iso_id
    sb.ids["section"] = section_id
    sb.run(
        [
            {
                "command": "drawing.view.edit",
                "params": {
                    "view": section_id,
                    "set": {
                        "scale": "1:1",
                        "place": {"at": sec_pos},
                        "label": {"letter": "C"},
                    },
                },
            }
        ],
        "section_scale",
    )

    bottom_info = view_info(sb, bottom_id, "vinspect_bottom")
    sec_info = view_info(sb, section_id, "vinspect_sec")
    print(
        "sheet3 bottom",
        bottom_info.get("boundary_mm"),
        "sec",
        sec_info.get("boundary_mm"),
        sec_info.get("place"),
    )
    bp = lambda x, y: model_to_paper(bottom_info, [x, y, 0.0])
    sp3 = lambda x, z: model_to_paper(sec_info, [x, 0.0, z])

    # Detail E clean raster crop before boundary overlay.
    scratch_png = sb.sheet_root / "scratch_section_600.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(scratch_png),
                    "dpi": 600,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "scratch_export",
    )
    sec_center_paper = sp3(detail_model_center[0], detail_model_center[1])
    detail_png = sb.sheet_root / "detail_e_crop.png"
    crop_circle_detail(
        sb,
        scratch_png,
        sec_center_paper,
        detail_model_r * sec_scale,
        detail_center,
        detail_model_r * detail_scale,
        detail_png,
    )
    parent_border: list[dict[str, Any]] = [
        circle_path(sec_center_paper, detail_model_r * sec_scale, "thin")
    ]
    parent_border.append(
        text_piece(
            [
                sec_center_paper[0],
                sec_center_paper[1] - detail_model_r * sec_scale - 4.2,
            ],
            "DETAIL E",
            cap=1.55,
            align="centre",
        )
    )
    place_sheet_symbol(sb, "DETAIL_E_BOUNDARY", parent_border, "detail_e_boundary")
    place_sheet_symbol(
        sb,
        "DETAIL_E_BORDER",
        [circle_path(detail_center, detail_model_r * detail_scale, "visible")],
        "detail_e_border",
    )

    # ---- Dimensions ----
    dim_specs: list[tuple[str, dict[str, Any]]] = [
        (
            "flange_od",
            dim_cmd(
                bottom_id,
                {"overall": {"body": "injector_faceplate", "direction": "horizontal"}},
                line_through_mm=[bottom_pos[0], bottom_pos[1] + 73.0],
                decimals=1,
                override_text="Ø186.0",
            ),
        ),
        (
            "bolt_hole",
            dim_cmd(
                bottom_id,
                {"radial": {"edge": {"body": "injector_faceplate", "index": 17}}},
                override_text="12X Ø9.0 THRU",
                text_to_mm=[236.0, 224.0],
                decimals=1,
            ),
        ),
        (
            "orifice",
            dim_cmd(
                bottom_id,
                {"radial": {"edge": {"body": "injector_faceplate", "index": 152}}},
                override_text="49X Ø3.2 ±0.02",
                text_to_mm=[236.0, 197.0],
                decimals=2,
            ),
        ),
        (
            "upper_pilot_dia",
            dim_cmd(
                bottom_id,
                {"radial": {"edge": {"body": "injector_faceplate", "index": 20}}},
                override_text="Ø180.0 g6 (-0.014/-0.039)",
                text_to_mm=[248.0, 157.0],
                decimals=1,
            ),
        ),
        (
            "pilot_dia",
            dim_cmd(
                bottom_id,
                {"radial": {"edge": {"body": "injector_faceplate", "index": 5}}},
                override_text="Ø180.0 g6 (-0.014/-0.039)",
                text_to_mm=[248.0, 131.0],
                decimals=1,
            ),
        ),
        (
            "faceplate_t",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_faceplate", "index": 2},
                        "b": {"body": "injector_faceplate", "index": 4},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[359.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "upper_pilot_step",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_faceplate", "index": 76},
                        "b": {"body": "injector_faceplate", "index": 4},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[343.0, sec_pos[1]],
                decimals=1,
            ),
        ),
        (
            "lower_pilot_step",
            dim_cmd(
                section_id,
                {
                    "faces": {
                        "a": {"body": "injector_faceplate", "index": 2},
                        "b": {"body": "injector_faceplate", "index": 78},
                        "direction": "vertical",
                    }
                },
                line_through_mm=[343.0, sec_pos[1]],
                decimals=1,
            ),
        ),
    ]
    dim_results = sb.run([c for _, c in dim_specs], "dimensions")
    for (key, _), r in zip(dim_specs, dim_results):
        sb.ids[key] = r.get("dimension", r)

    # ---- Notes ----
    notes_text = (
        "MANUFACTURING NOTES:\n"
        "1. GENERAL TOLERANCES: ISO 2768-mK.\n"
        "2. SURFACE FINISH: Ra 0.8 um ON DATUM A, LOWER SEALING FACE, AND O-RING GLAND FLOORS/WALLS; Ra 1.6 um INSIDE ORIFICE BORES\n"
        "   (REAMED OR PRECISION GUN-DRILLED/EDM, BURR-FREE SHARP ENTRY/EXIT EDGES PER CFD SPEC).\n"
        "3. PASSIVATE PER AMS 2700.\n"
        "4. FLOW-BENCH VERIFY EFFECTIVE DISCHARGE AREA (Cd A) AFTER MACHINING.\n"
        "5. GLAND SEAL MATERIALS: UPPER PTFE/FKM (VITON); LOWER METALLIC C-SEAL / FFKM.\n"
        "6. INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM.\n"
        "7. ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018."
    )
    sb.run(
        [
            note(
                {"sheet": sb.sheet_id}, [16.5, 38], notes_text, cap=1.45, align="left"
            ),
            note(
                {"sheet": sb.sheet_id},
                [112, 67],
                "BOTTOM VIEW (-Z)  SHOWERHEAD FACE  SCALE 0.70:1",
                cap=1.55,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [326, 187],
                "DETAIL E  (SCALE 3:1)",
                cap=1.7,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [365, 188],
                "ISOMETRIC REFERENCE",
                cap=1.35,
                align="center",
            ),
            note(
                {"sheet": sb.sheet_id},
                [365, 185.3],
                "SCALE 0.30:1",
                cap=1.2,
                align="center",
            ),
        ],
        "notes",
    )

    # ---- Bottom view overlays ----
    ov: list[dict[str, Any]] = []
    for r in (20.0, 36.0, 50.0, 81.0):
        ov.append(circle_path(bottom_pos, r * bottom_scale, "thin"))
    ov.append(circle_path(bottom_pos, 60.0 * bottom_scale, "thin"))
    # pattern block
    bx = 192.0
    rows = [
        (103.0, "49X Ø3.2 ±0.02 ORIFICES THRU:", 1.55),
        (97.0, "1X CENTER ORIFICE", 1.35),
        (93.4, "8X EQ SPACED ON RING 1 Ø40.0 BCD", 1.30),
        (89.8, "16X EQ SPACED ON RING 2 Ø72.0 BCD", 1.30),
        (86.2, "24X EQ SPACED ON RING 3 Ø100.0 BCD", 1.30),
    ]
    ov.append(line_stroke([bx, 101.2], [bx + 53.0, 101.2], "thin"))
    for y, txt, cap in rows:
        ov.append(text_piece([bx, y], txt, cap=cap, align="left"))
    # single leader from pattern header to outer ring pitch circle right side
    ov += arrow_line([bx + 0.5, 103.0], bp(50.0, 0.0), 1.3, "thin")
    # pilot callout labels
    ov.append(
        text_piece([248.0, 150.0], "UPPER PILOT SPIGOT", cap=1.15, align="centre")
    )
    ov.append(
        text_piece([248.0, 124.0], "LOWER PILOT SPIGOT", cap=1.15, align="centre")
    )
    # BCD callout
    ov += arrow_line(
        [bx + 0.5, 233.0],
        bp(81.0 * math.cos(math.radians(-30)), 81.0 * math.sin(math.radians(-30))),
        1.3,
        "thin",
    )
    ov.append(
        text_piece([bx, 233.8], "Ø162.0 BCD, 12X EQ SPACED 30°", cap=1.35, align="left")
    )
    # chamber interface reference callout
    ov += arrow_line(
        [bx + 0.5, 79.7],
        bp(60.0 * math.cos(math.radians(45)), 60.0 * math.sin(math.radians(45))),
        1.3,
        "thin",
    )
    ov.append(
        text_piece([bx, 80.5], "Ø120.0 CHAMBER INTERFACE (REF)", cap=1.25, align="left")
    )
    place_sheet_symbol(sb, "BOTTOM_VIEW_OVERLAY", ov, "bottom_overlay")

    # ---- Section C-C manual annotations ----
    sm: list[dict[str, Any]] = []
    ox, oy = sp3(50.0, 9.0)
    sm.append(line_stroke([287.5, 237.0], [ox - 1.0, oy + 0.7], "thin"))
    sm += arrow_line([287.5, 237.0], [ox - 1.0, oy + 0.7], 1.2, "thin")
    sm.append(
        text_piece(
            [256.0, 235.5], "ORIFICE Ø3.2 THRU x 18.0 LONG;", cap=1.20, align="left"
        )
    )
    sm.append(
        text_piece([256.0, 232.3], "L/D = 5.625 (THICK PLATE)", cap=1.20, align="left")
    )
    # O-ring gland location note
    gx, gy = sp3(66.0, 18.0)
    sm.append(line_stroke([gx, gy], [282.0, 278.0], "thin"))
    sm += arrow_line([gx, gy], [gx, gy - 0.8], 1.2, "thin")
    sm.append(
        text_piece(
            [282.5, 279.5], "O-RING GLANDS (UPPER & LOWER):", cap=1.25, align="left"
        )
    )
    sm.append(
        text_piece(
            [282.5, 276.3],
            "CENTERLINE Ø132.0 (R66.0); SAME BOTH FACES",
            cap=1.10,
            align="left",
        )
    )
    # upper pilot spigot callout is consolidated on the bottom view
    place_sheet_symbol(sb, "SECTION_C_MANUAL", sm, "section_c_manual")

    # ---- GD&T ----
    gdt = sb.run(
        [
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": section_id,
                    "letters": "A",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_faceplate", "index": 4},
                            "end": [-100, 11.25],
                        }
                    },
                    "at": [-140, 24],
                },
            },
            {
                "command": "drawing.gdt.datum.add",
                "params": {
                    "view": bottom_id,
                    "letters": "B",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_faceplate", "index": 75},
                            "end": [86.93, 23.29],
                        }
                    },
                    "at": [101.5, 21.0],
                },
            },
        ],
        "gdt_datums",
    )
    for label, r in zip(("A", "B"), gdt):
        sb.ids[f"datum_{label}"] = r.get("datum", r)
    gdt_frames = sb.run(
        [
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "flatness",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_faceplate", "index": 4},
                            "end": [-90, 11.25],
                        }
                    },
                    "tolerance_mm": 0.020,
                    "at": [-215, 22],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "parallelism",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_faceplate", "index": 2},
                            "end": [-100, -11.25],
                        }
                    },
                    "tolerance_mm": 0.020,
                    "datums": [{"letters": "A"}],
                    "at": [-215, -6],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": section_id,
                    "characteristic": "flatness",
                    "controls": {
                        "face": {
                            "face": {"body": "injector_faceplate", "index": 2},
                            "end": [-90, -11.25],
                        }
                    },
                    "tolerance_mm": 0.020,
                    "at": [-215, -26],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": bottom_id,
                    "characteristic": "perpendicularity",
                    "controls": {"dimension": sb.ids["upper_pilot_dia"]},
                    "tolerance_mm": 0.020,
                    "diameter": True,
                    "datums": [{"letters": "A"}],
                    "at": [118, -4],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": bottom_id,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["pilot_dia"]},
                    "tolerance_mm": 0.025,
                    "diameter": True,
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [114, -30],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": bottom_id,
                    "characteristic": "perpendicularity",
                    "controls": {"dimension": sb.ids["orifice"]},
                    "tolerance_mm": 0.05,
                    "diameter": True,
                    "datums": [{"letters": "A"}],
                    "at": [122, 36],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": bottom_id,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["orifice"]},
                    "tolerance_mm": 0.10,
                    "diameter": True,
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [122, 24],
                },
            },
            {
                "command": "drawing.gdt.frame.add",
                "params": {
                    "view": bottom_id,
                    "characteristic": "position",
                    "controls": {"dimension": sb.ids["bolt_hole"]},
                    "tolerance_mm": 0.20,
                    "diameter": True,
                    "material": "maximum",
                    "datums": [{"letters": "A"}, {"letters": "B"}],
                    "at": [122, 66],
                },
            },
        ],
        "gdt_frames",
    )
    for idx, r in enumerate(gdt_frames):
        sb.ids[f"gdt_frame_{idx}"] = r.get("frame", r)

    # ---- Detail E annotations ----
    def dpt3(x: float, z: float) -> list[float]:
        return [
            detail_center[0] + (x - detail_model_center[0]) * detail_scale,
            detail_center[1] + (z - detail_model_center[1]) * detail_scale,
        ]

    de: list[dict[str, Any]] = []
    rx = 373.0
    legend = [
        (171.0, "GLAND / CLEARANCE DETAIL:", 1.15),
        (167.5, "WIDTH 3.5 +0.10/-0.00", 1.05),
        (164.0, "DEPTH 2.2 +0.05/-0.00 (TYP)", 1.05),
        (160.5, "R0.4 ROOT FILLETS (4X)", 1.05),
        (157.0, "4.25 WALL TO PLENUM (R60)", 1.05),
        (153.5, "8.75 WALL TO BOLT HOLE", 1.05),
        (150.0, "O-RING GROOVES BOTH FACES", 1.05),
        (146.5, "12X Ø9.0 THRU BOLT HOLE", 1.05),
    ]
    for y, txt, cap in legend:
        de.append(text_piece([rx, y], txt, cap=cap, align="left"))
    # clean leaders ordered top-to-bottom with their callouts
    de += arrow_line([rx - 1.0, 167.5], dpt3(67.75, 18.0), 1.2, "thin")
    de += arrow_line([rx - 1.0, 164.0], dpt3(67.75, 16.9), 1.2, "thin")
    de += arrow_line([rx - 1.0, 160.5], dpt3(67.63, 15.92), 1.2, "thin")
    de += arrow_line([rx - 1.0, 157.0], dpt3(60.0, 9.0), 1.2, "thin")
    de += arrow_line([rx - 1.0, 146.5], dpt3(76.5, 9.0), 1.2, "thin")
    place_sheet_symbol(sb, "DETAIL_E_ANNOT", de, "detail_e_annot")

    preview = sb.sheet_root / "preview_sheet3.png"
    sb.run(
        [
            {
                "command": "drawing.export",
                "params": {
                    "sheet": sb.sheet_id,
                    "format": "png",
                    "path": str(preview),
                    "dpi": 150,
                    "colour": "grey",
                    "paper": "white",
                    "stamp": False,
                },
            }
        ],
        "preview_export",
    )
    print("Sheet3 preview:", preview)
    finalize_sheet(sb, "INJ-101-002")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sheet", choices=["1", "2", "3", "all"], default="1")
    args = parser.parse_args()
    WORK_ROOT.mkdir(parents=True, exist_ok=True)
    if args.sheet in ("1", "all"):
        build_sheet1()
    if args.sheet in ("2", "all"):
        build_sheet2()
    if args.sheet in ("3", "all"):
        build_sheet3()


if __name__ == "__main__":
    main()
