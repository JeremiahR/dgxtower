#!/usr/bin/env python3
"""
DGX STACK — 10-SLIDE INSTAGRAM SQUARE CAROUSEL GENERATOR (`1440 x 1440` Retina)
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/build_instagram_carousel.py`)

Mobile-first, shareable 1:1 square carousel with large bold Inter Black display type, clean short copy,
alternating Obsidian Dark (`#101217`) & Warm Archival Paper (`#F3F0EA`) cards, and max 1 clear idea per slide!
Outputs into `/home/jeremiah/code/msa2frame/desktop_dual_spark/renders/gallery_20_slr/instagram/`.
"""

import glob
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(__file__).resolve().parents[2]
if not (REPO / "ci_report.json").exists():
    REPO = Path("/home/jeremiah/code/msa2frame/dgxtower_repo")

V23_SLR_DIR = Path("/home/jeremiah/code/msa2frame/video_pipeline/renders/desktop_slr_v23")
SLR_DIR = Path("/home/jeremiah/code/msa2frame/desktop_dual_spark/renders/gallery_20_slr")
FALLBACK_SLR_DIR = REPO / "desktop_stack" / "media" / "renders"
IG_DIR  = SLR_DIR / "instagram"
OUT_JPG_DIR = REPO / "desktop_stack" / "media" / "instagram"
os.makedirs(IG_DIR, exist_ok=True)
os.makedirs(OUT_JPG_DIR, exist_ok=True)

_CI = {}

def _ci_phys(eid: str) -> dict:
    for e in _CI.get("physics", {}).get("enclosures", []):
        if e.get("enclosure_id") == eid:
            return e
    return {}

def _ci_ac(eid: str) -> dict:
    for e in _CI.get("acoustics", {}).get("enclosures", []):
        if e.get("enclosure_id") == eid:
            return e
    return {}

S = 1440  # 1440 x 1440 retina square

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
CRIMSON    = (228, 64, 48, 255)
SHADOW     = (0, 0, 0, 215)

_FC = {}

def sans(weight: str, size: int):
    k = ("s", weight, size)
    if k not in _FC:
        f = ImageFont.truetype("/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf", size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _FC[k] = f
    return _FC[k]

def mono(bold: bool, size: int):
    k = ("m", bold, size)
    if k not in _FC:
        p = "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Bold.ttf" if bold else "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Regular.ttf"
        _FC[k] = ImageFont.truetype(p, size)
    return _FC[k]

def load_slr(fn: str):
    stem = Path(fn).stem
    existing = []
    for d in (V23_SLR_DIR, SLR_DIR, FALLBACK_SLR_DIR):
        for ext in (".png", ".jpg"):
            p = d / f"{stem}{ext}"
            if p.exists():
                existing.append(p)
    if not existing:
        raise FileNotFoundError(f"SLR image not found for {fn}")
    newest_mt = max(p.stat().st_mtime for p in existing)
    fresh_pngs = [p for p in existing if p.suffix == ".png" and (newest_mt - p.stat().st_mtime) <= 600.0]
    best = max(fresh_pngs, key=lambda p: p.stat().st_mtime) if fresh_pngs else max(existing, key=lambda p: p.stat().st_mtime)
    return Image.open(best).convert("RGBA")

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

def add_vignette(img: Image.Image, top_h=340, bot_h=380, top_a=185, bot_a=225):
    w, h = img.size
    g = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(top_h):
        a = int(top_a * ((1.0 - y / max(1, top_h)) ** 1.55))
        d.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    for i in range(bot_h):
        y = h - 1 - i
        a = int(bot_a * ((1.0 - i / max(1, bot_h)) ** 1.5))
        d.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    return Image.alpha_composite(img, g)

def draw_slide_num(dfg, num: str, theme="dark"):
    txt = f"{num} / 10"
    f = mono(True, 24)
    tw = int(dfg.textlength(txt, font=f))
    bx0, by0 = S - 64 - tw - 32, 48
    bg = (14, 16, 22, 185) if theme == "dark" else PAPER_CARD
    fg = WHITE if theme == "dark" else INK_DARK
    dfg.rectangle([bx0, by0, S - 64, by0 + 48], fill=bg)
    dfg.line([(bx0, by0), (bx0, by0 + 48)], fill=ORANGE, width=5)
    dfg.text((bx0 + 18, by0 + 10), txt, font=f, fill=fg)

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

    f = sans("ExtraBold", 30)
    tw = int(dfg.textlength(title, font=f))
    pad = 16
    bx0 = (qx + 10) if align == "left" else (qx - 10 - tw - 2 * pad)
    bx1 = bx0 + tw + 2 * pad
    by0, by1 = qy - 26, qy + 26
    dfg.rectangle([bx0, by0, bx1, by1], fill=(14, 16, 22, 220))
    dfg.line([(bx0, by0), (bx0, by1)], fill=ORANGE, width=5)
    dfg.text((bx0 + pad, by0 + 8), title, font=f, fill=WHITE)

def draw_big_arrow(dfg, dsh, rx, ry, rw, rh, crop_box, x0_n, y0_n, x1_n, y1_n, lbl=""):
    cx0, cy0, cw_f, ch_f = crop_box
    x0, y0 = int(rx + ((x0_n - cx0) / cw_f) * rw), int(ry + ((y0_n - cy0) / ch_f) * rh)
    x1, y1 = int(rx + ((x1_n - cx0) / cw_f) * rw), int(ry + ((y1_n - cy0) / ch_f) * rh)
    dx, dy = x1 - x0, y1 - y0
    L = max(1.0, (dx*dx + dy*dy) ** 0.5)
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
    stem = Path(name).stem
    raw_dst = IG_DIR / f"{stem}.png"
    out.save(raw_dst, optimize=False)
    jpg_dst = OUT_JPG_DIR / f"{stem}.jpg"
    out.save(jpg_dst, format="JPEG", quality=94, subsampling=0, optimize=True)
    print(f"[IG 1:1] {jpg_dst} ({jpg_dst.stat().st_size // 1024} KB)")


# =============================================================================
# 10 SIMPLE, LARGE-TYPE INSTAGRAM SQUARE SLIDES (`1440 x 1440`)
# =============================================================================

def ig_01_cover():
    base, _ = fit_crop(load_slr("10_hero_wide_penthouse_workspace_slr.png"), S, S, fx=0.52, fy=0.50)
    base = add_vignette(base, top_h=380, bot_h=400, top_a=195, bot_a=230)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 54), "v2.4 · BAUHAUS OUTSIDE · GAUDÍ INSIDE", font=mono(True, 25), fill=ORANGE)
    draw_slide_num(dfg, "01", "dark")

    dsh.text((64, 102), "DGX STACK", font=sans("Black", 156), fill=SHADOW)
    dfg.text((60, 98), "DGX STACK", font=sans("Black", 156), fill=WHITE)

    dfg.line([(64, S - 285), (S - 64, S - 285)], fill=(255, 255, 255, 115), width=2)
    dfg.line([(64, S - 285), (340, S - 285)], fill=ORANGE, width=6)

    duo_dba = _ci_ac("2x_duo_stackable").get("spl_bare_1m_dba", 23.5)
    duo2_dba = duo_dba + 3.01
    dsh.text((66, S - 252), "750 W ON A DESK.", font=sans("Black", 74), fill=SHADOW)
    dfg.text((64, S - 255), "750 W ON A DESK.", font=sans("Black", 74), fill=WHITE)
    dsh.text((66, S - 166), f"2× Duo + Head · 1 spool/unit · 64.4°C · {duo_dba:.1f}-{duo2_dba:.1f} dBA", font=sans("SemiBold", 34), fill=SHADOW)
    dfg.text((64, S - 168), f"2× Duo + Head · 1 spool/unit · 64.4°C · {duo_dba:.1f}-{duo2_dba:.1f} dBA", font=sans("SemiBold", 34), fill=WHITE_SOFT)

    # Bold swipe badge bottom-right
    dfg.rectangle([S - 310, S - 108, S - 64, S - 52], fill=ORANGE)
    dfg.text((S - 278, S - 94), "SWIPE  ->", font=mono(True, 26), fill=WHITE)

    save_ig(base, ov_sh, ov_fg, "IG_01_cover.png")


def ig_02_footprint_scale():
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    # Clean Warm Paper Header Band
    dfg.text((64, 52), "UNIFIED COMPACT FOOTPRINT · v2.4", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "02", "paper")
    dfg.text((64, 98), "241 × 216 MM", font=sans("Black", 104), fill=INK_DARK)
    dfg.text((64, 218), "2× Duo + Head · 401 mm H · 0 mid-print spool swaps", font=sans("Medium", 35), fill=INK_MUTED)

    # Large Crisp Hero Photo (02)
    py = 296
    ph = S - py
    im, _ = fit_crop(load_slr("02_hero_front_34_desk_slr.png"), S, ph, fx=0.51, fy=0.53)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=ORANGE, width=6)

    # Just 2 clean high-impact stat pills at bottom!
    dfg.rectangle([56, S - 124, 595, S - 48], fill=(14, 16, 22, 220))
    dfg.line([(56, S - 124), (56, S - 48)], fill=ORANGE, width=6)
    dfg.text((82, S - 105), "EVERY UNIT = 1 SPOOL!", font=sans("ExtraBold", 34), fill=WHITE)

    dfg.rectangle([S - 475, S - 124, S - 56, S - 48], fill=(14, 16, 22, 220))
    dfg.line([(S - 475, S - 124), (S - 475, S - 48)], fill=CYAN, width=6)
    dfg.text((S - 448, S - 105), "401 mm STACKED H", font=sans("ExtraBold", 34), fill=WHITE)

    save_ig(canvas, ov_sh, ov_fg, "IG_02_footprint_scale.png")


def ig_03_colorways():
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "MATERIAL & FINISH", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "03", "paper")
    dfg.text((64, 96), "4 COLORWAYS", font=sans("Black", 104), fill=INK_DARK)
    dfg.text((64, 214), "Print in matte ASA (100°C) or PETG-CF (80°C).", font=sans("Medium", 36), fill=INK_MUTED)

    # Full-width photo strip (01)
    py, ph = 290, 810
    im, _ = fit_crop(load_slr("01_lineup_all4_colorways_slr.png"), S, ph, fx=0.50, fy=0.55)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=INK_DARK, width=4)
    dfg.line([(0, py + ph), (S, py + ph)], fill=INK_DARK, width=4)

    # 4 Big Tactile Swatch Chips across the bottom!
    swatches = [
        ("BLACK CF",  (26, 28, 33),    False),
        ("GRAPHITE",  (84, 90, 98),    True),
        ("SLATE",     (126, 134, 146), False),
        ("WHITE",     (234, 236, 240), False),
    ]
    by0 = py + ph + 34
    cw = (S - 128 - 60) // 4
    for i, (nm, rgb, hero) in enumerate(swatches):
        cx = 64 + i * (cw + 20)
        dfg.rectangle([cx, by0, cx + cw, S - 46], fill=DARK_CARD if hero else PAPER_CARD)
        dfg.line([(cx, by0), (cx + cw, by0)], fill=ORANGE if hero else INK_DARK, width=6)
        # Main body circle + Signal Orange accent dot!
        dfg.ellipse((cx + 28, by0 + 36, cx + 124, by0 + 132), fill=(*rgb, 255), outline=WHITE if hero else INK_DARK, width=3)
        dfg.ellipse((cx + 144, by0 + 60, cx + 200, by0 + 116), fill=ORANGE, outline=WHITE if hero else INK_DARK, width=2)
        dfg.text((cx + 28, by0 + 162), nm, font=sans("Black", 34), fill=WHITE if hero else INK_DARK)
        dfg.text((cx + 28, by0 + 208), "HERO PICK" if hero else "ASA / PETG-CF", font=mono(True, 20), fill=ORANGE if hero else INK_MUTED)

    save_ig(canvas, ov_sh, ov_fg, "IG_03_colorways.png")


def ig_04_modular_family():
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "MODULAR FAMILY · 2-FAN ECOSYSTEM", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "04", "paper")
    dfg.text((64, 96), "4 MODULES · 2 FANS", font=sans("Black", 94), fill=INK_DARK)
    dfg.text((64, 212), "Unified 241 × 216 mm base · Fits 9/9 GB10 OEMs", font=sans("Medium", 35), fill=INK_MUTED)

    py, ph = 286, 770
    im, _ = fit_crop(load_slr("30_family_6_modules_v25_lineup_slr.jpg"), S, ph, fx=0.50, fy=0.50)
    canvas.paste(im, (0, py))
    dfg.line([(0, py), (S, py)], fill=INK_DARK, width=4)
    dfg.line([(0, py + ph), (S, py + ph)], fill=INK_DARK, width=4)

    mods = [
        ("SOLO",   "1× P8 · 84 mm",    "615 g FDM", "1 SPOOL"),
        ("DUO",    "1× T30 · 128 mm",  "870 g FDM", "1 SPOOL!"),
        ("2× DUO", "2× T30 · 257 mm",  "64.4°C +F", "FLAGSHIP"),
        ("HEAD",   "1× T30 · 144 mm",  "920 g FDM", "1 SPOOL!"),
    ]
    by0 = py + ph + 32
    cw = (S - 128 - 60) // 4
    for i, (nm, dev, hh, ww) in enumerate(mods):
        cx = 64 + i * (cw + 20)
        dfg.rectangle([cx, by0, cx + cw, S - 46], fill=PAPER_CARD)
        dfg.line([(cx, by0), (cx + cw, by0)], fill=ORANGE if i >= 2 else INK_DARK, width=6)
        dfg.text((cx + 24, by0 + 28), nm, font=sans("Black", 42), fill=INK_DARK)
        dfg.text((cx + 24, by0 + 88), dev, font=sans("Bold", 28), fill=ORANGE)
        dfg.text((cx + 24, by0 + 148), hh, font=mono(True, 26), fill=INK_DARK)
        dfg.text((cx + 24, by0 + 190), ww, font=mono(False, 24), fill=INK_MUTED)

    save_ig(canvas, ov_sh, ov_fg, "IG_04_modular_family.png")


def ig_05_stackable():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    # Top half: 5 Stacking Configurations (25)
    th = 685
    im1, _ = fit_crop(load_slr("25_stacking_configurations_desk_slr.png"), S, th, fx=0.50, fy=0.47)
    im1 = add_vignette(im1, top_h=240, bot_h=100, top_a=195, bot_a=120)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "STACKABILITY", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "05", "dark")
    dsh.text((66, 92), "START WITH 1. STACK TO 6.", font=sans("Black", 74), fill=SHADOW)
    dfg.text((64, 90), "START WITH 1. STACK TO 6.", font=sans("Black", 74), fill=WHITE)
    dfg.text((64, 182), "169 mm (280 W)  ->  401 mm (2× Duo + Head · 750 W)", font=mono(True, 26), fill=WHITE_SOFT)

    # Divider rule
    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    # Bottom half: Backlit 45° Interlock Close-Up (18) w/ ONE huge arrow & 2 big labels!
    by, bh = th + 6, S - th - 6
    im2, cb2 = fit_crop(load_slr("18_stacking_hover_interlock_slr.png"), S, bh, fx=0.50, fy=0.49)
    canvas.paste(im2, (0, by))
    draw_big_arrow(dfg, dsh, 0, by, S, bh, cb2, 0.537, 0.488, 0.536, 0.585)
    draw_pill_tag(dfg, dsh, 0, by, S, bh, cb2, 0.537, 0.468, 0.640, 0.250, "left", "45° PYRAMIDAL FEET")
    draw_pill_tag(dfg, dsh, 0, by, S, bh, cb2, 0.536, 0.605, 0.640, 0.720, "left", "0.0 MM PLAY LOCK")

    save_ig(canvas, ov_sh, ov_fg, "IG_05_stackable.png")


def ig_06_thermals():
    base, _ = fit_crop(load_slr("21_internal_cutaway_airflow_slr.png"), S, S, fx=0.49, fy=0.50)
    base = add_vignette(base, top_h=340, bot_h=460, top_a=205, bot_a=240)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    t_quad = _ci_phys("4x_quad").get("thermal_test", {}).get("peak_die_40ppi_clean_c", 68.8)
    t_duo  = _ci_phys("2x_duo_stackable").get("thermal_test", {}).get("peak_die_c", 62.4)
    t_duo_f = _ci_phys("2x_duo_stackable").get("thermal_test", {}).get("peak_die_40ppi_clean_c", 64.4)
    delta_t = 89.7 - t_duo

    dfg.text((64, 52), "RUST dgx-ci 3D CHT SIMULATION · v2.3", font=mono(True, 24), fill=CYAN)
    draw_slide_num(dfg, "06", "dark")

    dsh.text((64, 92), f"-{delta_t:.1f}°C", font=sans("Black", 154), fill=SHADOW)
    dfg.text((60, 88), f"-{delta_t:.1f}°C", font=sans("Black", 154), fill=ORANGE)
    dsh.text((66, 254), "2× DUO THERMAL BREAK VS SIDE-PULL", font=sans("ExtraBold", 38), fill=SHADOW)
    dfg.text((64, 252), "2× DUO THERMAL BREAK VS SIDE-PULL", font=sans("ExtraBold", 38), fill=WHITE)

    # Clean Giant 3-Bar Comparison Strip at Bottom!
    by0 = S - 375
    dfg.rectangle([56, by0, S - 56, S - 48], fill=(14, 16, 22, 225))
    dfg.line([(56, by0), (S - 56, by0)], fill=CYAN, width=5)
    rows = [
        ("Side-Pull Duct",    89.7, CRIMSON),
        ("2× Duo (+40 PPI)",  t_duo_f, ORANGE),
        ("2× Duo (Bare)",     t_duo, CYAN),
    ]
    ry = by0 + 36
    bar_x0, bar_w = 450, 740
    for lbl, temp, col in rows:
        dfg.text((88, ry + 6), lbl, font=sans("Bold", 34), fill=WHITE)
        dfg.rectangle([bar_x0, ry + 8, bar_x0 + bar_w, ry + 48], fill=(40, 44, 54, 255))
        frac = max(0.1, (temp - 40.0) / 55.0)
        dfg.rectangle([bar_x0, ry + 8, bar_x0 + int(bar_w * frac), ry + 48], fill=col)
        dfg.text((bar_x0 + bar_w + 26, ry + 4), f"{temp:.1f}°C", font=mono(True, 36), fill=col)
        ry += 82
    dfg.text((88, S - 88), f"2× Duo beats monolith Quad ({t_quad:.1f}°C) by -4.4°C · 0.35°C spread!", font=mono(False, 22), fill=WHITE_SOFT)

    save_ig(base, ov_sh, ov_fg, "IG_06_thermals.png")


def ig_07_airflow_inside():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    int_dir = REPO / "desktop_stack" / "media" / "interior"
    # Top half: 12-MP Hasselblad Inside the Scimitar Blade Canyon (INT_01)
    th = 716
    im1, _ = fit_crop(Image.open(int_dir / "INT_01_inside_fins_back_right_canyon_12mp.jpg").convert("RGBA"), S, th, fx=0.50, fy=0.48)
    im1 = add_vignette(im1, top_h=240, bot_h=120, top_a=205, bot_a=150)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "INSPIRED BY SAGRADA FAMILIA · 3.75M ITERATIONS", font=mono(True, 23), fill=ORANGE)
    draw_slide_num(dfg, "07", "dark")
    dsh.text((66, 90), "GAUDÍ INSIDE.", font=sans("Black", 80), fill=SHADOW)
    dfg.text((64, 88), "GAUDÍ INSIDE.", font=sans("Black", 80), fill=WHITE)
    dfg.text((64, 184), "Parameterized 3D curves · zero abrupt right angles", font=mono(True, 25), fill=WHITE_SOFT)

    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    # Bottom half: 12-MP Hasselblad Top-Down Plan Section (INT_09) + punchline!
    by, bh = th + 6, S - th - 6
    im2, _ = fit_crop(Image.open(int_dir / "INT_09_topdown_horizontal_section_bay1_12mp.jpg").convert("RGBA"), S, bh, fx=0.50, fy=0.56)
    im2 = add_vignette(im2, top_h=90, bot_h=250, top_a=90, bot_a=235)
    canvas.paste(im2, (0, by))
    dsh.text((66, S - 178), "GREAT ARCHITECTURE = THERMAL DESIGN", font=sans("Black", 52), fill=SHADOW)
    dfg.text((64, S - 180), "GREAT ARCHITECTURE = THERMAL DESIGN", font=sans("Black", 52), fill=WHITE)
    dfg.text((64, S - 94), "Quad vs v2.2: -21% FDM (-410 g) · -6.8% dT · -38% noise pwr", font=mono(True, 24), fill=ORANGE)

    save_ig(canvas, ov_sh, ov_fg, "IG_07_airflow_inside.png")


def ig_08_filter_and_hardware():
    canvas = Image.new("RGBA", (S, S), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    # Top half: Tool-Free 40 PPI Filter Slide-Out (26)
    th = 716
    im1, cb1 = fit_crop(load_slr("26_filter_slide_out_cleaning_slr.png"), S, th, fx=0.47, fy=0.48)
    im1 = add_vignette(im1, top_h=230, bot_h=100, top_a=195, bot_a=130)
    canvas.paste(im1, (0, 0))
    dfg.text((64, 48), "PETG-CF BEZEL + 3.4 MM ORANGE GUARD · v2.4", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "08", "dark")
    dsh.text((66, 90), "ANTI-SUCK 40 PPI FILTER", font=sans("Black", 66), fill=SHADOW)
    dfg.text((64, 88), "ANTI-SUCK 40 PPI FILTER", font=sans("Black", 66), fill=WHITE)
    dfg.text((64, 174), "91% open Orange PETG guard · zero AMS swaps · zero tools", font=sans("SemiBold", 30), fill=WHITE_SOFT)
    draw_big_arrow(dfg, dsh, 0, 0, S, th, cb1, 0.292, 0.545, 0.292, 0.390, "SLIDE UP")

    dfg.line([(0, th), (S, th)], fill=ORANGE, width=6)

    # Bottom half: Exploded Steel M4 Bolts & Captive Nuts (17)
    by, bh = th + 6, S - th - 6
    im2, _ = fit_crop(load_slr("17_macro_exploded_bolts_and_nuts_slr.png"), S, bh, fx=0.48, fy=0.46)
    im2 = add_vignette(im2, top_h=90, bot_h=240, top_a=100, bot_a=225)
    canvas.paste(im2, (0, by))
    dsh.text((66, S - 178), "STEEL M4 HEX NUTS", font=sans("Black", 72), fill=SHADOW)
    dfg.text((64, S - 180), "STEEL M4 HEX NUTS", font=sans("Black", 72), fill=WHITE)
    dfg.text((64, S - 94), "M4×40 / M4×45 / M4×20 · pure circular bores", font=mono(True, 27), fill=ORANGE)

    save_ig(canvas, ov_sh, ov_fg, "IG_08_filter_and_hardware.png")


def ig_09_one_cord():
    base, cb = fit_crop(load_slr("11_rear_34_full_cabled_slr.png"), S, S, fx=0.56, fy=0.50)
    base = add_vignette(base, top_h=340, bot_h=260, top_a=205, bot_a=200)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    dfg.text((64, 52), "REAR CABLE MANAGEMENT", font=mono(True, 24), fill=ORANGE)
    draw_slide_num(dfg, "09", "dark")

    dsh.text((64, 92), "1 CORD.", font=sans("Black", 150), fill=SHADOW)
    dfg.text((60, 88), "1 CORD.", font=sans("Black", 150), fill=WHITE)
    dsh.text((66, 250), "7 power leads + uplink", font=sans("SemiBold", 36), fill=SHADOW)
    dfg.text((64, 248), "7 power leads + uplink", font=sans("SemiBold", 36), fill=WHITE_SOFT)
    dsh.text((66, S - 76), "S-CURVE ALCOVE · 6.2×6.4 PWM NOTCH · RIGID L-HOOK GATE", font=mono(True, 22), fill=SHADOW)
    dfg.text((64, S - 78), "S-CURVE ALCOVE · 6.2×6.4 PWM NOTCH · RIGID L-HOOK GATE", font=mono(True, 22), fill=ORANGE)

    # Just 3 crystal-clear, separate, large pill tags with generous right margin!
    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.595, 0.195, 0.675, 0.190, "left", "8-PORT SWITCH")
    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.595, 0.312, 0.675, 0.320, "left", "MS-A2 + PCIE NIC")
    draw_pill_tag(dfg, dsh, 0, 0, S, S, cb, 0.655, 0.725, 0.685, 0.725, "left", "FRENCH-CLEAT NA-FC1")

    save_ig(base, ov_sh, ov_fg, "IG_09_one_cord.png")


def ig_10_zero_supports_cta():
    canvas = Image.new("RGBA", (S, S), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)), Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    # Top 57%: Dramatic Print-Lines Architectural Detail Macro (23)
    th = 815
    im, _ = fit_crop(load_slr("23_print_lines_architectural_detail_slr.png"), S, th, fx=0.58, fy=0.50)
    canvas.paste(im, (0, 0))
    draw_slide_num(dfg, "10", "dark")
    dfg.line([(0, th), (S, th)], fill=ORANGE, width=8)

    # Bottom 43%: Bold Warm Archival Paper Open-Source CTA Closer!
    y0 = th + 54
    dfg.text((64, y0), "ZERO SUPPORTS.", font=sans("Black", 122), fill=INK_DARK)
    dfg.text((64, y0 + 148), "v2.4 · -21% to -27% FDM · -38% to -45% noise", font=sans("Bold", 38), fill=INK_MUTED)

    geo = _CI.get("geometry", {})
    pmat = _CI.get("partner_matrix", {})
    stl_s = f"{geo.get('passed_stls', 27)} / {geo.get('total_stls', 27)} STLs"
    oem_s = f"{pmat.get('passed_combinations', 36)} / {pmat.get('total_combinations', 36)} OEM SKUs"
    # 3 big verification pills
    badges = [stl_s, oem_s, "MIT OPEN SOURCE"]
    bx = 64
    for b in badges:
        bw = int(dfg.textlength(b, font=mono(True, 26))) + 44
        dfg.rectangle([bx, y0 + 230, bx + bw, y0 + 292], fill=PAPER_CARD, outline=INK_DARK, width=2)
        dfg.text((bx + 22, y0 + 245), b, font=mono(True, 26), fill=INK_DARK)
        bx += bw + 22

    # Giant High-Contrast URL Banner at Bottom
    dfg.rectangle([64, S - 156, S - 64, S - 58], fill=DARK_CARD)
    dfg.line([(64, S - 156), (64, S - 58)], fill=ORANGE, width=10)
    dfg.text((104, S - 128), "dgxtower.com   ·   github.com/JeremiahR/dgxtower", font=mono(True, 33), fill=WHITE)

    save_ig(canvas, ov_sh, ov_fg, "IG_10_zero_supports_cta.png")


def main():
    global _CI
    ci_path = REPO / "ci_report.json"
    if ci_path.exists():
        _CI = json.loads(ci_path.read_text())
    for old in glob.glob(str(IG_DIR / "IG_*.png")):
        os.remove(old)
    ig_01_cover()
    ig_02_footprint_scale()
    ig_03_colorways()
    ig_04_modular_family()
    ig_05_stackable()
    ig_06_thermals()
    ig_07_airflow_inside()
    ig_08_filter_and_hardware()
    ig_09_one_cord()
    ig_10_zero_supports_cta()


if __name__ == "__main__":
    main()
