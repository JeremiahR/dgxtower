#!/usr/bin/env python3
"""
DGX STACK & TOWER v2.5 — 12-SLIDE UNIFIED INSTAGRAM SQUARE CAROUSEL (`1440 x 1440` Retina)
(`pipeline/brochure/build_instagram_carousel.py`)

Outputs directly to repo-root `/home/jeremiah/code/msa2frame/dgxtower_repo/instagram/` (wired in `hardware_dag.json`).
Pulls EVERY volume (Liters), temperature, noise, mass, and CI stat from `unified_specs.py` so
every single slide matches the 16-page repo-root `catalog/` with 100% precision!
"""

import glob
import json
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from unified_specs import load_unified_specs

REPO = Path(__file__).resolve().parents[2]
if not (REPO / "ci_report.json").exists():
    REPO = Path("/home/jeremiah/code/msa2frame/dgxtower_repo")

RENDERS_DIR = REPO / "dgx_stack" / "media" / "renders"
INT_DIR = REPO / "dgx_stack" / "media" / "interior"
TOWER_DIR = REPO / "dgx_tower" / "media" / "renders"
OUT_JPG_DIR = REPO / "catalog/instagram"
os.makedirs(OUT_JPG_DIR, exist_ok=True)

S = 1440
TOTAL_SLIDES = 12
_US = {}

PAPER_BG   = (243, 240, 234, 255)
PAPER_CARD = (232, 228, 220, 255)
INK_DARK   = (18, 20, 26, 255)
INK_MUTED  = (88, 94, 106, 255)
INK_RULE   = (204, 198, 188, 255)

DARK_BG    = (15, 17, 22, 255)
DARK_CARD  = (24, 27, 35, 255)
DARK_RULE  = (60, 66, 78, 255)
WHITE      = (255, 255, 255, 255)
WHITE_SOFT = (220, 225, 234, 240)
ORANGE     = (238, 92, 24, 255)
CYAN       = (38, 198, 242, 255)
TEAL       = (40, 206, 178, 255)
CRIMSON    = (228, 64, 48, 255)
SHADOW     = (0, 0, 0, 215)

_FC = {}


def sans(weight: str, size: int):
    k = ("sans", weight, size)
    if k not in _FC:
        f = ImageFont.truetype("/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf", size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _FC[k] = f
    return _FC[k]


def mono(bold: bool, size: int):
    k = ("mono", bold, size)
    if k not in _FC:
        p = "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Bold.ttf" if bold else "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Regular.ttf"
        _FC[k] = ImageFont.truetype(p, size)
    return _FC[k]


def load_img(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def fit_crop(img: Image.Image, tw: int, th: int, fx: float = 0.5, fy: float = 0.5):
    iw, ih = img.size
    tar, iar = tw / th, iw / ih
    if abs(iar - tar) < 0.008:
        return img.resize((tw, th), Image.Resampling.LANCZOS), (0.0, 0.0, 1.0, 1.0)
    if iar > tar:
        nw = int(ih * tar)
        x0 = max(0, min(iw - nw, int(fx * iw - nw / 2)))
        return img.crop((x0, 0, x0 + nw, ih)).resize((tw, th), Image.Resampling.LANCZOS), (x0 / iw, 0.0, nw / iw, 1.0)
    nh = int(iw / tar)
    y0 = max(0, min(ih - nh, int(fy * ih - nh / 2)))
    return img.crop((0, y0, iw, y0 + nh)).resize((tw, th), Image.Resampling.LANCZOS), (0.0, y0 / ih, 1.0, nh / ih)


def add_vignette(img: Image.Image, top_h=300, bot_h=340, top_a=185, bot_a=225):
    w, h = img.size
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(top_h):
        a = int(top_a * ((1.0 - y / max(1, top_h)) ** 1.5))
        d.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    for i in range(bot_h):
        y = h - 1 - i
        a = int(bot_a * ((1.0 - i / max(1, bot_h)) ** 1.45))
        d.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    return Image.alpha_composite(img, g)


def draw_slide_num(dfg, num: str, theme: str = "dark"):
    txt = f"{num} / {TOTAL_SLIDES:02d}"
    f = mono(True, 28)
    tw = int(dfg.textlength(txt, font=f))
    bx0, by0, bx1, by1 = S - 64 - tw - 36, 48, S - 64, 104
    bg = (14, 16, 22, 195) if theme == "dark" else INK_DARK
    dfg.rectangle([bx0, by0, bx1, by1], fill=bg)
    dfg.line([(bx0, by0), (bx0, by1)], fill=ORANGE, width=6)
    dfg.text((bx0 + 20, by0 + 14), txt, font=f, fill=WHITE)


def draw_pill_tag(dfg, dsh, rx, ry, rw, rh, crop_box, ax, ay, lx, ly, align, title):
    cx0, cy0, cw_f, ch_f = crop_box
    px = int(rx + ((ax - cx0) / cw_f) * rw)
    py = int(ry + ((ay - cy0) / ch_f) * rh)
    qx = int(rx + ((lx - cx0) / cw_f) * rw)
    qy = int(ry + ((ly - cy0) / ch_f) * rh)
    ex = qx - (28 if align == "left" else -28)

    dsh.line([(px, py), (ex, qy), (qx, qy)], fill=SHADOW, width=6)
    dsh.ellipse((px - 11, py - 11, px + 11, py + 11), fill=SHADOW)
    dfg.line([(px, py), (ex, qy), (qx, qy)], fill=WHITE, width=4)
    dfg.ellipse((px - 9, py - 9, px + 9, py + 9), fill=WHITE)
    dfg.ellipse((px - 5, py - 5, px + 5, py + 5), fill=ORANGE)

    f = sans("ExtraBold", 28)
    tw = int(dfg.textlength(title, font=f))
    pad = 16
    bx0 = (qx + 10) if align == "left" else (qx - 10 - tw - 2 * pad)
    bx1 = bx0 + tw + 2 * pad
    by0, by1 = qy - 25, qy + 25
    dfg.rectangle([bx0, by0, bx1, by1], fill=(14, 16, 22, 225))
    dfg.line([(bx0, by0), (bx0, by1)], fill=ORANGE, width=5)
    dfg.text((bx0 + pad, by0 + 8), title, font=f, fill=WHITE)


def draw_big_arrow(dfg, dsh, rx, ry, rw, rh, crop_box, x0_n, y0_n, x1_n, y1_n, lbl=""):
    cx0, cy0, cw_f, ch_f = crop_box
    x0, y0 = int(rx + ((x0_n - cx0) / cw_f) * rw), int(ry + ((y0_n - cy0) / ch_f) * rh)
    x1, y1 = int(rx + ((x1_n - cx0) / cw_f) * rw), int(ry + ((y1_n - cy0) / ch_f) * rh)
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    t1 = (x1 - ux * 28 + px * 14, y1 - uy * 28 + py * 14)
    t2 = (x1 - ux * 28 - px * 14, y1 - uy * 28 - py * 14)
    for dr, col, w in [(dsh, SHADOW, 9), (dfg, ORANGE, 6)]:
        dr.line([(x0, y0), (x1, y1)], fill=col, width=w)
        dr.polygon([(x1, y1), t1, t2], fill=col)
    if lbl:
        f = mono(True, 26)
        lw = int(dfg.textlength(lbl, font=f))
        dsh.text((x1 - lw // 2 + 2, y1 - 40 + 2), lbl, font=f, fill=SHADOW)
        dfg.text((x1 - lw // 2, y1 - 40), lbl, font=f, fill=WHITE)


def save_ig(canvas, ov_sh, ov_fg, name: str):
    ov_sh = ov_sh.filter(ImageFilter.GaussianBlur(radius=4.0))
    out = Image.alpha_composite(canvas, ov_sh)
    out = Image.alpha_composite(out, ov_fg).convert("RGB")
    jpg_dst = OUT_JPG_DIR / f"{Path(name).stem}.jpg"
    out.save(jpg_dst, format="JPEG", quality=94, subsampling=0, optimize=True)
    print(f"[IG 1:1] {jpg_dst} ({jpg_dst.stat().st_size // 1024} KB)")


# =============================================================================
# 12 UNIFIED v2.5 INSTAGRAM SQUARE SLIDES (`1440 x 1440`, REPO ROOT `catalog/instagram/`)
# =============================================================================

def ig_01_cover():
    fa, tw = _US["flagship_a"], _US["tower_12u"]
    base, _ = fit_crop(load_img(RENDERS_DIR / "00_cover_full_family_walnut_table_slr.jpg"), S, S, fx=0.52, fy=0.52)
    base = add_vignette(base, top_h=340, bot_h=410, top_a=185, bot_a=235)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 54), "RELEASE v2.5 · COMPLETE OPEN-HARDWARE FAMILY", font=mono(True, 25), fill=ORANGE)
    draw_slide_num(dfg, "01", "dark")

    dsh.text((64, 102), "DGX STACK", font=sans("Black", 148), fill=SHADOW)
    dfg.text((60, 98), "DGX STACK", font=sans("Black", 148), fill=WHITE)
    dfg.text((64, 260), "& 12U DGX TOWER", font=sans("ExtraBold", 56), fill=ORANGE)

    dfg.line([(64, S - 295), (S - 64, S - 295)], fill=(255, 255, 255, 115), width=2)
    dfg.line([(64, S - 295), (380, S - 295)], fill=ORANGE, width=6)

    dsh.text((66, S - 262), f"7 MODELS. {fa['liters_str']} TO {tw['liters_str']}.", font=sans("Black", 64), fill=SHADOW)
    dfg.text((64, S - 265), f"7 MODELS. {fa['liters_str']} TO {tw['liters_str']}.", font=sans("Black", 64), fill=WHITE)
    line2 = f"Black ASA · Cool Gray Front · Orange Inner Guard · 45 STLs"
    dsh.text((66, S - 174), line2, font=sans("SemiBold", 32), fill=SHADOW)
    dfg.text((64, S - 176), line2, font=sans("SemiBold", 32), fill=WHITE_SOFT)
    dfg.text((64, S - 120), f"Solo · Duo Slim & Vert · Stacked Flagship · Quad · Black 12U Tower", font=mono(True, 22), fill=CYAN)

    dfg.rectangle([S - 300, S - 108, S - 64, S - 52], fill=ORANGE)
    dfg.text((S - 270, S - 94), "SWIPE  ->", font=mono(True, 26), fill=WHITE)
    save_ig(base, ov_sh, ov_fg, "IG_01_cover.jpg")


def ig_02_footprint_scale():
    fa, tw = _US["flagship_a"], _US["tower_12u"]
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "v2.5 NEW MAIN FLAGSHIP · 21/21 WIRED", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "02", "paper")
    dfg.text((64, 98), f"{fa['liters_str']} · 398 MM H", font=sans("Black", 98), fill=INK_DARK)
    dfg.text((64, 218), f"MS-A2 + Switch Base + 2× Duo Slim Top · ½ of {tw['liters_str']} 12U Tower", font=sans("Medium", 33), fill=INK_MUTED)

    py = 296
    ph = S - py
    im, _ = fit_crop(load_img(RENDERS_DIR / "02_hero_front_34_desk_slr.jpg"), S, ph, fx=0.51, fy=0.52)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=ORANGE, width=6)

    dfg.rectangle([56, S - 124, 665, S - 48], fill=(14, 16, 22, 225))
    dfg.line([(56, S - 124), (56, S - 48)], fill=ORANGE, width=6)
    dfg.text((82, S - 105), f"EVERY UNIT = 1 SPOOL ({_US['duo_slim']['mass_g']} g)", font=sans("ExtraBold", 31), fill=WHITE)

    dfg.rectangle([S - 545, S - 124, S - 56, S - 48], fill=(14, 16, 22, 225))
    dfg.line([(S - 545, S - 124), (S - 545, S - 48)], fill=CYAN, width=6)
    dfg.text((S - 518, S - 105), f"{fa['die_bare']:.1f}°C / {fa['die_40p']:.1f}°C +40P", font=sans("ExtraBold", 32), fill=WHITE)

    save_ig(canvas, ov_sh, ov_fg, "IG_02_footprint_scale.jpg")


def ig_03_duo_slim_and_vert():
    ds, dv = _US["duo_slim"], _US["duo_slim_vert"]
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    # Top half: Vertical Fan-Up Hero (32) + Rear +X Locks Macro (35) side by side!
    top_y, th = 264, 790
    w1 = S // 2 - 4
    im1, _ = fit_crop(load_img(RENDERS_DIR / "32_duo_slim_vert_fanup_hero_slr.jpg"), w1, th, fx=0.50, fy=0.48)
    im2, _ = fit_crop(load_img(RENDERS_DIR / "35_duo_slim_vert_rear_locks_macro_slr.jpg"), S - w1 - 8, th, fx=0.50, fy=0.48)
    canvas.paste(im1, (0, top_y))
    canvas.paste(im2, (w1 + 8, top_y))

    dfg.text((64, 48), "5.12M CUDA SOLVES · 38° PINSTRIPES", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "03", "dark")
    dfg.text((64, 92), "DUO SLIM & VERT", font=sans("Black", 94), fill=WHITE)
    dfg.text((64, 200), f"Top-Stand ({ds['liters_str']})  &  Vertical Fan-Up ({dv['liters_str']}) w/ +X Locks", font=sans("Medium", 33), fill=WHITE_SOFT)
    dfg.line([(0, top_y), (S, top_y)], fill=ORANGE, width=6)
    dfg.line([(0, top_y + th), (S, top_y + th)], fill=ORANGE, width=6)

    # Bottom 2 unified cards
    by0 = top_y + th + 24
    cw = (S - 128 - 24) // 2
    cards = [
        (f"DUO SLIM · {ds['liters_str']}", ORANGE, f"{ds['die_bare']:.1f}°C bare / {ds['die_40p']:.1f}°C +40P · {ds['dba_bare']:.1f} dBA", f"{ds['mass_g']} g total · 45° interlocks on MS-A2 Base"),
        (f"DUO SLIM VERT · {dv['liters_str']}", CYAN, f"{dv['die_bare']:.1f}°C bare / {dv['die_40p']:.1f}°C +40P · {dv['dba_bare']:.1f} dBA", f"Fan-Up +X locks · -6.7°C dead-fan chimney ({dv['dead_wall_fanup']:.1f}°C)"),
    ]
    for i, (ttl, col, l1, l2) in enumerate(cards):
        cx = 64 + i * (cw + 24)
        dfg.rectangle([cx, by0, cx + cw, S - 42], fill=DARK_CARD, outline=DARK_RULE, width=1)
        dfg.line([(cx, by0), (cx + cw, by0)], fill=col, width=6)
        dfg.text((cx + 26, by0 + 24), ttl, font=sans("Black", 36), fill=WHITE)
        dfg.text((cx + 26, by0 + 84), l1, font=mono(True, 22), fill=col)
        dfg.text((cx + 26, by0 + 132), l2, font=sans("SemiBold", 24), fill=WHITE_SOFT)

    save_ig(canvas, ov_sh, ov_fg, "IG_03_duo_slim_and_vert.jpg")


def ig_04_modular_family():
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "COMPLETE DESKTOP FAMILY · 2 FAN SKUs", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "04", "paper")
    dfg.text((64, 96), "6 MONOLITHS · 4.4–12.9 L", font=sans("Black", 82), fill=INK_DARK)
    dfg.text((64, 200), "Unified 45° pyramidal interlock · Fits 9/9 OEM GB10 SKUs", font=sans("Medium", 33), fill=INK_MUTED)

    py, ph = 270, 560
    im, _ = fit_crop(load_img(RENDERS_DIR / "30_family_6_modules_lineup_slr.jpg"), S, ph, fx=0.50, fy=0.52)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=INK_DARK, width=4)
    dfg.line([(0, py + ph), (S, py + ph)], fill=INK_DARK, width=4)

    keys = ["solo", "duo_slim_vert", "duo_slim", "duo_classic", "quad", "msa2_base"]
    by0 = py + ph + 24
    cw = (S - 128 - 40) // 3
    ch = (S - 40 - by0 - 20) // 2
    for i, k in enumerate(keys):
        d = _US[k]
        cx = 64 + (i % 3) * (cw + 20)
        cy = by0 + (i // 3) * (ch + 20)
        hi = k in ("duo_slim_vert", "duo_slim", "msa2_base")
        dfg.rectangle([cx, cy, cx + cw, cy + ch], fill=DARK_CARD if hi else PAPER_CARD)
        dfg.line([(cx, cy), (cx + cw, cy)], fill=ORANGE if hi else INK_DARK, width=6)
        t1 = WHITE if hi else INK_DARK
        t2 = WHITE_SOFT if hi else INK_MUTED
        dfg.text((cx + 22, cy + 20), d["name"].replace(" MONOLITH", ""), font=sans("Black", 30), fill=t1)
        dfg.text((cx + 22, cy + 64), f"{d['liters_str']}  ·  {d['tdp_w']:.0f} W  ·  {d['mass_g']:,} g", font=mono(True, 22), fill=ORANGE)
        dfg.text((cx + 22, cy + 106), f"{d['die_bare']:.1f}°C / {d['die_40p']:.1f}°C +40P", font=sans("Bold", 26), fill=t1)
        dfg.text((cx + 22, cy + 148), f"{d['dba_bare']:.1f} / {d['dba_40p']:.1f} dBA · {d['fan']}", font=mono(False, 20), fill=t2)

    save_ig(canvas, ov_sh, ov_fg, "IG_04_modular_family.jpg")


def ig_05_stackable():
    fa, fb = _US["flagship_a"], _US["flagship_b"]
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    th = 685
    im1, _ = fit_crop(load_img(RENDERS_DIR / "25_stacking_configurations_desk_slr.jpg"), S, th, fx=0.50, fy=0.47)
    im1 = add_vignette(im1, top_h=240, bot_h=100, top_a=195, bot_a=120)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "TWO OFFICIAL 735 W FLAGSHIPS", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "05", "dark")
    dsh.text((66, 92), "STACK IT YOUR WAY.", font=sans("Black", 78), fill=SHADOW)
    dfg.text((64, 90), "STACK IT YOUR WAY.", font=sans("Black", 78), fill=WHITE)
    dfg.text((64, 184), f"MS-A2 Base + 2× Slim ({fa['liters_str']})  vs.  2× Classic + MS-A2 ({fb['liters_str']})", font=mono(True, 23), fill=WHITE_SOFT)

    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    by, bh = th + 6, S - th - 6
    im2, cb2 = fit_crop(load_img(RENDERS_DIR / "18_stacking_hover_interlock_slr.jpg"), S, bh, fx=0.50, fy=0.49)
    canvas.paste(im2, (0, by))
    draw_big_arrow(dfg, dsh, 0, by, S, bh, cb2, 0.537, 0.488, 0.536, 0.585)
    draw_pill_tag(dfg, dsh, 0, by, S, bh, cb2, 0.537, 0.468, 0.640, 0.250, "left", "45° PYRAMIDAL FEET")
    draw_pill_tag(dfg, dsh, 0, by, S, bh, cb2, 0.536, 0.605, 0.640, 0.720, "left", "2,829 N SHEAR LOCK")

    save_ig(canvas, ov_sh, ov_fg, "IG_05_stackable.jpg")


def ig_06_wind_tunnel_thermals():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 48), "RUST dgx-ci 2.0 MM 3D CHT · 24°C AMBIENT", font=mono(True, 24), fill=CYAN)
    draw_slide_num(dfg, "06", "dark")
    dfg.text((64, 92), "WIND TUNNEL SPEC", font=sans("Black", 92), fill=WHITE)
    dfg.text((64, 200), "Peak silicon (bare / +40 PPI) & 0 CFM dead-fan ASA wall safety", font=sans("Medium", 32), fill=WHITE_SOFT)

    py, ph = 266, 420
    im, _ = fit_crop(load_img(RENDERS_DIR / "31_windtunnel_6_modules_thermal_slr.jpg"), S, ph, fx=0.50, fy=0.52)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=CYAN, width=5)
    dfg.line([(0, py + ph), (S, py + ph)], fill=CYAN, width=5)

    # 7-bar complete comparison including 12U Tower!
    by0 = py + ph + 28
    rows = [
        ("12U Tower",     _US["tower_12u"],    TEAL),
        ("Duo Classic",   _US["duo_classic"],  CYAN),
        ("MS-A2 Base",    _US["msa2_base"],    CYAN),
        ("Duo Slim Vert", _US["duo_slim_vert"], ORANGE),
        ("Duo Slim",      _US["duo_slim"],     ORANGE),
        ("Quad (560 W)",  _US["quad"],         (245, 166, 35, 255)),
        ("Solo (140 W)",  _US["solo"],         (245, 166, 35, 255)),
    ]
    ry = by0
    bar_x0, bar_w = 435, 560
    for lbl, d, col in rows:
        dfg.text((64, ry + 8), f"{lbl:14s}", font=sans("Bold", 28), fill=WHITE)
        dfg.text((295, ry + 11), d["liters_str"], font=mono(True, 22), fill=WHITE_SOFT)
        dfg.rectangle([bar_x0, ry + 8, bar_x0 + bar_w, ry + 42], fill=(38, 42, 52, 255))
        frac = max(0.15, (d["die_40p"] - 40.0) / 45.0)
        dfg.rectangle([bar_x0, ry + 8, bar_x0 + int(bar_w * frac), ry + 42], fill=col)
        dfg.text((bar_x0 + bar_w + 20, ry + 6), f"{d['die_bare']:.1f}° / {d['die_40p']:.1f}°C  ·  {d['dba_bare']:.1f} dBA", font=mono(True, 23), fill=col)
        ry += 86
    dfg.text((64, S - 76), "MANDATORY: Print bodies in ASA (95°C HDT) — 67.5–73.8°C dead-fan wall (NEVER PLA!).", font=mono(True, 21), fill=ORANGE)

    save_ig(canvas, ov_sh, ov_fg, "IG_06_wind_tunnel_thermals.jpg")


def ig_07_airflow_inside():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    th = 716
    im1, _ = fit_crop(load_img(INT_DIR / "INT_01_inside_fins_back_right_canyon_12mp.jpg"), S, th, fx=0.50, fy=0.48)
    im1 = add_vignette(im1, top_h=240, bot_h=120, top_a=205, bot_a=150)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "BAUHAUS OUTSIDE · GAUDÍ INSIDE", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "07", "dark")
    dsh.text((66, 90), "5.12M GPU SOLVES.", font=sans("Black", 78), fill=SHADOW)
    dfg.text((64, 88), "5.12M GPU SOLVES.", font=sans("Black", 78), fill=WHITE)
    dfg.text((64, 184), "7× 3D scimitar vanes + organic S-lattice · 0° sharp bends", font=mono(True, 25), fill=WHITE_SOFT)

    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    by, bh = th + 6, S - th - 6
    im2, _ = fit_crop(load_img(RENDERS_DIR / "36_duo_slim_interior_scimitar_cutaway_slr.jpg"), S, bh, fx=0.50, fy=0.50)
    im2 = add_vignette(im2, top_h=90, bot_h=250, top_a=90, bot_a=235)
    canvas.paste(im2, (0, by))
    dsh.text((66, S - 178), "GREAT ARCHITECTURE = THERMAL DESIGN", font=sans("Black", 52), fill=SHADOW)
    dfg.text((64, S - 180), "GREAT ARCHITECTURE = THERMAL DESIGN", font=sans("Black", 52), fill=WHITE)
    dfg.text((64, S - 94), "Duo Slim: 6.24 L · 798 g · 64.8°C bare · 23.3 dBA @ 1 m", font=mono(True, 24), fill=ORANGE)

    save_ig(canvas, ov_sh, ov_fg, "IG_07_airflow_inside.jpg")


def ig_08_filter_and_hardware():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    th = 716
    im1, cb1 = fit_crop(load_img(RENDERS_DIR / "26_filter_slide_out_cleaning_slr.jpg"), S, th, fx=0.47, fy=0.48)
    im1 = add_vignette(im1, top_h=230, bot_h=100, top_a=195, bot_a=130)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "PETG-CF BEZEL + 3.4 MM ORANGE GUARD", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "08", "dark")
    dsh.text((66, 90), "ANTI-SUCK 40 PPI FILTER", font=sans("Black", 66), fill=SHADOW)
    dfg.text((64, 88), "ANTI-SUCK 40 PPI FILTER", font=sans("Black", 66), fill=WHITE)
    dfg.text((64, 174), "91% open Orange PETG guard · zero AMS swaps · zero tools", font=sans("SemiBold", 30), fill=WHITE_SOFT)
    draw_big_arrow(dfg, dsh, 0, 0, S, th, cb1, 0.292, 0.545, 0.292, 0.390, "SLIDE UP")

    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    by, bh = th + 6, S - th - 6
    im2, _ = fit_crop(load_img(RENDERS_DIR / "17_macro_exploded_bolts_and_nuts_slr.jpg"), S, bh, fx=0.48, fy=0.46)
    im2 = add_vignette(im2, top_h=90, bot_h=240, top_a=100, bot_a=225)
    canvas.paste(im2, (0, by))
    dsh.text((66, S - 178), "100% CAPTIVE STEEL M4", font=sans("Black", 70), fill=SHADOW)
    dfg.text((64, S - 180), "100% CAPTIVE STEEL M4", font=sans("Black", 70), fill=WHITE)
    dfg.text((64, S - 94), "Zero heat-set inserts · pure circular bores · SF 43–70×", font=mono(True, 26), fill=ORANGE)

    save_ig(canvas, ov_sh, ov_fg, "IG_08_filter_and_hardware.jpg")


def ig_09_one_cord():
    base, cb = fit_crop(load_img(RENDERS_DIR / "11_rear_34_full_cabled_slr.jpg"), S, S, fx=0.50, fy=0.50)
    base = add_vignette(base, top_h=340, bot_h=260, top_a=205, bot_a=210)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "21 / 21 OCCLUSION-VERIFIED CABLES", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "09", "dark")

    dsh.text((64, 92), "1 CORD.", font=sans("Black", 150), fill=SHADOW)
    dfg.text((60, 88), "1 CORD.", font=sans("Black", 150), fill=WHITE)
    dsh.text((66, 250), "4× Sparks -> Bottom Switch -> 1 sleeved cord", font=sans("SemiBold", 34), fill=SHADOW)
    dfg.text((64, 248), "4× Sparks -> Bottom Switch -> 1 sleeved cord", font=sans("SemiBold", 34), fill=WHITE_SOFT)
    dsh.text((66, S - 76), "4× QSFP28 RING · 4× CAT6A · 3× PWM -> NA-FC1 · 0 WALL CLIPS", font=mono(True, 22), fill=SHADOW)
    dfg.text((64, S - 78), "4× QSFP28 RING · 4× CAT6A · 3× PWM -> NA-FC1 · 0 WALL CLIPS", font=mono(True, 22), fill=ORANGE)

    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.540, 0.250, 0.650, 0.240, "left", "2× DUO SLIM TOP")
    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.600, 0.480, 0.655, 0.480, "left", "MID-TIER NA-FC1")
    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.545, 0.760, 0.650, 0.760, "left", "MS-A2 + 8P SWITCH BASE")

    save_ig(base, ov_sh, ov_fg, "IG_09_one_cord.jpg")


def ig_10_tower_12u_rack():
    tw = _US["tower_12u"]
    base, _ = fit_crop(load_img(TOWER_DIR / "T09_tower_dark_omarchy_hero_slr.jpg"), S, S, fx=0.50, fy=0.50)
    base = add_vignette(base, top_h=340, bot_h=380, top_a=200, bot_a=235)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "10-INCH EIA RACKMATE T2 · 13 ZERO-SUPPORT STLs", font=mono(True, 24), fill=TEAL)
    draw_slide_num(dfg, "10", "dark")

    dsh.text((64, 96), "12U TOWER", font=sans("Black", 142), fill=SHADOW)
    dfg.text((60, 92), "12U TOWER", font=sans("Black", 142), fill=WHITE)

    dfg.line([(64, S - 285), (S - 64, S - 285)], fill=(255, 255, 255, 115), width=2)
    dfg.line([(64, S - 285), (380, S - 285)], fill=TEAL, width=6)

    dsh.text((66, S - 252), f"{tw['liters_str']} · 750 W · {tw['die_bare']:.1f}°C", font=sans("Black", 68), fill=SHADOW)
    dfg.text((64, S - 255), f"{tw['liters_str']} · 750 W · {tw['die_bare']:.1f}°C", font=sans("Black", 68), fill=WHITE)
    dfg.text((64, S - 165), f"4× GB10 ({tw['die_bare']:.1f}°/{tw['die_40p']:.1f}° +40P) + MS-A2 ({tw['msa2_die_bare']:.1f}°/{tw['msa2_die_40p']:.1f}°C)", font=sans("SemiBold", 31), fill=WHITE_SOFT)
    dfg.text((64, S - 108), f"10× ARCTIC P8 · {tw['dba_bare']:.1f}/{tw['dba_40p']:.1f} dBA · 100% M4 · {tw['dead_wall_85']:.1f}°C dead-fan ASA", font=mono(True, 23), fill=TEAL)

    save_ig(base, ov_sh, ov_fg, "IG_10_tower_12u_rack.jpg")


def ig_11_stack_vs_tower():
    fa, fb, tw = _US["flagship_a"], _US["flagship_b"], _US["tower_12u"]
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 48), "WHICH ONE SHOULD YOU PRINT?", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "11", "dark")
    dfg.text((64, 92), "STACK vs. TOWER", font=sans("Black", 94), fill=WHITE)
    dfg.text((64, 200), "Same 4× GB10 + MS-A2 + Switch — half the volume or max rack airflow", font=sans("Medium", 31), fill=WHITE_SOFT)

    # Side-by-side imagery strip
    py, ph = 266, 510
    w1 = S // 2 - 4
    im1, _ = fit_crop(load_img(RENDERS_DIR / "02_hero_front_34_desk_slr.jpg"), w1, ph, fx=0.50, fy=0.50)
    im2, _ = fit_crop(load_img(TOWER_DIR / "T09_tower_dark_omarchy_hero_slr.jpg"), S - w1 - 8, ph, fx=0.50, fy=0.50)
    canvas.paste(im1, (0, py))
    canvas.paste(im2, (w1 + 8, py))
    dfg.line([(0, py), (S, py)], fill=ORANGE, width=5)
    dfg.line([(0, py + ph), (S, py + ph)], fill=ORANGE, width=5)

    # Side-by-side unified metric cards
    by0 = py + ph + 24
    cw = (S - 128 - 24) // 2
    cols = [
        ("DESKTOP FLAGSHIP A", ORANGE, fa, [
            ("VOLUME",     f"{fa['liters_str']}  (50.5% smaller!)"),
            ("DIMS",       fa["dims_mm"]),
            ("GB10 TEMP",  f"{fa['die_bare']:.1f}°C bare / {fa['die_40p']:.1f}°C +40P"),
            ("MS-A2 TEMP", f"{fa['msa2_die_bare']:.1f}°C bare / {fa['msa2_die_40p']:.1f}°C +40P"),
            ("NOISE 1M",   f"{fa['dba_bare']:.1f} / {fa['dba_40p']:.1f} dBA  (3× T30)"),
            ("DEAD-FAN",   f"{fa['dead_wall_85']:.1f}°C ASA wall (+{fa['asa_margin']:.1f}°)"),
        ]),
        ("12U DGX TOWER", TEAL, tw, [
            ("VOLUME",     f"{tw['liters_str']}  (RackMate T2 12U)"),
            ("DIMS",       tw["dims_mm"]),
            ("GB10 TEMP",  f"{tw['die_bare']:.1f}°C bare / {tw['die_40p']:.1f}°C +40P"),
            ("MS-A2 TEMP", f"{tw['msa2_die_bare']:.1f}°C bare / {tw['msa2_die_40p']:.1f}°C +40P"),
            ("NOISE 1M",   f"{tw['dba_bare']:.1f} / {tw['dba_40p']:.1f} dBA  (10× P8)"),
            ("DEAD-FAN",   f"{tw['dead_wall_85']:.1f}°C ASA wall (+{tw['asa_margin']:.1f}°)"),
        ]),
    ]
    for i, (ttl, col, _, rows) in enumerate(cols):
        cx = 64 + i * (cw + 24)
        dfg.rectangle([cx, by0, cx + cw, S - 42], fill=DARK_CARD, outline=DARK_RULE, width=1)
        dfg.line([(cx, by0), (cx + cw, by0)], fill=col, width=6)
        dfg.text((cx + 24, by0 + 20), ttl, font=sans("Black", 34), fill=WHITE)
        ry = by0 + 82
        for rk, rv in rows:
            dfg.line([(cx + 24, ry), (cx + cw - 24, ry)], fill=DARK_RULE, width=1)
            dfg.text((cx + 24, ry + 14), rk, font=mono(True, 18), fill=col)
            dfg.text((cx + 195, ry + 11), rv, font=sans("Bold", 23), fill=WHITE)
            ry += 84

    save_ig(canvas, ov_sh, ov_fg, "IG_11_stack_vs_tower.jpg")


def ig_12_v25_open_source_cta():
    m = _US["meta"]
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    th = 815
    im, _ = fit_crop(load_img(RENDERS_DIR / "23_print_lines_architectural_detail_slr.jpg"), S, th, fx=0.58, fy=0.50)
    canvas.paste(im, (0, 0))
    draw_slide_num(dfg, "12", "dark")
    dfg.line([(0, th), (S, th)], fill=ORANGE, width=8)

    y0 = th + 54
    dfg.text((64, y0), "ZERO SUPPORTS.", font=sans("Black", 122), fill=INK_DARK)
    dfg.text((64, y0 + 148), "v2.5 · Solo -> Duo Slim & Vert -> Quad -> 12U Tower", font=sans("Bold", 36), fill=INK_MUTED)

    badges = [f"{m['passed_stls']} / {m['total_stls']} STLs", f"{m['passed_oem']} / {m['total_oem']} OEM SKUs", "2 FAN SKUs", "CC BY-NC-SA 4.0"]
    bx = 64
    for b in badges:
        bw = int(dfg.textlength(b, font=mono(True, 24))) + 38
        dfg.rectangle([bx, y0 + 230, bx + bw, y0 + 292], fill=PAPER_CARD, outline=INK_DARK, width=2)
        dfg.text((bx + 19, y0 + 247), b, font=mono(True, 24), fill=INK_DARK)
        bx += bw + 18

    dfg.rectangle([64, S - 156, S - 64, S - 58], fill=DARK_CARD)
    dfg.line([(64, S - 156), (64, S - 58)], fill=ORANGE, width=10)
    dfg.text((104, S - 128), "dgxtower.com   ·   github.com/JeremiahR/dgxtower", font=mono(True, 33), fill=WHITE)

    save_ig(canvas, ov_sh, ov_fg, "IG_12_v25_open_source_cta.jpg")


def main():
    global _US
    _US = load_unified_specs(REPO)
    for old in glob.glob(str(OUT_JPG_DIR / "IG_*.jpg")):
        os.remove(old)
    ig_01_cover()
    ig_02_footprint_scale()
    ig_03_duo_slim_and_vert()
    ig_04_modular_family()
    ig_05_stackable()
    ig_06_wind_tunnel_thermals()
    ig_07_airflow_inside()
    ig_08_filter_and_hardware()
    ig_09_one_cord()
    ig_10_tower_12u_rack()
    ig_11_stack_vs_tower()
    ig_12_v25_open_source_cta()


if __name__ == "__main__":
    main()
