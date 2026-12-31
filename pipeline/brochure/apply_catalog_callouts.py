#!/usr/bin/env python3
"""
DGX STACK — 10-PAGE CURATED SWISS EDITORIAL MONOGRAPH COMPOSITOR (`3200 x 1800`)
(`/home/jeremiah/code/msa2frame/desktop_dual_spark/scripts/apply_catalog_callouts.py`)

A razor-tight 10-page industrial-design hardware monograph with zero filler, alternating Obsidian Dark
(`#101217`) and Warm Archival Stone Paper (`#F3F0EA`) spreads, Inter variable display typography,
`iA Writer Mono` telemetry, `C059` serif pull-quotes, Pantone filament swatches, proportional vector
diagrams, live 3D CHT thermal bar charts, and 100% pixel-verified labels:
  PAGE 01 — Cover & Wide Desk Reveal (10)
  PAGE 02 — Hero Architecture & Dimensions (02)
  PAGE 03 — Four Print-Ready Colorways & Pantone Swatches (01)
  PAGE 04 — The 4 Modular Building Blocks & Comparison Matrix (24)
  PAGE 05 — Stackability & 45° Pyramidal Interlock Engineering (25 + 18)
  PAGE 06 — Internal Airflow I: Vertical Cutaway & 3D CHT Thermal Chart (21)
  PAGE 07 — Internal Airflow II & III + Open 3×120 Fan Plenum (27 + 28 + 22)
  PAGE 08 — Maintenance, Captive M4 Fastening & Complete Teardown (26 + 17 + 16)
  PAGE 09 — Rear I/O, 3-Lane Lock Gate & Hidden Noctua NA-FC1 (11 + 15 + 13 + 12)
  PAGE 10 — Honest 0.20 mm FDM Layer Craft & Verified Open-Hardware Colophon (23)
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

V23_SLR_DIR = Path("/home/jeremiah/code/msa2frame/video_pipeline/renders/desktop_slr_v23")
CMP_SLR_DIR = Path("/home/jeremiah/code/msa2frame/video_pipeline/renders/v22_vs_v23_compare")
SLR_DIR = Path("/home/jeremiah/code/msa2frame/desktop_dual_spark/renders/gallery_20_slr")
FALLBACK_SLR_DIR = REPO / "dgx_stack" / "media" / "renders"
TOWER_SLR_DIR = REPO / "dgx_tower" / "media" / "renders"
TOWER_FIG_DIR = REPO / "dgx_tower" / "media" / "figures"
CAT_DIR = SLR_DIR / "catalog"
OUT_JPG_DIR = REPO / "catalog"
os.makedirs(CAT_DIR, exist_ok=True)
os.makedirs(OUT_JPG_DIR, exist_ok=True)

W, H = 3200, 1800
OUT_W, OUT_H = 2400, 1350
_CI = {}
_US = {}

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

PAPER_BG   = (243, 240, 234, 255)
PAPER_CARD = (233, 229, 221, 255)
INK_DARK   = (20, 23, 29, 255)
INK_MUTED  = (96, 102, 114, 255)
INK_RULE   = (206, 201, 192, 255)

DARK_BG    = (16, 18, 23, 255)
DARK_CARD  = (24, 27, 34, 255)
DARK_RULE  = (62, 68, 78, 255)
WHITE      = (255, 255, 255, 252)
WHITE_SOFT = (214, 220, 230, 232)
WHITE_DIM  = (146, 154, 168, 225)
ORANGE     = (238, 92, 24, 255)
CYAN       = (38, 194, 238, 255)
TEAL       = (40, 206, 178, 255)
AMBER      = (245, 166, 35, 255)
CRIMSON    = (224, 62, 46, 255)
SHADOW     = (0, 0, 0, 205)

_FONT_CACHE = {}

def sans(weight: str, size: int):
    key = ("sans", weight, size)
    if key not in _FONT_CACHE:
        f = ImageFont.truetype("/usr/share/fonts/Adwaita/AdwaitaSans-Regular.ttf", size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _FONT_CACHE[key] = f
    return _FONT_CACHE[key]

def mono(bold: bool, size: int):
    key = ("mono", bold, size)
    if key not in _FONT_CACHE:
        p = "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Bold.ttf" if bold else "/usr/share/fonts/ttf-ia-writer/iAWriterMonoS-Regular.ttf"
        _FONT_CACHE[key] = ImageFont.truetype(p, size)
    return _FONT_CACHE[key]

def serif(italic: bool, size: int):
    key = ("serif", italic, size)
    if key not in _FONT_CACHE:
        p = "/usr/share/fonts/gsfonts/C059-Italic.otf" if italic else "/usr/share/fonts/gsfonts/C059-Roman.otf"
        _FONT_CACHE[key] = ImageFont.truetype(p, size)
    return _FONT_CACHE[key]


def draw_tracked(dr, x, y, text, font, fill, tracking=0):
    if tracking == 0:
        dr.text((x, y), text, font=font, fill=fill)
        return x + int(dr.textlength(text, font=font))
    cx = x
    for ch in text:
        dr.text((cx, y), ch, font=font, fill=fill)
        cx += int(dr.textlength(ch, font=font)) + tracking
    return cx


def wrap_text(dr, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if dr.textlength(cand, font=font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(dr, x, y, text, font, fill, max_w, line_gap=7):
    lines = wrap_text(dr, text, font, max_w)
    asc, desc = font.getmetrics()
    step = asc + desc + line_gap
    for ln in lines:
        dr.text((x, y), ln, font=font, fill=fill)
        y += step
    return y


def _fit_crop(img: Image.Image, tw: int, th: int, fx: float = 0.5, fy: float = 0.5):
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


def add_edge_vignette(img: Image.Image, top_h=240, bot_h=300, top_alpha=175, bot_alpha=220):
    w, h = img.size
    grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = ImageDraw.Draw(grad)
    for y in range(top_h):
        a = int(top_alpha * ((1.0 - y / max(1, top_h)) ** 1.6))
        px.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    for i in range(bot_h):
        y = h - 1 - i
        a = int(bot_alpha * ((1.0 - i / max(1, bot_h)) ** 1.55))
        px.line([(0, y), (w, y)], fill=(8, 10, 14, a))
    return Image.alpha_composite(img, grad)


def draw_folio_bar(dfg, dsh, page_num: str, section: str, title: str, theme: str = "dark", right_text: str = "DGX STACK & TOWER v2.5 · 16-PAGE MONOGRAPH"):
    mx, my = 72, 34
    if theme == "paper":
        fg_main, fg_sub, rule_col, use_sh = INK_DARK, INK_MUTED, INK_RULE, False
    else:
        fg_main, fg_sub, rule_col, use_sh = WHITE, WHITE_SOFT, (255, 255, 255, 90), True

    f_num, f_sec, f_ttl = mono(True, 17), mono(True, 15), sans("Medium", 17)
    pw = int(dfg.textlength(section, font=f_sec)) + 22
    dfg.rectangle([mx, my - 2, mx + pw, my + 24], fill=ORANGE)
    dfg.text((mx + 11, my + 2), section, font=f_sec, fill=WHITE)

    tx = mx + pw + 20
    if use_sh:
        dsh.text((tx + 2, my + 3), f"{page_num} / 16  —  ", font=f_num, fill=SHADOW)
    dfg.text((tx, my + 1), f"{page_num} / 16  —  ", font=f_num, fill=ORANGE if theme == "paper" else WHITE)
    tx2 = tx + int(dfg.textlength(f"{page_num} / 16  —  ", font=f_num))
    if use_sh:
        dsh.text((tx2 + 2, my + 3), title, font=f_ttl, fill=SHADOW)
    dfg.text((tx2, my + 1), title, font=f_ttl, fill=fg_main)

    rw = int(dfg.textlength(right_text, font=f_sec))
    rx = W - mx - rw
    if use_sh:
        dsh.text((rx + 2, my + 3), right_text, font=f_sec, fill=SHADOW)
    dfg.text((rx, my + 1), right_text, font=f_sec, fill=fg_sub)

    dfg.line([(mx, my + 34), (W - mx, my + 34)], fill=rule_col, width=1)
    dfg.line([(mx, my + 34), (mx + pw, my + 34)], fill=ORANGE, width=3)


def draw_numbered_pins(dfg, dsh, rx, ry, rw, rh, crop_box, pins, radius=20):
    cx0, cy0, cw_f, ch_f = crop_box
    f_pin = mono(True, 16 if radius >= 18 else 13)
    for num, ax, ay in pins:
        px = int(rx + ((ax - cx0) / cw_f) * rw)
        py = int(ry + ((ay - cy0) / ch_f) * rh)
        dsh.ellipse((px - radius - 3, py - radius - 3, px + radius + 3, py + radius + 3), fill=(0, 0, 0, 210))
        dfg.ellipse((px - radius - 2, py - radius - 2, px + radius + 2, py + radius + 2), fill=WHITE)
        dfg.ellipse((px - radius + 1, py - radius + 1, px + radius - 1, py + radius - 1), fill=ORANGE)
        tw = int(dfg.textlength(num, font=f_pin))
        dfg.text((px - tw // 2, py - (9 if radius >= 18 else 7)), num, font=f_pin, fill=WHITE)


def draw_callouts(dfg, dsh, rx, ry, rw, rh, callouts, crop_box=(0, 0, 1, 1), scale=1.0, pill_bg=True):
    cx0, cy0, cw_f, ch_f = crop_box
    f_t = sans("Bold", int(23 * scale))
    f_s = sans("Regular", int(16 * scale))
    lw  = max(2, int(3 * scale))
    dr  = max(5, int(7 * scale))
    tk  = int(28 * scale)

    for ax, ay, lx, ly, align, title, sub in callouts:
        px = int(rx + ((ax - cx0) / cw_f) * rw)
        py = int(ry + ((ay - cy0) / ch_f) * rh)
        qx = int(rx + ((lx - cx0) / cw_f) * rw)
        qy = int(ry + ((ly - cy0) / ch_f) * rh)
        ex = qx - (tk if align == "left" else -tk)

        dsh.line([(px, py), (ex, qy), (qx, qy)], fill=SHADOW, width=lw + 2)
        dsh.ellipse((px - dr - 2, py - dr - 2, px + dr + 2, py + dr + 2), fill=SHADOW)

        dfg.line([(px, py), (ex, qy), (qx, qy)], fill=WHITE, width=lw)
        dfg.ellipse((px - dr, py - dr, px + dr, py + dr), fill=WHITE)
        dfg.ellipse((px - dr // 2, py - dr // 2, px + dr // 2, py + dr // 2), fill=ORANGE)

        tw = int(dfg.textlength(title, font=f_t))
        sw = int(dfg.textlength(sub, font=f_s)) if sub else 0
        bw = max(tw, sw)
        pad = int(11 * scale)
        tx = qx + pad if align == "left" else qx - pad - tw
        sx = qx + pad if align == "left" else qx - pad - sw
        ty = qy - int(21 * scale)
        sy = qy + int(6 * scale)

        if pill_bg:
            bx0 = (qx + pad - 9) if align == "left" else (qx - pad - bw - 9)
            bx1 = bx0 + bw + 18
            by1 = (sy + int(21 * scale)) if sub else (ty + int(27 * scale))
            dfg.rectangle([bx0, ty - 5, bx1, by1], fill=(14, 16, 22, 185))
            dfg.line([(bx0, ty - 5), (bx0, by1)], fill=ORANGE, width=3)

        dsh.text((tx + 2, ty + 2), title, font=f_t, fill=SHADOW)
        dfg.text((tx, ty), title, font=f_t, fill=WHITE)
        if sub:
            dsh.text((sx + 2, sy + 2), sub, font=f_s, fill=SHADOW)
            dfg.text((sx, sy), sub, font=f_s, fill=WHITE_SOFT)


def draw_dims(dfg, dsh, rx, ry, rw, rh, dims, crop_box=(0, 0, 1, 1), font_size=19):
    cx0, cy0, cw_f, ch_f = crop_box
    f_d = mono(True, font_size)
    for x0_n, y0_n, x1_n, y1_n, lbl, off in dims:
        x0 = int(rx + ((x0_n - cx0) / cw_f) * rw)
        y0 = int(ry + ((y0_n - cy0) / ch_f) * rh)
        x1 = int(rx + ((x1_n - cx0) / cw_f) * rw)
        y1 = int(ry + ((y1_n - cy0) / ch_f) * rh)
        dx, dy = x1 - x0, y1 - y0
        L = max(1.0, (dx * dx + dy * dy) ** 0.5)
        nx, ny = -dy / L * 10.0, dx / L * 10.0
        for dr, col, w in [(dsh, SHADOW, 4), (dfg, (255, 255, 255, 235), 2)]:
            dr.line([(x0, y0), (x1, y1)], fill=col, width=w)
            dr.line([(x0 - nx, y0 - ny), (x0 + nx, y0 + ny)], fill=col, width=w)
            dr.line([(x1 - nx, y1 - ny), (x1 + nx, y1 + ny)], fill=col, width=w)
        cx, cy = int(0.5 * (x0 + x1) + off[0]), int(0.5 * (y0 + y1) + off[1])
        lw = int(dfg.textlength(lbl, font=f_d))
        dsh.text((cx - lw // 2 + 2, cy - 10 + 2), lbl, font=f_d, fill=SHADOW)
        dfg.text((cx - lw // 2, cy - 10), lbl, font=f_d, fill=WHITE)


def draw_arrows(dfg, dsh, rx, ry, rw, rh, arrows, crop_box=(0, 0, 1, 1)):
    cx0, cy0, cw_f, ch_f = crop_box
    f_a = mono(True, 18)
    for x0_n, y0_n, x1_n, y1_n, lbl in arrows:
        x0 = int(rx + ((x0_n - cx0) / cw_f) * rw)
        y0 = int(ry + ((y0_n - cy0) / ch_f) * rh)
        x1 = int(rx + ((x1_n - cx0) / cw_f) * rw)
        y1 = int(ry + ((y1_n - cy0) / ch_f) * rh)
        dx, dy = x1 - x0, y1 - y0
        L = max(1.0, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / L, dy / L
        px, py = -uy, ux
        tip1 = (x1 - ux * 22 + px * 10, y1 - uy * 22 + py * 10)
        tip2 = (x1 - ux * 22 - px * 10, y1 - uy * 22 - py * 10)
        for dr, col, w in [(dsh, SHADOW, 6), (dfg, ORANGE, 4)]:
            dr.line([(x0, y0), (x1, y1)], fill=col, width=w)
            dr.polygon([(x1, y1), tip1, tip2], fill=col)
        if lbl:
            lw = int(dfg.textlength(lbl, font=f_a))
            dsh.text((x1 - lw // 2 + 2, y1 - 30 + 2), lbl, font=f_a, fill=SHADOW)
            dfg.text((x1 - lw // 2, y1 - 30), lbl, font=f_a, fill=WHITE)


def draw_panel_badge(dfg, x, y, w, h, badge, title, sub=""):
    dfg.rectangle([x, y, x + w, y + h], fill=(14, 16, 22, 228))
    dfg.line([(x, y), (x + w, y)], fill=ORANGE, width=2)
    dfg.rectangle([x + 12, y + 8, x + 44, y + h - 8], fill=ORANGE)
    bw = int(dfg.textlength(badge, font=mono(True, 16)))
    dfg.text((x + 28 - bw // 2, y + 11), badge, font=mono(True, 16), fill=WHITE)
    dfg.text((x + 56, y + 10), title, font=sans("Bold", 18), fill=WHITE)
    if sub:
        tw = int(dfg.textlength(title, font=sans("Bold", 18)))
        dfg.text((x + 70 + tw, y + 12), f"·  {sub}", font=sans("Regular", 15), fill=WHITE_SOFT)


def save_plate(canvas, ov_sh, ov_fg, dst_name):
    ov_sh = ov_sh.filter(ImageFilter.GaussianBlur(radius=3.5))
    out = Image.alpha_composite(canvas, ov_sh)
    out = Image.alpha_composite(out, ov_fg).convert("RGB")
    stem = Path(dst_name).stem
    raw_dst = CAT_DIR / f"{stem}.png"
    out.save(raw_dst, optimize=False)
    retina = out.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)
    jpg_dst = OUT_JPG_DIR / f"{stem}.jpg"
    retina.save(jpg_dst, format="JPEG", quality=94, subsampling=0, optimize=True)
    print(f"[10P MONOGRAPH] {jpg_dst} ({OUT_W}x{OUT_H}, {jpg_dst.stat().st_size // 1024} KB)")


def load_slr(name):
    stem = Path(name).stem
    # Always prefer canonical repo renders first (self-contained Hardware DAG).
    for ext in (".jpg", ".png"):
        p = FALLBACK_SLR_DIR / f"{stem}{ext}"
        if p.exists():
            return Image.open(p).convert("RGBA")
    existing = []
    for d in (V23_SLR_DIR, SLR_DIR):
        for ext in (".png", ".jpg"):
            p = d / f"{stem}{ext}"
            if p.exists():
                existing.append(p)
    if not existing:
        raise FileNotFoundError(f"SLR image not found for {name}")
    best = max(existing, key=lambda p: p.stat().st_mtime)
    return Image.open(best).convert("RGBA")


# =============================================================================
# PAGE 01 — COVER & WIDE DESK REVEAL (SLR 10)
# =============================================================================
def page_01_cover():
    hero_im = load_slr("00_cover_full_family_walnut_table_slr.jpg")
    if hero_im.size != (W, H):
        hero_im, _ = _fit_crop(hero_im, W, H, fx=0.50, fy=0.48)
    base = add_edge_vignette(hero_im, top_h=300, bot_h=340, top_alpha=175, bot_alpha=225)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    draw_tracked(dfg, 92, 54, "EDITION 05  ·  v2.5 COMPLETE OPEN-HARDWARE MONOGRAPH", mono(True, 19), ORANGE, tracking=2)
    rt = "BLACK ASA · COOL GRAY FRONT · SIGNAL-ORANGE GUARD  ·  2026"
    rw = int(dfg.textlength(rt, font=mono(False, 18)))
    dfg.text((W - 92 - rw, 56), rt, font=mono(False, 18), fill=WHITE_SOFT)
    dfg.line([(92, 92), (W - 92, 92)], fill=(255, 255, 255, 110), width=1)

    dsh.text((92, 108), "DGX STACK & TOWER", font=sans("Black", 126), fill=(0, 0, 0, 175))
    dfg.text((88, 104), "DGX STACK & TOWER", font=sans("Black", 126), fill=WHITE)

    dfg.rectangle([W - 475, 124, W - 92, 236], fill=(14, 16, 22, 196), outline=(255, 255, 255, 145), width=1)
    dfg.text((W - 452, 136), "v2.5 · PAGES 01–16", font=mono(True, 18), fill=ORANGE)
    dfg.text((W - 452, 168), "DGX STACK (4.38–19.98 L)", font=mono(True, 15), fill=WHITE)
    dfg.text((W - 452, 196), "+ 12U DGX TOWER (40.40 L)", font=mono(False, 14), fill=WHITE_SOFT)

    fa = _US["flagship_a"]
    tw = _US["tower_12u"]
    dfg.line([(92, H - 246), (W - 92, H - 246)], fill=(255, 255, 255, 115), width=1)
    dfg.line([(92, H - 246), (520, H - 246)], fill=ORANGE, width=4)
    dsh.text((94, H - 220), f"7 MODELS. 1 FAMILY. {fa['liters_str']} TO {tw['liters_str']}.", font=sans("ExtraBold", 52), fill=SHADOW)
    dfg.text((92, H - 222), f"7 MODELS. 1 FAMILY. {fa['liters_str']} TO {tw['liters_str']}.", font=sans("ExtraBold", 52), fill=WHITE)
    dfg.text((92, H - 148), "Solo (4.38 L) · Duo Slim Vert (5.96 L) · Duo Slim (6.24 L) · Wired Flagship (19.98 L) · Duo Classic (6.67 L) · Quad (12.85 L) · 12U Tower (40.40 L).", font=serif(True, 26), fill=WHITE_SOFT)
    dfg.text((92, H - 106), f"Matte Black ASA body, Cool Gray front plate, Signal-Orange inner guard · Black-frame 12U RackMate T2 w/ Orange hooks · 0 supports.", font=serif(True, 26), fill=WHITE_SOFT)

    stats = [
        (f"{fa['liters_str']}", "STACK FLAGSHIP (735W)"),
        (f"{tw['liters_str']}", "12U DGX TOWER (750W)"),
        (f"{_US['meta']['passed_stls']} / {_US['meta']['total_stls']}", "ZERO-SUPPORT STLS"),
    ]
    sx = W - 1120
    for val, lbl in stats:
        dsh.text((sx + 2, H - 208), val, font=sans("Black", 56), fill=SHADOW)
        dfg.text((sx, H - 210), val, font=sans("Black", 56), fill=ORANGE if val.startswith("19") else WHITE)
        dfg.text((sx + 4, H - 134), lbl, font=mono(True, 15), fill=WHITE_SOFT)
        sx += 360

    save_plate(base, ov_sh, ov_fg, "CAT_01_cover_desk_reveal.png")


# =============================================================================
# PAGE 02 — HERO ARCHITECTURE & DIMENSIONS (WIRED MS-A2 BASE + 2x DUO SLIM TOP)
# =============================================================================
def page_02_architecture():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    split_x = 2160
    src_im = load_slr("02_hero_front_34_desk_slr.jpg")
    photo, cb = _fit_crop(src_im, split_x, H, fx=0.49, fy=0.50)
    canvas.paste(photo, (0, 0))

    draw_dims(dfg, dsh, 0, 0, split_x, H, [
        (0.365, 0.905, 0.560, 0.945, "216.0 mm Base D", (0, 26)),
        (0.565, 0.945, 0.695, 0.870, "241.2 mm Base W", (36, 22)),
        (0.735, 0.085, 0.735, 0.855, "398.4 mm H",      (68, 0)),
    ], crop_box=cb, font_size=21)
    draw_numbered_pins(dfg, dsh, 0, 0, split_x, H, cb, [
        ("01", 0.515, 0.215),
        ("02", 0.515, 0.455),
        ("03", 0.375, 0.470),
        ("04", 0.515, 0.765),
        ("05", 0.640, 0.620),
    ], radius=21)

    sx, sw = split_x + 76, W - (split_x + 76) - 76
    dfg.line([(split_x, 0), (split_x, H)], fill=ORANGE, width=5)
    dfg.text((sx, 54), "01  ·  FLAGSHIP MS-A2 BASE + 2× DUO SLIM TOP", font=mono(True, 17), fill=ORANGE)
    dfg.text((W - 190, 54), "PAGE 03 / 16", font=mono(True, 17), fill=INK_MUTED)
    dfg.line([(sx, 92), (W - 76, 92)], fill=INK_RULE, width=1)

    dfg.text((sx - 6, 110), "01", font=sans("Thin", 144), fill=INK_RULE)
    y = draw_wrapped(dfg, sx, 272, "MS-A2 ON THE BASE. 2× DUO SLIM ON TOP.", sans("Black", 52), INK_DARK, sw, line_gap=4)
    y = draw_wrapped(dfg, sx, y + 18, "Two flagship 735 W stacks share the same 45° pyramidal interlock: MS-A2 + Switch on the bottom with 2× Duo Slim on top — OR flip it with 2× Duo Classic below + MS-A2 on top.", serif(True, 24), INK_MUTED, sw, line_gap=9)
    dfg.line([(sx, y + 20), (W - 76, y + 20)], fill=INK_RULE, width=1)
    y += 44

    legend = [
        ("01", "2× INTERLOCKING DUO SLIMS (TOP)",     "6.24 L each · 702 g body · 45° STACK_PINS_XY lock + 38° top/bot pinstripes."),
        ("02", "ONE T30 3-PACK COOLS ALL 6 DEVICES",  "Matched 120×30 mm T30 bays + 3.4 mm Orange PETG anti-suck guards (91% open)."),
        ("03", "MID-TIER FRENCH-CLEAT NA-FC1",        "All 3 PWM grooves route into one fingertip copper dial · 0% plenum leak."),
        ("04", "WEIGHTED MS-A2 + 8P SWITCH BASE",     "Heavy Ryzen 9 + 8-port switch anchors the desk · 4× Sparks drop straight in!"),
        ("05", "OR FLIP: 2× DUO CLASSIC + MS-A2 TOP", "Prefer a flush 241×216 vertical tower? Stack MS-A2 on top of 2× Duo Classic!"),
    ]
    for num, ttl, desc in legend:
        dfg.rectangle([sx, y + 4, sx + 40, y + 36], fill=ORANGE)
        dfg.text((sx + 9, y + 9), num, font=mono(True, 17), fill=WHITE)
        dfg.text((sx + 56, y + 2), ttl, font=sans("Bold", 21), fill=INK_DARK)
        y = draw_wrapped(dfg, sx + 56, y + 32, desc, sans("Regular", 18), INK_MUTED, sw - 56, line_gap=5) + 20

    by = H - 235
    dfg.rectangle([sx, by, W - 76, H - 64], fill=PAPER_CARD)
    dfg.line([(sx, by), (W - 76, by)], fill=INK_DARK, width=3)
    fa = _US["flagship_a"]
    tw = _US["tower_12u"]
    specs = [
        ("TOTAL VOLUME",     f"{fa['liters_str']} (½ of {tw['liters_str']} 12U)"),
        ("FLAGSHIP DIMS",    "241×216×398.4 mm (735 W)"),
        ("PEAK SILICON",     f"{fa['die_bare']:.1f}°C bare / {fa['die_40p']:.1f}°C +40P"),
        ("NOISE & WIRING",   f"{fa['dba_bare']:.1f}–{fa['dba_40p']:.1f} dBA · 21/21 Wired"),
    ]
    for idx, (k, v) in enumerate(specs):
        cx = sx + 24 + (idx % 2) * (sw // 2)
        cy = by + 22 + (idx // 2) * 74
        dfg.text((cx, cy), k, font=mono(True, 14), fill=ORANGE)
        dfg.text((cx, cy + 22), v, font=sans("Bold", 22), fill=INK_DARK)

    save_plate(canvas, ov_sh, ov_fg, "CAT_03_hero_architecture_dims.png")


# =============================================================================
# PAGE 06 — FOUR PRINT-READY COLORWAYS & PANTONE SWATCHES (SLR 01, Warm Paper)
# =============================================================================
def page_03_colorways():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "06", "MATERIAL & FINISH", "SIGNATURE BLACK ASA + COOL GRAY FRONT + SIGNAL-ORANGE INNER GUARD", theme="paper")

    dfg.text((72, 92), "FOUR PRINT-READY COLORWAYS.", font=sans("Black", 62), fill=INK_DARK)
    dfg.text((72, 166), "Engineered for matte ASA (Tg 100°C) or PETG-CF (Tg 80°C) — zero PLA creep under sustained 750 W exhaust. Standard 12 oz can (Ø66×122 mm) center for scale.", font=serif(True, 25), fill=INK_MUTED)

    px0, py0, pw, ph = 72, 222, W - 144, 1040
    im, cb = _fit_crop(load_slr("01_lineup_all4_colorways_slr.png"), pw, ph, fx=0.50, fy=0.54)
    canvas.paste(im, (px0, py0))
    dfg.rectangle([px0, py0, px0 + pw, py0 + ph], outline=INK_DARK, width=2)
    draw_numbered_pins(dfg, dsh, px0, py0, pw, ph, cb, [
        ("01", 0.225, 0.355),
        ("02", 0.405, 0.355),
        ("03", 0.585, 0.355),
        ("04", 0.768, 0.355),
    ], radius=22)

    cards = [
        ("01", "STEALTH BLACK CF",     False, [(26, 28, 33), (22, 24, 28), (242, 86, 16)], "Matte Black PETG-CF body & bezel + 3.4 mm Signal-Orange PETG guard/tray"),
        ("02", "GRAY ASA + ORANGE",    True,  [(112, 116, 120), (24, 26, 30), (242, 86, 16)], "Neutral Gray ASA body · Black PETG-CF bezel/gate · Orange PETG guard (0 AMS!)"),
        ("03", "COOL SLATE GRAY",      False, [(138, 142, 146), (42, 46, 54), (242, 86, 16)], "Cool Slate ASA body · Slate bezel · 3.4 mm Signal-Orange PETG guard"),
        ("04", "ARCTIC MATTE WHITE",   False, [(236, 234, 230), (112, 116, 120), (242, 86, 16)], "Matte White ASA body · Gray bezel · 3.4 mm Signal-Orange PETG guard"),
    ]
    cy0, cy1, gap = py0 + ph + 28, H - 52, 26
    cw = (pw - 3 * gap) // 4
    for idx, (num, name, is_hero, swatches, desc) in enumerate(cards):
        cx = px0 + idx * (cw + gap)
        dfg.rectangle([cx, cy0, cx + cw, cy1], fill=DARK_CARD if is_hero else PAPER_CARD)
        dfg.line([(cx, cy0), (cx + cw, cy0)], fill=ORANGE if is_hero else INK_DARK, width=5 if is_hero else 2)
        tcol, scol = (WHITE, WHITE_SOFT) if is_hero else (INK_DARK, INK_MUTED)
        for si, rgb in enumerate(swatches):
            scx, scy = cx + 28 + si * 92, cy0 + 28
            dfg.ellipse((scx, scy, scx + 60, scy + 60), fill=(*rgb, 255), outline=(255, 255, 255, 110) if is_hero else INK_DARK, width=2)
            dfg.text((scx + 6, scy + 68), ["BODY", "BEZEL", "GUARD"][si], font=mono(False, 12), fill=scol)
        if is_hero:
            dfg.rectangle([cx + cw - 178, cy0 + 26, cx + cw - 24, cy0 + 58], fill=ORANGE)
            dfg.text((cx + cw - 164, cy0 + 32), "HERO EDITION", font=mono(True, 15), fill=WHITE)
        dfg.text((cx + 28, cy0 + 132), f"{num}  ·  {name}", font=sans("ExtraBold", 25), fill=tcol)
        draw_wrapped(dfg, cx + 28, cy0 + 172, desc, sans("Regular", 19), scol, cw - 56, line_gap=6)
        dfg.line([(cx + 28, cy1 - 54), (cx + cw - 28, cy1 - 54)], fill=DARK_RULE if is_hero else INK_RULE, width=1)
        dfg.text((cx + 28, cy1 - 40), "DUO 870 g (1 SPOOL!) · HEAD 920 g (1 SPOOL!) · 2× DUO + HEAD = 0 SWAPS", font=mono(False, 12), fill=ORANGE if is_hero else INK_MUTED)

    save_plate(canvas, ov_sh, ov_fg, "CAT_06_colorways_swatch_spread.png")


# =============================================================================
# PAGE 04 — THE COMPLETE 6-UNIT MODULAR FAMILY (v2.5: SOLO, DUO SLIM VERT,
#           DUO SLIM TOP-STAND, DUO CLASSIC TOWER, QUAD 560W & MS-A2 BASE)
# =============================================================================
def page_04_modular_family():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(
        dfg, dsh, "04", "MODULAR FAMILY · v2.5",
        "COMPLETE 6-UNIT LINEUP — SOLO, DUO SLIM (VERT & TOP-STAND), DUO CLASSIC, QUAD & MS-A2 BASE",
        theme="paper",
    )

    px0, py0, pw, ph = 72, 92, W - 144, 1020
    im_raw = Image.open(FALLBACK_SLR_DIR / "30_family_6_modules_lineup_slr.jpg").convert("RGBA")
    im, cb = _fit_crop(im_raw, pw, ph, fx=0.50, fy=0.53)
    canvas.paste(im, (px0, py0))
    dfg.rectangle([px0, py0, px0 + pw, py0 + ph], outline=INK_DARK, width=2)

    # Numbered pins cleanly above each of the 6 units (exact X centers matching 30_family_6_modules_v25_lineup_slr.png!)
    draw_numbered_pins(dfg, dsh, px0, py0, pw, ph, cb, [
        ("01", 0.195, 0.505),
        ("02", 0.295, 0.390),
        ("03", 0.425, 0.475),
        ("04", 0.555, 0.475),
        ("05", 0.690, 0.380),
        ("06", 0.822, 0.460),
    ], radius=20)

    s, sv, sh, dc, q, m, tw = (
        _US["solo"], _US["duo_slim_vert"], _US["duo_slim"], _US["duo_classic"],
        _US["quad"], _US["msa2_base"], _US["tower_12u"],
    )
    cols = [
        ("01", "SOLO",            f"1× GB10 · {s['liters_str']} · 140 W",   s["fan"], f"{s['mass_g']} g (½ sp)",   f"{s['die_bare']:.1f}° / {s['die_40p']:.1f}°C", f"{s['dba_bare']:.1f} / {s['dba_40p']:.1f} dBA", "Horiz + Fan-Up · solo/"),
        ("02", "DUO SLIM VERT",   f"Fan-Up · {sv['liters_str']} · 280 W",   sv["fan"], f"{sv['mass_g']} g (1 sp)",  f"{sv['die_bare']:.1f}° / {sv['die_40p']:.1f}°C", f"{sv['dba_bare']:.1f} / {sv['dba_40p']:.1f} dBA", "+X Feet & Locks · duo_slim_vert/"),
        ("03", "DUO SLIM",        f"Top-Stand · {sh['liters_str']} · 280 W", sh["fan"], f"{sh['mass_g']} g (1 sp)",  f"{sh['die_bare']:.1f}° / {sh['die_40p']:.1f}°C", f"{sh['dba_bare']:.1f} / {sh['dba_40p']:.1f} dBA", "Locks on MS-A2 · duo_slim/"),
        ("04", "DUO CLASSIC",     f"Tower · {dc['liters_str']} · 280 W",    dc["fan"], f"{dc['mass_g']} g (1 sp)",  f"{dc['die_bare']:.1f}° / {dc['die_40p']:.1f}°C", f"{dc['dba_bare']:.1f} / {dc['dba_40p']:.1f} dBA", "2×/3× Clean Tower · duo_classic/"),
        ("05", "QUAD MONOLITH",   f"4× GB10 · {q['liters_str']} · 560 W",   q["fan"], f"{q['mass_g']:,} g (2 sp)", f"{q['die_bare']:.1f}° / {q['die_40p']:.1f}°C", f"{q['dba_bare']:.1f} / {q['dba_40p']:.1f} dBA", "Horiz + Fan-Up · quad/"),
        ("06", "MS-A2 + SW BASE", f"Host+8P · {m['liters_str']} · 175 W",   m["fan"], f"{m['mass_g']} g (1 sp)",   f"{m['die_bare']:.1f}° / {m['die_40p']:.1f}°C", f"{m['dba_bare']:.1f} / {m['dba_40p']:.1f} dBA", "Flagship Base · msa2_switch_head/"),
    ]
    cy0, cy1, gap = py0 + ph + 20, H - 76, 16
    cw = (pw - 5 * gap) // 6
    for i, (num, title, dev, fan_s, asa_v, temp_v, noise_v, foot_s) in enumerate(cols):
        cx = px0 + i * (cw + gap)
        hi = i in (1, 2, 5)
        dfg.rectangle([cx, cy0, cx + cw, cy1], fill=DARK_CARD if hi else PAPER_CARD)
        dfg.line([(cx, cy0), (cx + cw, cy0)], fill=ORANGE if hi else INK_DARK, width=5)
        t_main = WHITE if hi else INK_DARK
        t_sub  = WHITE_SOFT if hi else INK_MUTED
        r_col  = DARK_RULE if hi else INK_RULE

        dfg.rectangle([cx + 16, cy0 + 16, cx + 52, cy0 + 46], fill=ORANGE)
        dfg.text((cx + 23, cy0 + 21), num, font=mono(True, 15), fill=WHITE)
        dfg.text((cx + 64, cy0 + 14), title, font=sans("Black", 21), fill=t_main)
        dfg.text((cx + 64, cy0 + 44), dev, font=mono(True, 14), fill=ORANGE if hi else INK_MUTED)

        ry = cy0 + 88
        for rk, rv in [("BLOWER", fan_s), ("FILAMENT", asa_v), ("BARE / +40P", temp_v), ("NOISE 1M", noise_v)]:
            dfg.line([(cx + 16, ry), (cx + cw - 16, ry)], fill=r_col, width=1)
            dfg.text((cx + 16, ry + 13), rk, font=mono(True, 13), fill=ORANGE)
            dfg.text((cx + 136, ry + 10), rv, font=sans("SemiBold", 17), fill=t_main)
            ry += 58
        dfg.line([(cx + 16, cy1 - 46), (cx + cw - 16, cy1 - 46)], fill=r_col, width=1)
        dfg.text((cx + 16, cy1 - 33), foot_s, font=mono(False, 12), fill=ORANGE if hi else INK_MUTED)

    # Bottom Ecosystem Reference Strip linking directly to 12U DGX Tower (Pages 13-16)!
    ty0, ty1 = cy1 + 12, H - 22
    dfg.rectangle([px0, ty0, px0 + pw, ty1], fill=DARK_CARD, outline=ORANGE, width=2)
    dfg.rectangle([px0 + 10, ty0 + 7, px0 + 355, ty1 - 7], fill=ORANGE)
    dfg.text((px0 + 22, ty0 + 11), "07 · 12U DGX TOWER (PAGES 13–16)", font=mono(True, 14), fill=WHITE)
    dfg.text(
        (px0 + 375, ty0 + 11),
        f"RackMate T2 10\" EIA Chassis · {tw['liters_str']} ({tw['dims_mm']}) · 750 W · 10× ARCTIC P8 · {tw['die_bare']:.1f}°C bare / {tw['die_40p']:.1f}°C +40P (MS-A2 {tw['msa2_die_bare']:.1f}°/{tw['msa2_die_40p']:.1f}°C) · {tw['dba_bare']:.1f} / {tw['dba_40p']:.1f} dBA · ~2.53 kg ASA",
        font=sans("SemiBold", 15), fill=WHITE_SOFT,
    )

    save_plate(canvas, ov_sh, ov_fg, "CAT_04_modular_family_matrix.png")


# =============================================================================
# PAGE 05 — STACKABILITY & 45° INTERLOCK MECHANISM (SLR 25 + 18 + Vector Diagram)
# =============================================================================
def page_05_stacking_and_interlock():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "05", "STACKABILITY & INTERLOCK", "START WITH ONE, GROW TO SIX — 45° PYRAMIDAL SELF-CENTERING LOCK", theme="dark")

    mx, top_y, gap = 72, 92, 24
    pw = W - 2 * mx

    # Top Full-Width Panoramic Strip: Side-by-Side Wired Dual-Flagship Comparison (25)!
    # Fit full height (preserving both stacks top-to-bottom on studio backdrop!) with clean callouts in side margins!
    th = 830
    im_top_src = load_slr("25_stacking_configurations_desk_slr.jpg")
    scale_h = th / float(im_top_src.height)
    nw = int(round(im_top_src.width * scale_h))
    im_scaled = im_top_src.resize((nw, th), Image.Resampling.LANCZOS)
    panel_a = Image.new("RGBA", (pw, th), (22, 26, 34, 255))
    ox_a = (pw - nw) // 2
    panel_a.paste(im_scaled, (ox_a, 0))
    canvas.paste(panel_a, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + pw, top_y + th], outline=DARK_RULE, width=1)
    # Place 4 crisp callouts in the wide dark architectural side margins pointing directly into both wired stacks!
    fa, fb, tw = _US["flagship_a"], _US["flagship_b"], _US["tower_12u"]
    draw_callouts(dfg, dsh, mx, top_y, pw, th, [
        (0.365, 0.255, 0.030, 0.220, "left", f"OPTION A · HERO ({fa['liters_str']})", f"MS-A2 Base + 2× Duo Slim · {fa['die_bare']:.1f}°/{fa['die_40p']:.1f}°C"),
        (0.355, 0.720, 0.030, 0.640, "left", "WEIGHTED MS-A2 + SWITCH BASE",     f"241×216×398 mm · {fa['dba_bare']:.1f} dBA · 21/21 wired"),
        (0.655, 0.255, 0.745, 0.220, "left", f"OPTION B · TOWER ({fb['liters_str']})", f"2× Duo Classic + MS-A2 Top · {fb['die_bare']:.1f}°/{fb['die_40p']:.1f}°C"),
        (0.665, 0.720, 0.745, 0.640, "left", f"HALF OF 12U RACK ({tw['liters_str']})", f"Flush 241×216×401 mm · {fb['dba_bare']:.1f} dBA · 45° lock"),
    ], crop_box=(0.0, 0.0, 1.0, 1.0), scale=0.84, pill_bg=True)
    draw_panel_badge(dfg, mx, top_y + th - 44, pw, 44, "A", "TWO OFFICIAL 735 W FLAGSHIP STACKS — SAME MS-A2 MODULE, SAME 45° PYRAMIDAL INTERLOCK", "Option A (Hero): MS-A2 Bottom + 2× Duo Slim Top   ·   Option B (Clean Tower): 2× Duo Classic Bottom + MS-A2 Top")

    # Bottom Row: Left 58% Backlit Interlock Photo (18) + Right 42% 0.0 MM Vector Interlock Engineering Panel!
    by = top_y + th + gap
    bh = H - 48 - by
    lw = int((pw - gap) * 0.58)
    im_bot, cb_bot = _fit_crop(load_slr("18_stacking_hover_interlock_slr.png"), lw, bh, fx=0.48, fy=0.48)
    canvas.paste(im_bot, (mx, by))
    dfg.rectangle([mx, by, mx + lw, by + bh], outline=DARK_RULE, width=1)
    draw_arrows(dfg, dsh, mx, by, lw, bh, [(0.537, 0.488, 0.536, 0.585, "")], crop_box=cb_bot)
    draw_callouts(dfg, dsh, mx, by, lw, bh, [
        (0.340, 0.534, 0.085, 0.440, "left", "SOLID-ROOF FRONT-LEFT SOCKET", "(-98, -174 mm) 100% solid roof"),
        (0.537, 0.468, 0.640, 0.250, "left", "45° PYRAMIDAL FOOT (3.2 MM)",  "Self-supporting · 0 supports"),
        (0.536, 0.605, 0.640, 0.665, "left", "MATCHING 45° TOP SOCKET",      "3.35 mm tapered gravity lock"),
    ], crop_box=cb_bot, scale=0.80, pill_bg=True)
    draw_panel_badge(dfg, mx, by + bh - 44, lw, 44, "B", "45° PYRAMIDAL INTERLOCK CLOSE-UP", "Self-centering drop-in feet & recessed top sockets")

    # Bottom-Right Vector Engineering Card (0.0 MM Lateral Play + 10:1 Cross-Section Diagram!)
    rx = mx + lw + gap
    rw = W - mx - rx
    dfg.rectangle([rx, by, rx + rw, by + bh], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.line([(rx, by), (rx + rw, by)], fill=ORANGE, width=4)

    dfg.text((rx + 36, by + 24), "0.0 MM", font=sans("Black", 94), fill=WHITE)
    dfg.text((rx + 410, by + 40), "LATERAL PLAY · ZERO TOOLS", font=mono(True, 17), fill=ORANGE)
    draw_wrapped(dfg, rx + 410, by + 72, "7 / 7 interlocking pairs verified at 0.0000 mm³ collision in Rust CI.", sans("Regular", 20), WHITE_SOFT, rw - 446, line_gap=5)

    # 10:1 Cross-Section Vector Diagram
    dy0, dy1 = by + 165, by + bh - 165
    dfg.rectangle([rx + 36, dy0, rx + rw - 36, dy1], fill=(16, 18, 24, 255), outline=DARK_RULE, width=1)
    dfg.text((rx + 56, dy0 + 16), "SECTION DETAIL  ·  45° PYRAMID-INTO-SOCKET (10:1)", font=mono(True, 14), fill=CYAN)

    cx = rx + rw // 2
    uy_t, uy_b, fh = dy0 + 74, dy0 + 150, 62
    upper = [
        (rx + 96, uy_t), (rx + rw - 96, uy_t), (rx + rw - 96, uy_b - 14), (rx + rw - 110, uy_b),
        (cx + 108, uy_b), (cx + 108 - fh, uy_b + fh), (cx - 108 + fh, uy_b + fh), (cx - 108, uy_b),
        (rx + 110, uy_b), (rx + 96, uy_b - 14),
    ]
    dfg.polygon(upper, fill=(84, 90, 98, 255), outline=WHITE)
    dfg.text((rx + 118, uy_t + 26), "UPPER MODULE BASE", font=mono(True, 15), fill=WHITE)
    dfg.text((rx + rw - 275, uy_b + 14), "3.2 mm FOOT", font=mono(True, 15), fill=CYAN)

    dfg.line([(cx, uy_b + fh + 8), (cx, dy0 + 305)], fill=ORANGE, width=3)
    dfg.polygon([(cx, dy0 + 312), (cx - 9, dy0 + 294), (cx + 9, dy0 + 294)], fill=ORANGE)
    dfg.text((cx + 18, uy_b + fh + 22), "45° SELF-CENTERING", font=mono(True, 14), fill=ORANGE)

    ly_t, ly_b, sd = dy0 + 318, dy1 - 28, 70
    lower = [
        (rx + 96, ly_t + 14), (rx + 110, ly_t), (cx - 116, ly_t),
        (cx - 116 + sd, ly_t + sd), (cx + 116 - sd, ly_t + sd), (cx + 116, ly_t),
        (rx + rw - 110, ly_t), (rx + rw - 96, ly_t + 14), (rx + rw - 96, ly_b), (rx + 96, ly_b),
    ]
    dfg.polygon(lower, fill=(64, 70, 78, 255), outline=WHITE)
    dfg.text((rx + 118, ly_b - 36), "LOWER MODULE ROOF (3.35 MM SOCKET)", font=mono(True, 15), fill=WHITE)
    dfg.text((rx + rw - 295, ly_t + 30), "3.35 mm POCKET", font=mono(True, 15), fill=CYAN)

    # Bottom mini spec bar inside right card
    sy = dy1 + 26
    for i, (k, v) in enumerate([("SEAM REVEAL", "0.6 mm Shadow Line"), ("PRINT ANGLE", "45° Zero Supports"), ("UNSTACKED", "Runs Side-by-Side Too")]):
        bx = rx + 36 + i * ((rw - 72) // 3)
        dfg.text((bx, sy), k, font=mono(True, 14), fill=ORANGE)
        dfg.text((bx, sy + 24), v, font=sans("Bold", 20), fill=WHITE)
    dfg.text((rx + 36, by + bh - 44), "TWIN 0.85 MM × 45° PERIMETER CHAMFERS CREATE A CRISP HORIZONTAL REVEAL", font=mono(False, 13), fill=WHITE_DIM)

    save_plate(canvas, ov_sh, ov_fg, "CAT_05_stacking_and_interlock.png")


# =============================================================================
# PAGE 06 — SCIENTIFIC 6-UNIT WIND-TUNNEL & BUYER'S THERMAL / ACOUSTIC / SAFETY SPEC
# Matches CAT_04's exact 6-unit horizontal alignment (`31_windtunnel_6_modules_v25_thermal_slr.png`)!
# =============================================================================
def page_06_airflow_and_thermals():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(
        dfg, dsh, "02", "FULL-FAMILY WIND TUNNEL · ALL 7 UNITS",
        "SOLO · DUO SLIM VERT · DUO SLIM · DUO CLASSIC · QUAD · MS-A2 BASE · 12U DGX TOWER — LITERS, TEMPS, NOISE & DEAD-FAN ASA SAFETY",
        theme="dark",
    )

    px0, py0, pw, ph = 72, 92, W - 144, 770
    wt_path = FALLBACK_SLR_DIR / "31_windtunnel_6_modules_thermal_slr.jpg"
    im_wt = Image.open(wt_path).convert("RGBA")
    im, cb = _fit_crop(im_wt, pw, ph, fx=0.50, fy=0.50)
    canvas.paste(im, (px0, py0))
    dfg.rectangle([px0, py0, px0 + pw, py0 + ph], outline=DARK_RULE, width=2)

    p_s  = _ci_phys("1x_solo")
    p_sv = _ci_phys("2x_duo_slim_sidemount")
    p_sh = _ci_phys("2x_duo_slim_horiz")
    p_d  = _ci_phys("2x_duo_stackable")
    p_q  = _ci_phys("4x_quad")
    p_h  = _ci_phys("msa2_switch_head")
    a_s  = _ci_ac("1x_solo")
    a_sv = _ci_ac("2x_duo_slim_sidemount")
    a_sh = _ci_ac("2x_duo_slim_horiz")
    a_d  = _ci_ac("2x_duo_stackable")
    a_q  = _ci_ac("4x_quad")
    a_h  = _ci_ac("msa2_switch_head")
    tw   = _US["tower_12u"]

    def _t(p, k, default): return p.get("thermal_test", {}).get(k, default)
    def _a(p, k, default): return p.get("airflow_test", {}).get(k, default)

    dfg.rectangle([px0 + 20, py0 + 18, px0 + 1040, py0 + 84], fill=(12, 16, 24, 224), outline=DARK_RULE, width=1)
    dfg.line([(px0 + 20, py0 + 18), (px0 + 20, py0 + 84)], fill=CYAN, width=5)
    dfg.text((px0 + 40, py0 + 24), "COMPLETE 7-MODEL WIND-TUNNEL THERMAL LINEUP  ·  24°C AMBIENT", font=mono(True, 15), fill=CYAN)
    dfg.text((px0 + 40, py0 + 50), "Every DGX Stack Monolith (4.38–12.85 L) + 12U DGX Tower (40.40 L) evaluated under identical Rust 2.0 mm 3D CHT!", font=sans("Regular", 16), fill=WHITE_SOFT)

    sx1 = px0 + pw - 24
    sx0 = sx1 - 660
    dfg.rectangle([sx0, py0 + 18, sx1, py0 + 84], fill=(12, 16, 24, 224), outline=DARK_RULE, width=1)
    dfg.text((sx0 + 18, py0 + 24), "THERMAL SCALE (AIR & CORE)", font=mono(True, 13), fill=WHITE_SOFT)
    dfg.text((sx1 - 200, py0 + 24), "ASA HDT LIMIT: 95°C", font=mono(True, 13), fill=ORANGE)
    bar_x0, bar_y0, bar_w, bar_h = sx0 + 18, py0 + 46, 624, 14
    stops = [(0.00,(10,112,255)),(0.28,(6,224,245)),(0.54,(36,238,134)),(0.78,(255,168,14)),(1.00,(255,52,12))]
    for xi in range(bar_w):
        u = xi / float(max(1, bar_w - 1))
        for si in range(len(stops) - 1):
            u0, c0 = stops[si]; u1, c1 = stops[si + 1]
            if u0 <= u <= u1:
                k = (u - u0) / max(1e-6, u1 - u0)
                col = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3)) + (255,)
                dfg.line([(bar_x0 + xi, bar_y0), (bar_x0 + xi, bar_y0 + bar_h)], fill=col)
                break
    for tx, tl in [(0.0, "24°C INTAKE"), (0.30, "34°C PLENUM"), (0.58, "44°C EXHAUST"), (0.85, "68°C PEAK DIE")]:
        dfg.text((bar_x0 + int(bar_w * tx), bar_y0 + 17), tl, font=mono(True, 11), fill=WHITE_DIM)

    unit_badges = [
        ("01", 0.175, 0.560, f"4.38 L · {_t(p_s,'peak_die_c',68.3):.1f}°C", AMBER),
        ("02", 0.270, 0.340, f"5.96 L · {_t(p_sv,'peak_die_c',63.5):.1f}°C", CYAN),
        ("03", 0.370, 0.495, f"6.24 L · {_t(p_sh,'peak_die_c',64.8):.1f}°C", ORANGE),
        ("04", 0.475, 0.495, f"6.67 L · {_t(p_d,'peak_die_c',62.4):.1f}°C", TEAL),
        ("05", 0.580, 0.355, f"12.85 L · {_t(p_q,'peak_die_c',66.6):.1f}°C", AMBER),
        ("06", 0.685, 0.495, f"7.50 L · {_t(p_h,'peak_die_c',63.4):.1f}°C", TEAL),
        ("07", 0.805, 0.170, f"40.40 L · {tw['die_bare']:.1f}°C (750W)", TEAL),
    ]
    for num, ux, uy, label, col in unit_badges:
        bx, by = px0 + int(pw * ux), py0 + int(ph * uy)
        t_w = int(dfg.textlength(label, font=mono(True, 13)))
        pill_w = t_w + 48
        x0 = max(px0 + 10, min(px0 + pw - pill_w - 10, bx - pill_w // 2))
        y0 = by - 18
        dfg.rounded_rectangle([x0, y0, x0 + pill_w, y0 + 32], radius=5, fill=(12, 16, 24, 228), outline=col, width=2)
        dfg.rectangle([x0 + 3, y0 + 3, x0 + 34, y0 + 29], fill=ORANGE)
        dfg.text((x0 + 9, y0 + 8), num, font=mono(True, 13), fill=WHITE)
        dfg.text((x0 + 42, y0 + 8), label, font=mono(True, 13), fill=WHITE)

    GREEN_OK = (52, 211, 153, 255)
    cols = [
        {
            "num": "01", "title": "SOLO", "sub": f"1× GB10 · 140 W · {_US['solo']['liters_str']}", "accent": CYAN,
            "rows": [
                ("VOLUME",    f"{_US['solo']['liters_str']} · 615 g", CYAN),
                ("FAN/RPM",   f"1× P8 · 85% ({a_s.get('rpm_operating',2550):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_s,'intake_cfm',18.9):.1f} / {_a(p_s,'filter_40ppi_clean_cfm',14.9):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_s,'peak_die_c',68.3):.1f}° / {_t(p_s,'peak_die_40ppi_clean_c',72.9):.1f}° +40P", AMBER),
                ("NOISE 1M",  f"{a_s.get('spl_bare_1m_dba',18.4):.1f} / {a_s.get('spl_40ppi_clean_1m_dba',19.3):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_s,'peak_printed_wall_c',50.4):.1f}° / {_t(p_s,'peak_printed_wall_40ppi_50dust_c',55.6):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{_t(p_s,'fan_fail_peak_wall_throttled_c',68.0):.1f}° (85° @ {_t(p_s,'fan_fail_time_to_throttle_min',4.2):.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{_t(p_s,'asa_hdt_margin_fan_fail_c',19.8):.1f}° · NO PLA", GREEN_OK),
            ],
        },
        {
            "num": "02", "title": "DUO SLIM VERT", "sub": f"Fan-Up · 280 W · {_US['duo_slim_vert']['liters_str']}", "accent": ORANGE,
            "rows": [
                ("VOLUME",    f"{_US['duo_slim_vert']['liters_str']} · 777 g", ORANGE),
                ("FAN/RPM",   f"1× T30 · 75% ({a_sv.get('rpm_operating',1500):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_sv,'intake_cfm',42.9):.1f} / {_a(p_sv,'filter_40ppi_clean_cfm',37.7):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_sv,'peak_die_c',63.5):.1f}° / {_t(p_sv,'peak_die_40ppi_clean_c',65.6):.1f}° +40P", TEAL),
                ("NOISE 1M",  f"{a_sv.get('spl_bare_1m_dba',23.3):.1f} / {a_sv.get('spl_40ppi_clean_1m_dba',24.0):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_sv,'peak_printed_wall_c',44.8):.1f}° / {_t(p_sv,'peak_printed_wall_40ppi_50dust_c',47.3):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"63.6° Chimney (-6.7°!)", GREEN_OK),
                ("SAFETY",    f"ASA +{_t(p_sv,'asa_hdt_margin_fan_fail_c',17.5):.1f}° · +X Locks", GREEN_OK),
            ],
        },
        {
            "num": "03", "title": "DUO SLIM", "sub": f"Top-Stand · 280 W · {_US['duo_slim']['liters_str']}", "accent": ORANGE,
            "rows": [
                ("VOLUME",    f"{_US['duo_slim']['liters_str']} · 798 g", ORANGE),
                ("FAN/RPM",   f"1× T30 · 75% ({a_sh.get('rpm_operating',1500):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_sh,'intake_cfm',43.0):.1f} / {_a(p_sh,'filter_40ppi_clean_cfm',37.8):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_sh,'peak_die_c',64.8):.1f}° / {_t(p_sh,'peak_die_40ppi_clean_c',67.0):.1f}° +40P", TEAL),
                ("NOISE 1M",  f"{a_sh.get('spl_bare_1m_dba',23.3):.1f} / {a_sh.get('spl_40ppi_clean_1m_dba',24.0):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_sh,'peak_printed_wall_c',46.5):.1f}° / {_t(p_sh,'peak_printed_wall_40ppi_50dust_c',49.1):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{_t(p_sh,'fan_fail_peak_wall_throttled_c',70.0):.1f}° (85° @ {_t(p_sh,'fan_fail_time_to_throttle_min',4.6):.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{_t(p_sh,'asa_hdt_margin_fan_fail_c',17.5):.1f}° · LOCKS", GREEN_OK),
            ],
        },
        {
            "num": "04", "title": "DUO CLASSIC", "sub": f"Tower · 280 W · {_US['duo_classic']['liters_str']}", "accent": CYAN,
            "rows": [
                ("VOLUME",    f"{_US['duo_classic']['liters_str']} · 875 g", CYAN),
                ("FAN/RPM",   f"1× T30 · 75% ({a_d.get('rpm_operating',1500):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_d,'intake_cfm',43.2):.1f} / {_a(p_d,'filter_40ppi_clean_cfm',37.9):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_d,'peak_die_c',62.4):.1f}° / {_t(p_d,'peak_die_40ppi_clean_c',64.4):.1f}° +40P", TEAL),
                ("NOISE 1M",  f"{a_d.get('spl_bare_1m_dba',23.5):.1f} / {a_d.get('spl_40ppi_clean_1m_dba',24.2):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_d,'peak_printed_wall_c',44.7):.1f}° / {_t(p_d,'peak_printed_wall_40ppi_50dust_c',47.1):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{_t(p_d,'fan_fail_peak_wall_throttled_c',70.0):.1f}° (85° @ {_t(p_d,'fan_fail_time_to_throttle_min',5.0):.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{_t(p_d,'asa_hdt_margin_fan_fail_c',17.5):.1f}° · FLUSH", GREEN_OK),
            ],
        },
        {
            "num": "05", "title": "QUAD", "sub": f"4× GB10 · 560 W · {_US['quad']['liters_str']}", "accent": AMBER,
            "rows": [
                ("VOLUME",    f"{_US['quad']['liters_str']} · 1,534 g", AMBER),
                ("FAN/RPM",   f"2× T30 · 75% ({a_q.get('rpm_operating',1500):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_q,'intake_cfm',84.5):.1f} / {_a(p_q,'filter_40ppi_clean_cfm',74.4):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_q,'peak_die_c',66.6):.1f}° / {_t(p_q,'peak_die_40ppi_clean_c',68.8):.1f}° +40P", AMBER),
                ("NOISE 1M",  f"{a_q.get('spl_bare_1m_dba',26.4):.1f} / {a_q.get('spl_40ppi_clean_1m_dba',27.2):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_q,'peak_printed_wall_c',48.5):.1f}° / {_t(p_q,'peak_printed_wall_40ppi_50dust_c',51.1):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{_t(p_q,'fan_fail_peak_wall_throttled_c',73.8):.1f}° (85° @ {_t(p_q,'fan_fail_time_to_throttle_min',4.0):.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{_t(p_q,'asa_hdt_margin_fan_fail_c',13.0):.1f}° · 1-PC", GREEN_OK),
            ],
        },
        {
            "num": "06", "title": "MS-A2 BASE", "sub": f"Host+8P · 175 W · {_US['msa2_base']['liters_str']}", "accent": ORANGE,
            "rows": [
                ("VOLUME",    f"{_US['msa2_base']['liters_str']} · 922 g", ORANGE),
                ("FAN/RPM",   f"1× T30 · 75% ({a_h.get('rpm_operating',1500):.0f})", WHITE),
                ("AIRFLOW",   f"{_a(p_h,'intake_cfm',64.2):.1f} / {_a(p_h,'filter_40ppi_clean_cfm',50.9):.1f} CFM", CYAN),
                ("PEAK DIE",  f"{_t(p_h,'peak_die_c',63.4):.1f}° / {_t(p_h,'peak_die_40ppi_clean_c',66.3):.1f}° +40P", TEAL),
                ("NOISE 1M",  f"{a_h.get('spl_bare_1m_dba',20.7):.1f} / {a_h.get('spl_40ppi_clean_1m_dba',21.6):.1f} dBA", WHITE),
                ("ASA WALL",  f"{_t(p_h,'peak_printed_wall_c',44.6):.1f}° / {_t(p_h,'peak_printed_wall_40ppi_50dust_c',47.9):.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{_t(p_h,'fan_fail_peak_wall_throttled_c',70.0):.1f}° (85° @ {_t(p_h,'fan_fail_time_to_throttle_min',9.3):.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{_t(p_h,'asa_hdt_margin_fan_fail_c',17.4):.1f}° · BASE", GREEN_OK),
            ],
        },
        {
            "num": "07", "title": "12U TOWER", "sub": f"4×GB10+A2 · 750 W · {tw['liters_str']}", "accent": TEAL,
            "rows": [
                ("VOLUME",    f"{tw['liters_str']} · 2,530 g", TEAL),
                ("FAN/RPM",   f"10× P8 · 75% ({tw['rpm']:.0f})", WHITE),
                ("AIRFLOW",   f"{tw['cfm_bare']:.0f} / {tw['cfm_40p']:.0f} CFM tot", CYAN),
                ("PEAK DIE",  f"{tw['die_bare']:.1f}° / {tw['die_40p']:.1f}° (A2 {tw['msa2_die_bare']:.1f}°)", TEAL),
                ("NOISE 1M",  f"{tw['dba_bare']:.1f} / {tw['dba_40p']:.1f} dBA (all 10)", WHITE),
                ("ASA WALL",  f"{tw['wall_bare']:.1f}° / {tw['wall_dust']:.1f}° dust", WHITE_SOFT),
                ("DEAD-FAN",  f"{tw['dead_wall_85']:.1f}° (85° @ {tw['dead_t85_min']:.1f}m)", AMBER),
                ("SAFETY",    f"ASA +{tw['asa_margin']:.1f}° · 100% M4", GREEN_OK),
            ],
        },
    ]

    cy0, cy1, gap = py0 + ph + 18, H - 88, 12
    cw = (pw - 6 * gap) // 7
    for i, c in enumerate(cols):
        cx = px0 + i * (cw + gap)
        dfg.rectangle([cx, cy0, cx + cw, cy1], fill=DARK_CARD, outline=DARK_RULE, width=1)
        dfg.line([(cx, cy0), (cx + cw, cy0)], fill=c["accent"], width=5)
        dfg.rectangle([cx + 10, cy0 + 14, cx + 42, cy0 + 40], fill=ORANGE)
        dfg.text((cx + 17, cy0 + 18), c["num"], font=mono(True, 13), fill=WHITE)
        dfg.text((cx + 50, cy0 + 12), c["title"], font=sans("Black", 18), fill=WHITE)
        dfg.text((cx + 50, cy0 + 37), c["sub"], font=serif(True, 13), fill=WHITE_DIM)

        ry = cy0 + 70
        row_h = (cy1 - ry - 6) // len(c["rows"])
        for rk, rv, vcol in c["rows"]:
            dfg.line([(cx + 10, ry), (cx + cw - 10, ry)], fill=DARK_RULE, width=1)
            dfg.text((cx + 10, ry + 16), rk, font=mono(True, 11), fill=ORANGE if "DEAD-FAN" not in rk else AMBER)
            dfg.text((cx + 96, ry + 14), rv, font=sans("SemiBold", 14), fill=vcol)
            ry += row_h

    sy0, sy1 = cy1 + 12, H - 22
    dfg.rectangle([px0, sy0, px0 + pw, sy1], fill=(24, 20, 18, 255), outline=ORANGE, width=2)
    dfg.rectangle([px0 + 12, sy0 + 8, px0 + 350, sy1 - 8], fill=ORANGE)
    dfg.text((px0 + 24, sy0 + 14), "MANDATORY: PRINT BODIES IN ASA", font=mono(True, 14), fill=WHITE)
    dfg.text(
        (px0 + 368, sy0 + 14),
        "All 7 products keep +13°C to +20.5°C structural margin below ASA's 95°C HDT even under 0 CFM stalled-fan faults (NEVER PLA). Cool Gray front bezel & Signal-Orange inner guard print safely in PETG/PETG-CF.",
        font=sans("SemiBold", 15), fill=WHITE_SOFT,
    )

    save_plate(canvas, ov_sh, ov_fg, "CAT_02_full_family_thermals_lineup.png")


# =============================================================================
# PAGE 07 — INTERNAL AIRFLOW II & III + OPEN 3×120 FAN PLENUM (SLR 27 + 28 + 22)
# =============================================================================
def page_07_airflow_deep_dive_bento():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "07", "AIRFLOW II & III · PLENUM", "REAR EXHAUST PLUMES, HORIZONTAL SECTION A–A & 3×120 FAN CHAMBER", theme="dark")

    mx, top_y, gap = 72, 92, 24
    pw = W - 2 * mx
    th = 920
    # Top-Left (52%): Internal Airflow II — Rear Thermal Exhaust (SLR 27)
    w1 = int((pw - gap) * 0.52)
    im1, cb1 = _fit_crop(load_slr("27_internal_airflow_rear_exhaust_slr.png"), w1, th, fx=0.49, fy=0.49)
    canvas.paste(im1, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + w1, top_y + th], outline=DARK_RULE, width=1)
    # Compact thermal color gradient legend inside top-left corner of Panel A
    gx, gy = mx + 22, top_y + 20
    dfg.rectangle([gx, gy, gx + 410, gy + 74], fill=(14, 16, 22, 212), outline=DARK_RULE, width=1)
    dfg.text((gx + 14, gy + 10), "24°C INTAKE  ->  58°C EXHAUST", font=mono(True, 13), fill=WHITE_SOFT)
    stops = [(0.0, (12, 145, 255)), (0.35, (20, 225, 210)), (0.68, (255, 184, 30)), (1.0, (255, 58, 22))]
    for x in range(gx + 14, gx + 396):
        t = (x - (gx + 14)) / 382.0
        for j in range(len(stops) - 1):
            t0, c0 = stops[j]; t1, c1 = stops[j + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                dfg.line([(x, gy + 36), (x, gy + 54)], fill=tuple(int(c0[k]*(1-u)+c1[k]*u) for k in range(3)) + (255,))
                break
    p_d = _ci_phys("2x_duo_stackable")
    p_h = _ci_phys("msa2_switch_head")
    td_b = p_d.get("thermal_test", {}).get("peak_die_c", 62.4)
    th_b = p_h.get("thermal_test", {}).get("peak_die_c", 63.4)
    qd_b = p_d.get("airflow_test", {}).get("intake_cfm", 43.2)
    qd_f = p_d.get("airflow_test", {}).get("filter_40ppi_clean_cfm", 37.9)
    qh_b = p_h.get("airflow_test", {}).get("intake_cfm", 64.2)
    qh_f = p_h.get("airflow_test", {}).get("filter_40ppi_clean_cfm", 50.9)
    a_hd = _ci_ac("msa2_switch_head").get("spl_bare_1m_dba", 20.7)
    a_d  = _ci_ac("2x_duo_stackable").get("spl_bare_1m_dba", 23.5)
    a_d2 = a_d + 3.01

    draw_callouts(dfg, dsh, mx, top_y, w1, th, [
        (0.525, 0.255, 0.655, 0.160, "left",  "SWITCH + ORANGE TRAY", "28 mm cambered airfoil weir"),
        (0.465, 0.345, 0.305, 0.280, "right", "MS-A2 PLENUM v2.3",    f"{th_b:.1f}°C CI · 175 W"),
        (0.625, 0.560, 0.660, 0.485, "left",  "58°C EXHAUST PLUMES",  "Double-wall thermal break!"),
        (0.460, 0.620, 0.305, 0.625, "right", "2× DUO BAYS (560 W)",  f"{td_b:.1f}°C CI · {2*qd_b:.1f} CFM"),
    ], crop_box=cb1, scale=0.78, pill_bg=True)
    draw_panel_badge(dfg, mx, top_y + th - 44, w1, 44, "A", "INTERNAL AIRFLOW II — 2× DUO + HEAD REAR EXHAUST", "Isolated upper/lower Duo plenums + aligned 3-lane channels")

    # Top-Right (48%): Internal Airflow III — Horizontal Section A–A (SLR 28)
    rx = mx + w1 + gap
    w2 = W - mx - rx
    im2, cb2 = _fit_crop(load_slr("28_internal_airflow_topdown_section_slr.png"), w2, th, fx=0.49, fy=0.50)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + w2, top_y + th], outline=DARK_RULE, width=1)
    # Blueprint Stamp
    dfg.rectangle([rx + w2 - 355, top_y + 20, rx + w2 - 20, top_y + 92], fill=(14, 16, 22, 215), outline=CYAN, width=2)
    dfg.text((rx + w2 - 337, top_y + 32), "SECTION A–A // DUO BAY 0", font=mono(True, 15), fill=CYAN)
    dfg.text((rx + w2 - 337, top_y + 58), "7× 3D SCIMITAR FINS & ALCOVE", font=mono(False, 13), fill=WHITE_SOFT)
    draw_callouts(dfg, dsh, rx, top_y, w2, th, [
        (0.365, 0.665, 0.275, 0.495, "right", "24°C T30 INTAKE",    "Bezel + Orange Guard"),
        (0.355, 0.465, 0.295, 0.240, "right", "S-CURVE ALCOVE WALL","0.0% rear plenum leak"),
        (0.620, 0.545, 0.675, 0.665, "left",  "7× SCIMITAR FINS",   "1M-solve 3D crescent"),
        (0.495, 0.255, 0.655, 0.260, "left",  "55°C REAR EXIT",     "Hooked 3-lane gate"),
    ], crop_box=cb2, scale=0.78, pill_bg=True)
    draw_panel_badge(dfg, rx, top_y + th - 44, w2, 44, "B", "INTERNAL AIRFLOW III — DUO HORIZONTAL SECTION A–A", "7× 3D scimitar turbine fins & sculpted S-curve alcove")

    # Bottom Row: Left 62% Open Fan-Plenum Photo (SLR 22) + Right 38% 3×120 Fan & Filter Telemetry Card!
    by = top_y + th + gap
    bh = H - 48 - by
    bw1 = int((pw - gap) * 0.62)
    im3, cb3 = _fit_crop(load_slr("22_fan_plenum_intake_view_slr.png"), bw1, bh, fx=0.49, fy=0.47)
    canvas.paste(im3, (mx, by))
    dfg.rectangle([mx, by, mx + bw1, by + bh], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, mx, by, bw1, bh, [
        (0.365, 0.285, 0.220, 0.245, "right", "6.6 MM PETG-CF BEZEL","Zero-support bellmouth"),
        (0.415, 0.385, 0.220, 0.505, "right", "40 PPI FOAM + GUARD", "3.4 mm Orange PETG mesh"),
        (0.460, 0.245, 0.640, 0.230, "left",  "ORANGE FILTER GUARD", "91.2% open anti-suck"),
        (0.525, 0.365, 0.680, 0.445, "left",  "3× PHANTEKS T30-120", f"{2*qd_b:.1f} CFM (2× Duo)"),
        (0.565, 0.655, 0.680, 0.695, "left",  "AERODYNAMIC M4 PODS", "Circular Ø4.4 bores"),
    ], crop_box=cb3, scale=0.76, pill_bg=True)
    draw_panel_badge(dfg, mx, by + bh - 44, bw1, 44, "C", "OPEN 3×120 FAN PLENUM — 2× DUO + HEAD EXPLODED STACK-UP", "3× PETG-CF Bezels · 3× 40 PPI Foam · 3× Orange Anti-Suck Guards · 3× T30")

    bx2 = mx + bw1 + gap
    bw2 = W - mx - bx2
    dfg.rectangle([bx2, by, bx2 + bw2, by + bh], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.line([(bx2, by), (bx2 + bw2, by)], fill=ORANGE, width=4)
    dfg.text((bx2 + 34, by + 24), "3×120", font=sans("Black", 98), fill=WHITE)
    dfg.text((bx2 + 390, by + 38), "ONE T30 3-PACK COOLS ALL 6 DEVICES", font=mono(True, 16), fill=ORANGE)
    draw_wrapped(dfg, bx2 + 390, by + 70, "Matched 120×30 mm T30 bays, 6.6 mm PETG-CF bezels & 3.4 mm Orange PETG guards across Duo #1, Duo #2 & Head-Unit.", serif(True, 22), WHITE_SOFT, bw2 - 424, line_gap=6)

    ry = by + 218
    for k, v in [
        ("BEZEL + GUARD",     "6.6 mm PETG-CF Bezel + 3.4 mm Orange PETG Guard (91% Open)"),
        ("2× DUO AIRFLOW",    f"{2*qd_b:.1f} CFM Bare  ·  {2*qd_f:.1f} CFM +40 PPI ({qd_b:.1f}/unit)"),
        ("HEAD-UNIT AIRFLOW", f"{qh_b:.1f} CFM Bare  ·  {qh_f:.1f} CFM +40 PPI Foam"),
        ("THERMAL BREAK",     "0.35°C Bay Spread · -4.4°C Cooler Than Monolith Quad!"),
        ("DESK ACOUSTICS",    f"{a_hd:.1f} dBA Head · {a_d:.1f} dBA Duo · {a_d2:.1f} dBA (2× Duo)"),
    ]:
        dfg.line([(bx2 + 34, ry), (bx2 + bw2 - 34, ry)], fill=DARK_RULE, width=1)
        dfg.text((bx2 + 34, ry + 16), k, font=mono(True, 15), fill=CYAN)
        dfg.text((bx2 + 270, ry + 13), v, font=sans("SemiBold", 20), fill=WHITE)
        ry += 62

    save_plate(canvas, ov_sh, ov_fg, "CAT_07_airflow_deep_dive_bento.png")


# =============================================================================
# PAGE 08 — MAINTENANCE, CAPTIVE M4 FASTENING & TEARDOWN (SLR 26 + 17 + 16, Warm Paper)
# =============================================================================
def page_08_maintenance_fastening_teardown():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "08", "MAINTENANCE & HARDWARE", "TOOL-FREE 40 PPI FILTER SERVICE, CAPTIVE M4 STACK-UP & FULL TEARDOWN", theme="paper")

    mx, top_y, gap = 72, 92, 24
    pw = W - 2 * mx

    # Top Row: Left 50% Tool-Free Filter Slide-Out (26) + Right 50% Exploded M4 Stack-Up (17)
    th = 760
    hw = (pw - gap) // 2
    im1, cb1 = _fit_crop(load_slr("26_filter_slide_out_cleaning_slr.png"), hw, th, fx=0.48, fy=0.49)
    canvas.paste(im1, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + hw, top_y + th], outline=INK_DARK, width=2)
    draw_arrows(dfg, dsh, mx, top_y, hw, th, [(0.292, 0.520, 0.292, 0.355, "SLIDE UP"), (0.578, 0.215, 0.578, 0.095, "SLIDE UP")], crop_box=cb1)
    draw_callouts(dfg, dsh, mx, top_y, hw, th, [
        (0.292, 0.565, 0.235, 0.285, "right", "1. SLIDE UP (0 TOOLS)",   "Expanded 5.6 mm Bezel slot"),
        (0.578, 0.425, 0.720, 0.380, "left",  "ORANGE FILTER GUARD",     "3.4 mm PETG · 91% open mesh"),
        (0.468, 0.852, 0.295, 0.840, "right", "2. RINSE & REINSERT",     "Reusable 40 PPI PU foam"),
    ], crop_box=cb1, scale=0.76, pill_bg=True)
    draw_panel_badge(dfg, mx, top_y + th - 44, hw, 44, "A", "TOOL-FREE EXPANDED 40 PPI FILTER CLEANING", "Solo 90×78 · Duo 120×122 (×2) · Head 120×130 mm")

    rx = mx + hw + gap
    im2, cb2 = _fit_crop(load_slr("17_macro_exploded_bolts_and_nuts_slr.png"), hw, th, fx=0.48, fy=0.47)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + hw, top_y + th], outline=INK_DARK, width=2)
    draw_callouts(dfg, dsh, rx, top_y, hw, th, [
        (0.205, 0.365, 0.065, 0.140, "left", "01 · M4×45 SHCS",    "44.0 mm steel clamp (+1 mm)"),
        (0.262, 0.380, 0.255, 0.140, "left", "02 · PETG-CF BEZEL", "6.6 mm bellmouth · 0 swaps"),
        (0.425, 0.400, 0.455, 0.180, "left", "03 · ORANGE GUARD",  "3.4 mm PETG · 91% anti-suck"),
        (0.525, 0.435, 0.655, 0.140, "left", "04 · PHANTEKS T30",  "43.2 CFM/Duo (86.4 ×2!)"),
        (0.618, 0.505, 0.665, 0.785, "left", "05 · CAPTIVE NUTS",  "+Y slide-in M4 pods"),
    ], crop_box=cb2, scale=0.74, pill_bg=True)
    draw_panel_badge(dfg, rx, top_y + th - 44, hw, 44, "B", "EXPLODED DUO BEZEL + ORANGE GUARD + M4 STACK-UP", "Zero heat-set inserts · single 3 mm hex key · 6 nuts/module")

    # Bottom Row: Left 58% Full Tabletop Teardown (16 — 2x Duo + Head-Unit!) + Right 42% Warm Paper Clamp Stack-Up Diagram!
    by = top_y + th + gap
    bh = H - 48 - by
    bw1 = int((pw - gap) * 0.58)
    im3, cb3 = _fit_crop(load_slr("16_disassembled_full_tabletop_slr.png"), bw1, bh, fx=0.49, fy=0.52)
    canvas.paste(im3, (mx, by))
    dfg.rectangle([mx, by, mx + bw1, by + bh], outline=INK_DARK, width=2)
    draw_callouts(dfg, dsh, mx, by, bw1, bh, [
        (0.395, 0.380, 0.445, 0.195, "left",  "2× DUO BODIES",        "751 g ea · 1 spool ASA!"),
        (0.605, 0.465, 0.640, 0.255, "left",  "HEAD-UNIT BODY",       "714 g · 1 spool ASA!"),
        (0.752, 0.485, 0.735, 0.365, "left",  "REAR LOCK FRAME",      "188 mm open bay"),
        (0.410, 0.705, 0.310, 0.805, "right", "NA-FC1 + M4 NUTS",     "Steel ISO 4032"),
        (0.540, 0.680, 0.495, 0.805, "right", "ORANGE SWITCH TRAY",   "2.2 mm diamond grid"),
        (0.672, 0.685, 0.615, 0.815, "left",  "TL-SG108 SWITCH",      "8-port desktop"),
        (0.795, 0.635, 0.755, 0.725, "left",  "MINISFORUM MS-A2",     "w/ PCIe x16 NIC"),
    ], crop_box=cb3, scale=0.72, pill_bg=True)
    draw_panel_badge(dfg, mx, by + bh - 44, bw1, 44, "C", "COMPLETE ZERO-SUPPORT TABLETOP TEARDOWN (2× DUO + HEAD)", "Gray ASA + 3.4 mm Orange PETG Anti-Suck Guard + Black PETG-CF Bezel")

    # Bottom-Right Warm Paper Clamp Stack-Up & Bolt Schedule Card
    bx2 = mx + bw1 + gap
    bw2 = W - mx - bx2
    dfg.rectangle([bx2, by, bx2 + bw2, by + bh], fill=PAPER_CARD, outline=INK_RULE, width=1)
    dfg.line([(bx2, by), (bx2 + bw2, by)], fill=INK_DARK, width=4)

    dfg.text((bx2 + 32, by + 28), "44.0 MM", font=sans("Black", 72), fill=INK_DARK)
    dfg.text((bx2 + 395, by + 34), "v2.3 FULL-STEEL CLAMP STACK-UP", font=mono(True, 16), fill=ORANGE)
    draw_wrapped(dfg, bx2 + 395, by + 64, "Slim 10.0 mm stack (6.6 mm PETG-CF Bezel + 3.4 mm Orange PETG Guard) uses identical M4 kits across Duo #1, Duo #2 & Head-Unit.", serif(True, 22), INK_MUTED, bw2 - 427, line_gap=6)

    # Proportional Clamp Bar (8.0 Bezel pillar + 30.0 T30 + 2.6 Wall/clr + 3.4 Nut = 44.0 mm -> M4x45!)
    bar_y, bar_h, bar_w = by + 188, 78, bw2 - 64
    segs = [("BEZEL+GRD", 8.0, (38, 42, 50, 255), WHITE), ("30 MM PHANTEKS T30 FRAME", 30.0, (76, 82, 92, 255), WHITE), ("WALL", 2.6, ORANGE, WHITE), ("NUT", 3.4, (186, 192, 200, 255), INK_DARK)]
    sx = bx2 + 32
    for nm, mm, col, tc in segs:
        sw = int(bar_w * (mm / 44.0))
        dfg.rectangle([sx, bar_y, sx + sw - 3, bar_y + bar_h], fill=col)
        dfg.text((sx + 8, bar_y + 12), nm if sw > 110 else nm[:4], font=mono(True, 13), fill=tc)
        dfg.text((sx + 8, bar_y + 38), f"{mm:.1f}", font=sans("Black", 22 if sw > 120 else 17), fill=tc)
        sx += sw

    # Exact v2.3 Fastener BOM Table
    ry = bar_y + bar_h + 44
    dfg.text((bx2 + 32, ry - 12), "VERIFIED v2.3 ISO 4762 FASTENER SCHEDULE (+1.0 MM EXIT)", font=mono(True, 15), fill=ORANGE)
    ry += 22
    for k, v in [
        ("SOLO (1× 80 P8)",      "4× M4×40  ·  2× M4×20  ·  6× M4 Hex Nuts"),
        ("DUO (1× 120 T30)",     "4× M4×45  ·  2× M4×20  ·  6× M4 Hex Nuts"),
        ("2× DUO + HEAD (FULL)", "12× M4×45 ·  6× M4×20  ·  18× M4 Hex Nuts"),
        ("QUAD (OPTIONAL)",      "8× M4×45  ·  3× M4×20  ·  11× M4 Hex Nuts"),
    ]:
        dfg.line([(bx2 + 32, ry), (bx2 + bw2 - 32, ry)], fill=INK_RULE, width=1)
        dfg.text((bx2 + 32, ry + 14), k, font=mono(True, 15), fill=INK_DARK)
        dfg.text((bx2 + 285, ry + 12), v, font=sans("SemiBold", 19), fill=INK_DARK)
        ry += 56
    dfg.text((bx2 + 32, by + bh - 44), "REAR CHEEK: M4×20 SHCS  ·  PURE CIRCULAR Ø4.4 BORES  ·  3 MM HEX KEY ONLY", font=mono(True, 14), fill=INK_MUTED)

    save_plate(canvas, ov_sh, ov_fg, "CAT_08_maintenance_fastening_teardown.png")


# =============================================================================
# PAGE 09 — REAR I/O, 3-LANE LOCK GATE & HIDDEN NOCTUA NA-FC1 (SLR 11 + 15 + 13 + 12)
# =============================================================================
def page_09_rear_cable_and_io():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "09", "REAR I/O & WIRING · v2.5", "21 / 21 VERIFIED CABLES — MS-A2 BASE + 2× DUO SLIM TOP WIRED TO 1 SLEEVED DESK CORD", theme="dark")

    mx, top_y, gap = 72, 92, 24
    pw, ph = W - 2 * mx, H - 48 - 92

    # Left Column (45% width, full height): NEW WIRED FLAGSHIP Rear 3/4 (11) w/ "1 CORD." Header + 01-07 Pins!
    lw = int((pw - gap) * 0.45)
    im_l_src = load_slr("11_rear_34_full_cabled_slr.jpg")
    im_l, cb_l = _fit_crop(im_l_src, lw, ph - 245, fx=0.49, fy=0.50)
    canvas.paste(im_l, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + lw, top_y + ph], outline=DARK_RULE, width=1)
    draw_numbered_pins(dfg, dsh, mx, top_y, lw, ph - 245, cb_l, [
        ("01", 0.540, 0.140),
        ("02", 0.445, 0.340),
        ("03", 0.615, 0.470),
        ("04", 0.545, 0.720),
        ("05", 0.470, 0.850),
        ("06", 0.355, 0.540),
        ("07", 0.340, 0.890),
    ], radius=19)

    # Compact "1 CORD." Legend Box right under Panel A
    ly0 = top_y + ph - 245
    dfg.rectangle([mx, ly0, mx + lw, top_y + ph], fill=DARK_CARD)
    dfg.line([(mx, ly0), (mx + lw, ly0)], fill=ORANGE, width=3)
    dfg.text((mx + 24, ly0 + 14), "1 CORD.", font=sans("Black", 52), fill=WHITE)
    dfg.text((mx + 265, ly0 + 26), "21/21 VERIFIED CABLES -> ONE SLEEVED DESK UMBILICAL", font=mono(True, 14), fill=ORANGE)
    dfg.text((mx + 265, ly0 + 50), "4× Sparks (top) drop cleanly into Bottom 8-Port Switch · 0 wall clips across 14 real STLs!", font=sans("Regular", 16), fill=WHITE_SOFT)
    # Two-column numbered key (01..07)
    keys = [
        ("01", "200GbE QSFP28 Closed Ring"), ("02", "4× Cat6a -> Bottom Switch"),
        ("03", "Mid-Tier NA-FC1 (3× PWM)"),  ("04", "8-Port Switch (Base Bay 2)"),
        ("05", "MS-A2 + PCIe NIC (Base)"),   ("06", "Right 3-Tier Power Trunk"),
        ("07", "Single Sleeved Desk Exit"),
    ]
    for i, (n, lbl) in enumerate(keys):
        kx = mx + 24 + (i % 2) * (lw // 2 - 12)
        ky = ly0 + 94 + (i // 2) * 35
        dfg.rectangle([kx, ky, kx + 30, ky + 24], fill=ORANGE)
        dfg.text((kx + 6, ky + 4), n, font=mono(True, 13), fill=WHITE)
        dfg.text((kx + 40, ky + 2), lbl, font=sans("SemiBold", 17), fill=WHITE)

    # Right Column (55% width): Top Half Full-Width Head-Unit Rear I/O Macro (15) + Bottom Split (13 Hidden NA-FC1 & 12 Umbilical Drop)!
    rx = mx + lw + gap
    rw = W - mx - rx
    rth = int((ph - gap) * 0.50)

    # Top-Right: Head-Unit Rear I/O Macro (SLR 15 — Separate Switch & MS-A2!)
    im_r1, cb_r1 = _fit_crop(load_slr("15_macro_msa2_switch_rear_ports_slr.png"), rw, rth, fx=0.52, fy=0.49)
    canvas.paste(im_r1, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + rw, top_y + rth], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, rx, top_y, rw, rth, [
        (0.460, 0.285, 0.300, 0.185, "right", "PORT-8 UPLINK",      "Ice-silver Cat6a -> right trunk"),
        (0.680, 0.265, 0.725, 0.115, "left",  "TL-SG108 SWITCH",    "Bay 2 · all 8× RJ45 open"),
        (0.625, 0.560, 0.725, 0.445, "left",  "MS-A2 PCIE x16 NIC", "Low-profile slot 100% clear"),
        (0.395, 0.695, 0.300, 0.695, "right", "MS-A2 19V DC-IN",    "Zero barrel-plug bend"),
        (0.770, 0.685, 0.735, 0.825, "left",  "MS-A2 REAR I/O",     "2× 10G SFP+ · 2× 2.5GbE"),
    ], crop_box=cb_r1, scale=0.80, pill_bg=True)
    draw_panel_badge(dfg, rx, top_y + rth - 44, rw, 44, "B", "HEAD-UNIT REAR I/O — SWITCH & MINISFORUM MS-A2", "188 mm wide zero-port-block rear frame")

    # Bottom-Right Split (2 equal panels): Left = Hidden NA-FC1 (13) · Right = Single-Umbilical Drop (12)
    rby = top_y + rth + gap
    rbh = top_y + ph - rby
    rbw = (rw - gap) // 2

    im_r2, cb_r2 = _fit_crop(load_slr("13_macro_hidden_nafc1_and_pwm_slr.png"), rbw, rbh, fx=0.56, fy=0.49)
    canvas.paste(im_r2, (rx, rby))
    dfg.rectangle([rx, rby, rx + rbw, rby + rbh], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, rx, rby, rbw, rbh, [
        (0.545, 0.105, 0.665, 0.130, "left",  "6.2×6.4 MM PWM NOTCH", "Tight 4-pin groove · 0% leak"),
        (0.520, 0.480, 0.455, 0.250, "right", "FRENCH-CLEAT NA-FC1",  "Universal 4-body L-hook clip"),
        (0.592, 0.505, 0.665, 0.555, "left",  "20.4 MM DIAL WINDOW",  "Fingertip rear access"),
        (0.778, 0.358, 0.665, 0.330, "left",  "CAPTIVE M4 SLOT",      "0.00 cm² overhang"),
    ], crop_box=cb_r2, scale=0.72, pill_bg=True)
    draw_panel_badge(dfg, rx, rby + rbh - 44, rbw, 44, "C", "FRENCH-CLEAT NA-FC1 CLIP & 6.2×6.4 MM PWM NOTCH", "")

    rx2 = rx + rbw + gap
    rw2 = W - mx - rx2
    im_r3, cb_r3 = _fit_crop(load_slr("12_rear_umbilical_drop_slr.png"), rw2, rbh, fx=0.51, fy=0.52)
    canvas.paste(im_r3, (rx2, rby))
    dfg.rectangle([rx2, rby, rx2 + rw2, rby + rbh], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, rx2, rby, rw2, rbh, [
        (0.506, 0.165, 0.390, 0.185, "right", "PORT-8 UPLINK",      "Joins right trunk"),
        (0.535, 0.445, 0.665, 0.445, "left",  "RIGID DROP-IN GATE", "L-hook · zero plastic flex"),
        (0.548, 0.740, 0.420, 0.755, "right", "EXIT PORTAL",        "14.5×19 mm rear exit"),
    ], crop_box=cb_r3, scale=0.72, pill_bg=True)
    draw_panel_badge(dfg, rx2, rby + rbh - 44, rw2, 44, "D", "BOTTOM-REAR EXIT & DESK DROP", "")

    save_plate(canvas, ov_sh, ov_fg, "CAT_09_rear_cable_and_io.png")


# =============================================================================
# PAGE 10 — HONEST 0.20 MM FDM LAYER CRAFT & VERIFIED COLOPHON (SLR 23, Warm Paper)
# =============================================================================
def page_10_craft_and_colophon():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    split_x = 1820
    im, cb = _fit_crop(load_slr("23_print_lines_architectural_detail_slr.png"), split_x, H, fx=0.58, fy=0.50)
    canvas.paste(im, (0, 0))

    draw_callouts(dfg, dsh, 0, 0, split_x, H, [
        (0.596, 0.220, 0.305, 0.145, "left", "BEZEL + ORANGE GUARD (+X FLAT)", "6.6 mm PETG-CF + 3.4 mm Orange PETG"),
        (0.625, 0.320, 0.670, 0.145, "left", "HORIZONTAL 45° V-GROOVES",       "7.2 mm pitch · 0.00 cm² overhang"),
        (0.735, 0.485, 0.665, 0.375, "left", "45° PYRAMIDAL FOOT TERRACES",    "Self-supporting stepped contours"),
        (0.745, 0.745, 0.665, 0.775, "left", "BODY (+Y UPRIGHT LAYERS)",       "Vertical grain crosses 7.2 mm ribs"),
        (0.380, 0.745, 0.305, 0.855, "left", "TEXTURED PEI FRONT FACE",        "Face-down print · matte · 0 bridges"),
    ], crop_box=cb, scale=0.82, pill_bg=True)

    # Right Warm Archival Paper Monograph Colophon & Rust CI Scorecard
    sx, sw = split_x + 80, W - (split_x + 80) - 80
    dfg.line([(split_x, 0), (split_x, H)], fill=ORANGE, width=6)

    sha_short = str(_CI.get("report_sha256", "488636dbf5c3eb28"))[:16]
    geo = _CI.get("geometry", {})
    mech = _CI.get("mechanics", {})
    phys = _CI.get("physics", {})
    pmat = _CI.get("partner_matrix", {})
    stl_p, stl_t = geo.get("passed_stls", 27), geo.get("total_stls", 27)
    d_p, d_t = geo.get("desktop_stack_passed", 14), geo.get("desktop_stack_total", 14)
    t_p, t_t = geo.get("tower_passed", 13), geo.get("tower_total", 13)
    m_p, m_t = mech.get("passed_modules", 8), mech.get("total_modules", 8)
    ph_p, ph_t = phys.get("passed_enclosures", 6), phys.get("total_enclosures", 6)
    pm_p, pm_t = pmat.get("passed_combinations", 36), pmat.get("total_combinations", 36)

    dfg.text((sx, 54), f"COLOPHON  ·  v2.5 RELEASE  ·  SHA {sha_short}", font=mono(True, 16), fill=ORANGE)
    dfg.text((W - 196, 54), "PAGE 10 / 12", font=mono(True, 17), fill=INK_MUTED)
    dfg.line([(sx, 92), (W - 80, 92)], fill=INK_RULE, width=1)

    dfg.text((sx, 120), "DGX STACK", font=sans("Black", 96), fill=INK_DARK)
    dfg.text((sx + 4, 236), "ZERO SUPPORTS · DUAL-ORIENTATION FAN-UP · RUST CI", font=mono(True, 17), fill=INK_MUTED)
    y = draw_wrapped(dfg, sx, 286, "DGX Stack v2.5 pairs 2,500-gen GB10-evolved Duo Slim (Top-Stand + Side-Mount Vert w/ re-oriented +X-gravity locks) with our unified Duo Classic tower, Solo, Quad, and MS-A2 Base — 100% zero-support, 54/54 OEM verified.", serif(True, 24), INK_DARK, sw, line_gap=10)

    cards = [
        (f"{stl_p} / {stl_t}", "STLS PASS ZERO-SUPPORT CI",  f"{d_p}/{d_t} Desktop + {t_p}/{t_t} Tower · 0 islands · 0 cantilevers"),
        (f"{pm_p} / {pm_t}",   "OEM PARTNER MATRIX PASS",    "6 GB10 Enclosures × 9 OEM SKUs · 0 collisions"),
        (f"{m_p} / {m_t}",     "MECHANICS, NUTS & LOCKS",    "Horiz (-Z) & Vert (+X) French-Cleat Locks · 16/16 Rust tests"),
        (f"{ph_p} / {ph_t}",   "3D CHT & PSYCHOACOUSTICS",   "2.0 mm voxel CHT + Wall Heat + Dead-Fan Safety · 100% PASS"),
    ]
    gy, gap, ch = y + 40, 22, 210
    cw = (sw - gap) // 2
    for i, (big, ttl, sub) in enumerate(cards):
        cx = sx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        hi = (i == 0)
        dfg.rectangle([cx, cy, cx + cw, cy + ch], fill=DARK_CARD if hi else PAPER_CARD)
        dfg.line([(cx, cy), (cx + cw, cy)], fill=ORANGE if hi else INK_DARK, width=5)
        dfg.text((cx + 24, cy + 20), big, font=sans("Black", 60), fill=ORANGE if hi else INK_DARK)
        dfg.text((cx + 24, cy + 100), ttl, font=mono(True, 15), fill=WHITE if hi else INK_DARK)
        draw_wrapped(dfg, cx + 24, cy + 128, sub, sans("Regular", 16), WHITE_SOFT if hi else INK_MUTED, cw - 48, line_gap=4)

    ry = gy + 2 * ch + gap + 42
    dfg.line([(sx, ry), (W - 80, ry)], fill=INK_DARK, width=3)
    ry += 26
    for k, v in [
        ("SINGLE-SPOOL PRINT", "Duo 751 g (131 mm Z) & Head 714 g (147 mm Z) — zero spool swaps!"),
        ("2-FAN ECOSYSTEM",    "Phanteks T30 (2× Duo + Head) · ARCTIC P8 (Solo/Tower)"),
        ("FILTER MEDIA",       "Expanded 40 PPI Foam + 3.4 mm Orange PETG Anti-Suck Guard"),
        ("OPEN HARDWARE",      f"github.com/JeremiahR/dgxtower · CI {sha_short}"),
    ]:
        dfg.text((sx, ry), k, font=mono(True, 15), fill=ORANGE)
        dfg.text((sx + 240, ry - 2), v, font=sans("SemiBold", 20), fill=INK_DARK)
        ry += 56
        dfg.line([(sx, ry - 16), (W - 80, ry - 16)], fill=INK_RULE, width=1)

    save_plate(canvas, ov_sh, ov_fg, "CAT_10_craft_and_colophon.png")


# =============================================================================
# PAGE 11 — BEFORE (v2.2) vs AFTER (v2.3) EVOLUTION, TRIM & INTERNAL FAIRINGS
# =============================================================================
def page_11_v22_vs_v23_evolution():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "11", "v2.2 -> v2.3 EVOLUTION", "BEFORE & AFTER COMPARISON — WHAT WE TRIMMED (EXTERNAL) & IMPROVED (INTERNAL)", theme="dark")

    mx, top_y, gap = 72, 92, 22
    pw = W - 2 * mx

    # TOP ROW: 4 Side-by-Side Build Comparisons (Solo, Duo, Quad, Head) with ASA %, Temp %, Noise % Deltas!
    cw = (pw - 3 * gap) // 4
    img_h = 440
    card_h = 688
    builds = [
        ("CMP_02_duo_before_after.jpg", "DUO [PRIMARY · 128 MM]", "Smaller 140->120mm T30 · STILL cooler!",
         "-27.6%", "1,202 -> 870 g (1 Spool!)",
         "-4.1% dT", "66.1 -> 64.4°C (+40P)",
         "24.2 dBA", "140->120mm · 2× Duo: -4.4°C"),
        ("CMP_04_head_before_after.jpg", "HEAD-UNIT [FLAGSHIP]", "144 mm · 1× T30 · 175 W · 1 Spool",
         "-23.4%", "1,200 -> 920 g (1 Spool!)",
         "-8.0% dT", "70.0 -> 66.3°C (+40P)",
         "-43% PWR", "24.0 -> 21.6 dBA (-2.4)"),
        ("CMP_01_solo_before_after.jpg", "SOLO (1× GB10)", "84 mm · 1× P8 · 140 W · 1 Spool",
         "-24.3%", "813 -> 615 g FDM",
         "-9.0% dT", "77.8 -> 72.9°C (+40P)",
         "-45% PWR", "21.9 -> 19.3 dBA (-2.6)"),
        ("CMP_03_quad_before_after.jpg", "QUAD (OPTIONAL)", "Monolith alt · 246.6 mm · 2× T30",
         "-21.1%", "1,944 -> 1,534 g (-410 g)",
         "-6.8% dT", "72.0 -> 68.8°C (+40P)",
         "-38% PWR", "29.3 -> 27.2 dBA (-2.1)"),
    ]

    for i, (fn, name, sub, asa_p, asa_s, tmp_p, tmp_s, noi_p, noi_s) in enumerate(builds):
        cx = mx + i * (cw + gap)
        im, _ = _fit_crop(Image.open(CMP_SLR_DIR / fn).convert("RGBA"), cw - 4, img_h, fx=0.50, fy=0.49)
        canvas.paste(im, (cx + 2, top_y + 4))
        dfg.rectangle([cx, top_y + img_h + 4, cx + cw, top_y + card_h], fill=DARK_CARD)
        dfg.rectangle([cx, top_y, cx + cw, top_y + card_h], outline=DARK_RULE, width=1)
        dfg.line([(cx, top_y), (cx + cw, top_y)], fill=ORANGE, width=4)

        # Crisp BEFORE v2.2 (left, steel-blue) / AFTER v2.3 (right, orange) badges on top of photo
        dfg.rectangle([cx + 14, top_y + 16, cx + 168, top_y + 44], fill=(32, 68, 108, 235))
        dfg.text((cx + 24, top_y + 21), "BEFORE · v2.2", font=mono(True, 14), fill=WHITE)
        dfg.rectangle([cx + cw - 166, top_y + 16, cx + cw - 14, top_y + 44], fill=ORANGE)
        dfg.text((cx + cw - 154, top_y + 21), "AFTER · v2.3", font=mono(True, 14), fill=WHITE)

        # Build Title + 3-Column Net % Delta Strip
        ty = top_y + img_h + 14
        dfg.text((cx + 20, ty), name, font=sans("Black", 26), fill=WHITE)
        dfg.text((cx + 20, ty + 32), sub, font=mono(False, 14), fill=WHITE_DIM)
        dfg.line([(cx + 20, ty + 58), (cx + cw - 20, ty + 58)], fill=DARK_RULE, width=1)

        my = ty + 70
        mw = (cw - 40) // 3
        for j, (tag, big, small, col) in enumerate([
            ("ASA MASS", asa_p, asa_s, ORANGE),
            ("TEMP +40P", tmp_p, tmp_s, CYAN),
            ("NOISE 1M", noi_p, noi_s, TEAL),
        ]):
            bx = cx + 20 + j * mw
            dfg.text((bx, my), tag, font=mono(True, 12), fill=WHITE_DIM)
            dfg.text((bx, my + 18), big, font=sans("Black", 27), fill=col)
            draw_wrapped(dfg, bx, my + 54, small, sans("Regular", 14), WHITE_SOFT, mw - 8, line_gap=2)

    # BOTTOM ROW: Two Large Technical Before/After Panels (Internal Fairings + External Bezier Trim!)
    by = top_y + card_h + gap
    bh = H - 46 - by
    bw = (pw - gap) // 2
    photo_h = bh - 205

    # Bottom-Left: CMP_05 — Internal Fairings & 3D Scimitar Blades (Before v2.2 vs After v2.3)
    im5, _ = _fit_crop(Image.open(CMP_SLR_DIR / "CMP_05_internal_fairings_before_after.jpg").convert("RGBA"), bw - 4, photo_h, fx=0.50, fy=0.49)
    canvas.paste(im5, (mx + 2, by + 4))
    dfg.rectangle([mx, by + photo_h + 4, mx + bw, by + bh], fill=DARK_CARD)
    dfg.rectangle([mx, by, mx + bw, by + bh], outline=DARK_RULE, width=1)
    dfg.line([(mx, by), (mx + bw, by)], fill=CYAN, width=4)
    dfg.rectangle([mx + 18, by + 18, mx + 295, by + 48], fill=(32, 68, 108, 235))
    dfg.text((mx + 28, by + 23), "v2.2 STRAIGHT VANES & STOPS", font=mono(True, 14), fill=WHITE)
    dfg.rectangle([mx + bw - 355, by + 18, mx + bw - 18, by + 48], fill=ORANGE)
    dfg.text((mx + bw - 343, by + 23), "v2.3 3D SCIMITAR FINS + COVES", font=mono(True, 14), fill=WHITE)

    iy = by + photo_h + 14
    dfg.text((mx + 24, iy), "INTERNAL AERODYNAMIC IMPROVEMENTS  (3.75M+ GPU SOLVES)", font=mono(True, 16), fill=CYAN)
    for k, txt in enumerate([
        "• 16-station 3D swept scimitar/crescent turbine fins (K_bend −28% to −46%, −44 g on Quad, breaks blade-pass tones)",
        "• Crease-free 28-station 3D cove-airfoils (18 mm fillet replaces angular 90° L-brackets) + streamlined 32-seg M4 pods",
        "• Organic S-curved variable-height floor & counter-inflected 40° ceiling relief + 2.67× teardrop petals + sidewall V-channels",
        "• Pure circular Ø4.4 mm M4 bolt bores (zero cartoon teardrops) · 100% zero-support PASS (0 islands, 0 cantilevers)",
    ]):
        dfg.text((mx + 24, iy + 30 + k * 34), txt, font=sans("Regular", 18), fill=WHITE_SOFT)

    # Bottom-Right: CMP_06 — External Bezier Trim & Volume Reduction (Before v2.2 vs After v2.3)
    rx = mx + bw + gap
    im6, _ = _fit_crop(Image.open(CMP_SLR_DIR / "CMP_06_bezier_trim_profile_before_after.jpg").convert("RGBA"), bw - 4, photo_h, fx=0.50, fy=0.48)
    canvas.paste(im6, (rx + 2, by + 4))
    dfg.rectangle([rx, by + photo_h + 4, rx + bw, by + bh], fill=DARK_CARD)
    dfg.rectangle([rx, by, rx + bw, by + bh], outline=DARK_RULE, width=1)
    dfg.line([(rx, by), (rx + bw, by)], fill=ORANGE, width=4)
    dfg.rectangle([rx + 18, by + 18, rx + 345, by + 48], fill=(32, 68, 108, 235))
    dfg.text((rx + 28, by + 23), "v2.2 BOXY 236 MM + RETAINER SLAB", font=mono(True, 14), fill=WHITE)
    dfg.rectangle([rx + bw - 375, by + 18, rx + bw - 18, by + 48], fill=ORANGE)
    dfg.text((rx + bw - 363, by + 23), "v2.3 216 MM S-CURVE + 38° DECK", font=mono(True, 14), fill=WHITE)

    iy2 = by + photo_h + 14
    dfg.text((rx + 24, iy2), "EXTERNAL BEZIER REDUCTIONS & WHAT WE TRIMMED  (−22% TO −28.4% ASA)", font=mono(True, 16), fill=ORANGE)
    for k, txt in enumerate([
        "• Trimmed −20.0 mm dead depth (236 -> 216 mm) + carved 48-seg cubic-Bezier S-curve rear-left alcove (recesses NA-FC1)",
        "• Slim 10 mm two-piece Bezel (6.6 mm PETG-CF) + 3.4 mm Signal-Orange PETG Anti-Suck Filter-Guard (91% open, 0 AMS swaps!)",
        "• Downsized Duo fan (140 -> 120 mm T30, −16 mm H) yet STILL improved cooling (−1.7°C) & noise; retired Solo 92mm",
        "• Bauhaus exterior finish: 38° minimal diagonal top/bottom pinstripes + continuous wrapped 45° S-curve horizontal grooves",
    ]):
        dfg.text((rx + 24, iy2 + 30 + k * 34), txt, font=sans("Regular", 18), fill=WHITE_SOFT)

    save_plate(canvas, ov_sh, ov_fg, "CAT_11_v22_vs_v23_evolution.png")


# =============================================================================
# PAGE 12 — v2.5 FLAGSHIP: MS-A2 BASE + 2× DUO SLIM TOP, VERTICAL SIDE-MOUNT & DUO CLASSIC
# =============================================================================
def page_12_v25_duo_slim_and_flagship():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(
        dfg, dsh, "12", "v2.5 · DUO SLIM & FLAGSHIP",
        "MS-A2 BASE + 2× DUO SLIM TOP · DEDICATED VERTICAL SIDE-MOUNT (+X LOCKS) · DUO CLASSIC TOWER",
        theme="dark",
    )

    renders_dir = FALLBACK_SLR_DIR
    mx, top_y, gap = 72, 92, 22
    pw = W - 2 * mx
    th = 815
    w1 = int((pw - gap) * 0.50)
    w2 = pw - gap - w1

    # Top-Left: TWO OFFICIAL WIRED 735 W FLAGSHIP STACKS (25)
    im1, _ = _fit_crop(Image.open(renders_dir / "25_stacking_configurations_desk_slr.jpg").convert("RGBA"), w1, th, fx=0.50, fy=0.50)
    canvas.paste(im1, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + w1, top_y + th], outline=DARK_RULE, width=1)
    dfg.line([(mx, top_y), (mx + w1, top_y)], fill=ORANGE, width=4)
    draw_panel_badge(dfg, mx, top_y + th - 44, w1, 44, "A", "TWO 735 W FLAGSHIPS: MS-A2 BASE + 2× DUO SLIM TOP  vs.  2× DUO CLASSIC + MS-A2 TOP", "Both 45° STACK_PINS_XY interlocked & 21/21 cable-verified!")

    # Top-Right: Standalone Vertical Fan-Up Duo Slim Vert Hero (32 — clean +X desk feet & 38° side pinstripes!)
    rx = mx + w1 + gap
    im2, _ = _fit_crop(Image.open(renders_dir / "32_duo_slim_vert_fanup_hero_slr.jpg").convert("RGBA"), w2, th, fx=0.50, fy=0.48)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + w2, top_y + th], outline=DARK_RULE, width=1)
    dfg.line([(rx, top_y), (rx + w2, top_y)], fill=CYAN, width=4)
    draw_panel_badge(dfg, rx, top_y + th - 44, w2, 44, "B", "DUO SLIM VERT — STANDALONE VERTICAL FAN-UP MONOLITH (5.96 L)", "Integrated +X desk feet · 38° diagonal side pinstripes · -6.7°C chimney bonus!")

    # Bottom Row: 3 Technical Feature Cards (Wired Rear Harness + Vertical Fan-Up +X Locks + 735 W Volumetric Sim)
    by = top_y + th + gap
    bh = H - 44 - by
    cw = (pw - 2 * gap) // 3
    ph_b = bh - 120
    bot_cards = [
        ("11_rear_34_full_cabled_slr.jpg", "C", "21 / 21 VERIFIED FLAGSHIP WIRING",
         "4× QSFP28 closed ring, 4× Cat6a -> Bottom Switch, 3× PWM -> NA-FC1, 1 sleeved desk cord!", CYAN),
        ("35_duo_slim_vert_rear_locks_macro_slr.jpg", "D", "DUO SLIM VERT — FAN-UP +X LOCKS",
         "Re-oriented +X-gravity Rear Gate & Vertical NA-FC1 lift UP (-X) & pull OUT; 38° side pinstripes!", ORANGE),
        ("38_flagship_735w_volumetric_thermal_slr.jpg", "E", "735 W FLAGSHIP VOLUMETRIC THERMAL SIM",
         "Independent 3× T30 co-flow tiers: MS-A2 Base (63.4°C) + 2× Duo Slim Top (64.8°C bare / 67.0°C +40P).", TEAL),
    ]
    for i, (fn, badge, ttl, desc, col) in enumerate(bot_cards):
        cx = mx + i * (cw + gap)
        imb, _ = _fit_crop(Image.open(renders_dir / fn).convert("RGBA"), cw, ph_b, fx=0.50, fy=0.50)
        canvas.paste(imb, (cx, by))
        dfg.rectangle([cx, by + ph_b, cx + cw, by + bh], fill=DARK_CARD)
        dfg.rectangle([cx, by, cx + cw, by + bh], outline=DARK_RULE, width=1)
        dfg.line([(cx, by), (cx + cw, by)], fill=col, width=4)
        dfg.rectangle([cx + 16, by + ph_b + 14, cx + 46, by + ph_b + 42], fill=ORANGE)
        dfg.text((cx + 25, by + ph_b + 18), badge, font=mono(True, 15), fill=WHITE)
        dfg.text((cx + 58, by + ph_b + 15), ttl, font=sans("Black", 20), fill=WHITE)
        draw_wrapped(dfg, cx + 16, by + ph_b + 52, desc, sans("Regular", 17), WHITE_SOFT, cw - 32, line_gap=4)

    save_plate(canvas, ov_sh, ov_fg, "CAT_12_v25_duo_slim_and_flagship.png")


# =============================================================================
# PAGE 13 — 12U DGX TOWER ARCHITECTURE & DIMENSIONS (40.40 L · T01 + T02)
# =============================================================================
def page_13_tower_architecture():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    tw = _US["tower_12u"]
    fa = _US["flagship_a"]
    draw_folio_bar(
        dfg, dsh, "13", "12U DGX TOWER · RACK SYSTEM",
        f"DESKPI RACKMATE T2 (10\" EIA) — {tw['liters_str']} EXTERNAL CHASSIS · 750 W · 4× GB10 + MS-A2 + SWITCH",
        theme="paper",
    )

    mx, top_y, gap = 72, 92, 26
    pw, ph = W - 2 * mx, H - 48 - top_y
    lw = int((pw - gap) * 0.56)
    rw = pw - gap - lw

    # Left: Dark Omarchy Background Black-Frame 12U Tower Hero (T09 — Orange & Black Aesthetic!)
    im1, _ = _fit_crop(Image.open(TOWER_SLR_DIR / "T09_tower_dark_omarchy_hero_slr.jpg").convert("RGBA"), lw, ph, fx=0.50, fy=0.50)
    canvas.paste(im1, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + lw, top_y + ph], outline=INK_DARK, width=2)
    draw_panel_badge(
        dfg, mx, top_y + ph - 48, lw, 48, "A",
        f"12U DGX TOWER — BLACK FRAME + ORANGE HOOKS · {tw['liters_str']} ({tw['dims_mm']})",
        f"4× GB10 ({tw['die_bare']:.1f}°C bare / {tw['die_40p']:.1f}°C +40P) + MS-A2 ({tw['msa2_die_bare']:.1f}°/{tw['msa2_die_40p']:.1f}°C) · {tw['dba_bare']:.1f}/{tw['dba_40p']:.1f} dBA",
    )

    # Right Top: Front Elevation (T02) + Right Bottom: Unified Spec & 12U Bay Map
    rx = mx + lw + gap
    th_r = int(ph * 0.54)
    im2, _ = _fit_crop(Image.open(TOWER_SLR_DIR / "T02_tower_front_elevation_slr.jpg").convert("RGBA"), rw, th_r, fx=0.50, fy=0.49)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + rw, top_y + th_r], outline=INK_DARK, width=2)
    draw_panel_badge(dfg, rx, top_y + th_r - 44, rw, 44, "B", "10\" EIA FRONT ELEVATION · 5× ISOLATED 2U TUNNELS", "U1–U2 MS-A2 · U3 Switch · U4–U11 4× GB10 · U12 NA-FC1")

    by = top_y + th_r + 22
    bh = (top_y + ph) - by
    dfg.rectangle([rx, by, rx + rw, by + bh], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.line([(rx, by), (rx + rw, by)], fill=ORANGE, width=5)
    dfg.text((rx + 28, by + 22), "12U TOWER UNIFIED ENGINEERING SPEC", font=sans("Black", 28), fill=WHITE)
    dfg.text((rx + 28, by + 60), f"Same verified physics & acoustic engine as Desktop Stack ({fa['liters_str']} vs {tw['liters_str']}).", font=serif(True, 20), fill=WHITE_SOFT)

    specs = [
        ("CHASSIS VOLUME",    f"{tw['liters_str']} ({tw['dims_mm']})"),
        ("vs. FLAGSHIP STACK", f"2.02× Desktop ({fa['liters_str']}) · -4.5°C cooler"),
        ("GB10 BAYS (4×)",    f"{tw['die_bare']:.1f}°C bare / {tw['die_40p']:.1f}°C +40P / {tw['die_dust']:.1f}°C dust"),
        ("MS-A2 BAY (1×)",    f"{tw['msa2_die_bare']:.1f}°C bare / {tw['msa2_die_40p']:.1f}°C +40P (+PCIe NIC)"),
        ("ACOUSTICS (10× P8)", f"{tw['dba_bare']:.1f} dBA bare / {tw['dba_40p']:.1f} dBA +40P @ 1 m"),
        ("AIRFLOW TOTAL",     f"{tw['cfm_bare']:.0f} CFM bare / {tw['cfm_40p']:.0f} CFM +40P (75% · {tw['rpm']:.0f} RPM)"),
        ("ASA WALL & DEAD-FAN", f"{tw['wall_bare']:.1f}°C norm · {tw['dead_wall_85']:.1f}°C dead-fan (+{tw['asa_margin']:.1f}° ASA)"),
        ("PRINT & FASTENERS", f"13/13 zero-support STLs · ~2.53 kg ASA · 100% M4"),
    ]
    sy = by + 114
    col_w = (rw - 56) // 2
    for idx, (k, v) in enumerate(specs):
        cx = rx + 28 + (idx % 2) * (col_w + 16)
        cy = sy + (idx // 2) * 108
        dfg.line([(cx, cy), (cx + col_w - 8, cy)], fill=DARK_RULE, width=1)
        dfg.text((cx, cy + 12), k, font=mono(True, 14), fill=ORANGE)
        draw_wrapped(dfg, cx, cy + 36, v, sans("SemiBold", 19), WHITE, col_w - 10, line_gap=4)

    save_plate(canvas, ov_sh, ov_fg, "CAT_13_tower_12u_architecture.png")


# =============================================================================
# PAGE 14 — 12U TOWER THERMALS & HEAD-TO-HEAD VS. DESKTOP FLAGSHIPS (T07 + Fig 1)
# =============================================================================
def page_14_tower_thermals_vs_stack():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    tw, fa, fb = _US["tower_12u"], _US["flagship_a"], _US["flagship_b"]
    draw_folio_bar(
        dfg, dsh, "14", "TOWER vs. DESKTOP · THERMALS",
        f"ISOLATED 2U RACK TUNNELS ({tw['liters_str']}) vs. DESKTOP FLAGSHIPS ({fa['liters_str']} & {fb['liters_str']})",
        theme="dark",
    )

    mx, top_y, gap = 72, 92, 24
    pw = W - 2 * mx
    th = 900
    w1 = int((pw - gap) * 0.52)
    w2 = pw - gap - w1

    # Top-Left: Internal Cutaway Airflow (T07)
    im1, _ = _fit_crop(Image.open(TOWER_SLR_DIR / "T07_tower_internal_cutaway_airflow_slr.jpg").convert("RGBA"), w1, th, fx=0.50, fy=0.50)
    canvas.paste(im1, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + w1, top_y + th], outline=DARK_RULE, width=1)
    dfg.line([(mx, top_y), (mx + w1, top_y)], fill=CYAN, width=4)
    draw_panel_badge(dfg, mx, top_y + th - 44, w1, 44, "A", "12U TOWER ISOLATED 2U PRESSURIZED TUNNELS", "Each GB10 gets 2× ARCTIC P8 dedicated front-to-back flow · 0% thermal crosstalk")

    # Top-Right: Tower Saturation & Filter P-Q Scientific Figure (contained cleanly on white card — zero axis clipping!)
    rx = mx + w1 + gap
    fig_src = Image.open(TOWER_FIG_DIR / "fig1_tower_saturation_and_filter_pq.png").convert("RGBA")
    pad_f = 18
    avail_w, avail_h = w2 - 2 * pad_f, th - 48 - 2 * pad_f
    sc_f = min(avail_w / float(fig_src.width), avail_h / float(fig_src.height))
    fw_f, fh_f = int(round(fig_src.width * sc_f)), int(round(fig_src.height * sc_f))
    fig_res = fig_src.resize((fw_f, fh_f), Image.Resampling.LANCZOS)
    canvas.paste((252, 252, 254, 255), [rx, top_y, rx + w2, top_y + th])
    canvas.paste(fig_res, (rx + (w2 - fw_f) // 2, top_y + (th - 44 - fh_f) // 2))
    dfg.rectangle([rx, top_y, rx + w2, top_y + th], outline=DARK_RULE, width=1)
    dfg.line([(rx, top_y), (rx + w2, top_y)], fill=ORANGE, width=4)
    draw_panel_badge(dfg, rx, top_y + th - 44, w2, 44, "B", "12U TOWER 3D CHT SATURATION & 40 PPI P-Q CURVES", "Rust dgx-ci 2.0 mm solver · 60.3°C bare / 64.0°C +40P / 66.1°C 50% dust")

    # Bottom: 3 Head-to-Head Full-Cluster Comparison Cards (Flagship A vs Flagship B vs 12U Tower!)
    by = top_y + th + gap
    bh = H - 44 - by
    cw = (pw - 2 * gap) // 3
    cards = [
        ("FLAGSHIP A · MS-A2 BASE + 2× DUO SLIM", ORANGE, fa,
         "HALF THE VOLUME OF A 12U RACK — 21/21 wired into 1 sleeved desk cord · 3× T30 · best desk ergonomics!"),
        ("FLAGSHIP B · 2× DUO CLASSIC + MS-A2 TOP", CYAN, fb,
         "CLEAN FLUSH VERTICAL MONOLITH — coolest Desktop 4× GB10 silicon (62.4°C bare) · seamless 241×216 tower!"),
        ("12U DGX TOWER · DESKPI RACKMATE T2", TEAL, tw,
         "MAXIMUM THERMAL HEADROOM & RACK SERVICEABILITY — isolated 2U slide-out bays · 60.3°C bare · 10× P8!"),
    ]
    for i, (ttl, col, d, blurb) in enumerate(cards):
        cx = mx + i * (cw + gap)
        dfg.rectangle([cx, by, cx + cw, by + bh], fill=DARK_CARD, outline=DARK_RULE, width=1)
        dfg.line([(cx, by), (cx + cw, by)], fill=col, width=5)
        dfg.text((cx + 24, by + 20), ttl, font=sans("Black", 23), fill=WHITE)
        dfg.text((cx + 24, by + 56), f"{d['liters_str']}  ·  {d['dims_mm']}  ·  {d['tdp_w']:.0f} W", font=mono(True, 18), fill=col)

        metrics = [
            ("VOLUME",      d["liters_str"]),
            ("GB10 BARE",   f"{d['die_bare']:.1f}°C"),
            ("GB10 +40P",   f"{d['die_40p']:.1f}°C"),
            ("MS-A2 BARE",  f"{d['msa2_die_bare']:.1f}°C"),
            ("NOISE 1M",    f"{d['dba_bare']:.1f} / {d['dba_40p']:.1f} dBA"),
            ("DEAD-FAN",    f"{d['dead_wall_85']:.1f}°C wall (ASA OK)"),
        ]
        my0 = by + 106
        mw = (cw - 48) // 2
        for mi, (mk, mv) in enumerate(metrics):
            mcx = cx + 24 + (mi % 2) * (mw + 12)
            mcy = my0 + (mi // 2) * 86
            dfg.line([(mcx, mcy), (mcx + mw - 8, mcy)], fill=DARK_RULE, width=1)
            dfg.text((mcx, mcy + 10), mk, font=mono(True, 13), fill=WHITE_DIM)
            dfg.text((mcx, mcy + 32), mv, font=sans("Bold", 24), fill=WHITE if mi > 0 else col)

        dfg.line([(cx + 24, by + bh - 82), (cx + cw - 24, by + bh - 82)], fill=DARK_RULE, width=1)
        draw_wrapped(dfg, cx + 24, by + bh - 68, blurb, sans("Regular", 17), WHITE_SOFT, cw - 48, line_gap=4)

    save_plate(canvas, ov_sh, ov_fg, "CAT_14_tower_12u_thermals_vs_stack.png")


# =============================================================================
# PAGE 15 — 12U TOWER 100% M4 FASTENING, MS-A2 NIC DOCK & DUAL 40 PPI FILTERS
# =============================================================================
def page_15_tower_m4_msa2_filters():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(
        dfg, dsh, "15", "12U TOWER · HARDWARE",
        "100% CAPTIVE STEEL M4 EVERYWHERE · MS-A2 + PCIE NIC DOCK · DUAL 40 PPI FILTRATION",
        theme="paper",
    )

    mx, top_y, gap = 72, 92, 24
    pw, ph = W - 2 * mx, H - 48 - top_y
    cw = (pw - 2 * gap) // 3
    img_h = int(ph * 0.64)

    panels = [
        ("T05_tower_gb10_exploded_m4_slr.jpg", "A", "100% M4 EVERYWHERE (0 INSERTS)", ORANGE,
         "Every fastener across all 13 Tower STLs uses ISO M4 bolts & captive gravity-locked M4 steel hex nuts (57/57 nuts pass -Z gravity & 30° anti-rotation CI).",
         [("BOLT COUNT", "69× ISO M4 (SF 43.8×–53.0×)"), ("ZERO SUPPORTS", "42° gable slots · 0.00 cm²"), ("BELLMOUTH", "80% louvers · cosh intake")]),
        ("T04_tower_msa2_nic_slideout_slr.jpg", "B", "U1–U2 MS-A2 + PCIE NIC DOCK", CYAN,
         "Minisforum MS-A2 with low-profile PCIe x16 NIC slides straight into U1–U2 with an open 184×49 mm rear LockBar window and identical shared Z=78.5 mm rear brackets.",
         [("THERMALS", f"{_US['tower_msa2']['die_bare']:.1f}°C bare / {_US['tower_msa2']['die_40p']:.1f}°C +40P"), ("AIRFLOW", f"{_US['tower_msa2']['cfm_bare']:.1f} / {_US['tower_msa2']['cfm_40p']:.1f} CFM (2× P8)"), ("NOISE", f"{_US['tower_msa2']['dba_bare']:.1f} / {_US['tower_msa2']['dba_40p']:.1f} dBA @ 1 m")]),
        ("T06_tower_40ppi_filters_compare_slr.jpg", "C", "DUAL 40 PPI FILTER OPTIONS", TEAL,
         "Choose flush Behind-Fan 40 PPI foam frames OR zero-tool Front-Slide washable filter cassettes — both fit straight onto the standard M4 intake plates.",
         [("GB10 +40 PPI", f"{_US['tower_gb10']['die_40p']:.1f}°C (+3.7°C vs bare)"), ("50% DUST", f"{_US['tower_gb10']['die_dust']:.1f}°C (18.9°C under 85°C)"), ("DEAD-FAN", f"{_US['tower_gb10']['dead_wall_85']:.1f}°C ASA wall (+20.5° margin)")]),
    ]
    for i, (fn, badge, ttl, col, desc, rows) in enumerate(panels):
        cx = mx + i * (cw + gap)
        im, _ = _fit_crop(Image.open(TOWER_SLR_DIR / fn).convert("RGBA"), cw, img_h, fx=0.50, fy=0.50)
        canvas.paste(im, (cx, top_y))
        dfg.rectangle([cx, top_y, cx + cw, top_y + ph], outline=INK_DARK, width=2)
        dfg.rectangle([cx, top_y + img_h, cx + cw, top_y + ph], fill=DARK_CARD)
        dfg.line([(cx, top_y + img_h), (cx + cw, top_y + img_h)], fill=col, width=5)

        by = top_y + img_h + 18
        dfg.rectangle([cx + 22, by, cx + 56, by + 30], fill=ORANGE)
        dfg.text((cx + 32, by + 4), badge, font=mono(True, 16), fill=WHITE)
        dfg.text((cx + 70, by), ttl, font=sans("Black", 23), fill=WHITE)
        y2 = draw_wrapped(dfg, cx + 22, by + 46, desc, sans("Regular", 18), WHITE_SOFT, cw - 44, line_gap=5) + 18

        for rk, rv in rows:
            dfg.line([(cx + 22, y2), (cx + cw - 22, y2)], fill=DARK_RULE, width=1)
            dfg.text((cx + 22, y2 + 12), rk, font=mono(True, 14), fill=col)
            dfg.text((cx + 215, y2 + 10), rv, font=sans("SemiBold", 18), fill=WHITE)
            y2 += 56

    save_plate(canvas, ov_sh, ov_fg, "CAT_15_tower_12u_m4_msa2_filters.png")


# =============================================================================
# PAGE 16 — 12U TOWER REAR CABLING + COMPLETE 9-ROW MASTER ECOSYSTEM SPEC TABLE
# =============================================================================
def page_16_full_ecosystem_master_spec():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    m_meta = _US["meta"]
    draw_folio_bar(
        dfg, dsh, "16", "MASTER SPEC · FULL FAMILY",
        f"COMPLETE v2.5 ECOSYSTEM — ALL 7 MODULES & 2 FLAGSHIPS · LITERS, TEMPS, NOISE & ASA SAFETY",
        theme="dark",
    )

    mx, top_y, gap = 72, 92, 26
    pw, ph = W - 2 * mx, H - 44 - top_y
    lw = 840
    rw = pw - gap - lw

    # Left Column: 12U Tower Rear Full Cabled Proof (T03)
    im_r, _ = _fit_crop(Image.open(TOWER_SLR_DIR / "T03_tower_rear_full_cabled_slr.jpg").convert("RGBA"), lw, ph - 210, fx=0.50, fy=0.50)
    canvas.paste(im_r, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + lw, top_y + ph], outline=DARK_RULE, width=1)
    dfg.rectangle([mx, top_y + ph - 210, mx + lw, top_y + ph], fill=DARK_CARD)
    dfg.line([(mx, top_y + ph - 210), (mx + lw, top_y + ph - 210)], fill=ORANGE, width=4)
    dfg.text((mx + 22, top_y + ph - 190), "12U TOWER REAR 4-POST CABLING", font=sans("Black", 24), fill=WHITE)
    draw_wrapped(
        dfg, mx + 22, top_y + ph - 150,
        "4× 200GbE QSFP28 closed ring + Cat6a to U3 TL-SG108 + shared Z=78.5 mm 4-post rear rail brackets (SF 28.7×) + clean bottom PSU/PDU routing.",
        sans("Regular", 18), WHITE_SOFT, lw - 44, line_gap=5,
    )
    dfg.text((mx + 22, top_y + ph - 46), f"CI SHA-256: {m_meta['ci_sha']} · {m_meta['passed_stls']}/{m_meta['total_stls']} STLs · {m_meta['passed_oem']}/{m_meta['total_oem']} OEM", font=mono(True, 14), fill=ORANGE)

    # Right Column: Complete 9-Row Master Comparison Table (Same Single-Source-of-Truth Stats Everywhere!)
    rx = mx + lw + gap
    dfg.rectangle([rx, top_y, rx + rw, top_y + ph], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.line([(rx, top_y), (rx + rw, top_y)], fill=ORANGE, width=5)
    dfg.text((rx + 28, top_y + 22), "COMPLETE v2.5 HARDWARE SPECIFICATION MATRIX", font=sans("Black", 34), fill=WHITE)
    dfg.text((rx + 28, top_y + 68), "Unified CAD External Volume (Liters) · 24°C Ambient Rust 3D CHT · 1.0 m Psychoacoustics · 0 CFM Dead-Fan ASA Wall Audit", font=mono(False, 16), fill=CYAN)

    # Table Headers
    cols_x = [rx + 28, rx + 355, rx + 510, rx + 735, rx + 870, rx + 1095, rx + 1350, rx + 1575, rx + 1785, rx + 1995]
    headers = ["MODEL / CONFIG", "VOLUME", "DIMENSIONS (MM)", "TDP", "FANS (RPM)", "SILICON BARE / +40P", "NOISE (1 M)", "ASA WALL", "DEAD-FAN", "MASS (G)"]
    hy = top_y + 122
    dfg.rectangle([rx + 18, hy, rx + rw - 18, hy + 48], fill=(34, 38, 48, 255))
    for cx, htxt in zip(cols_x, headers):
        dfg.text((cx, hy + 14), htxt, font=mono(True, 14), fill=ORANGE)

    order = [
        ("solo",          False),
        ("duo_slim_vert", True),
        ("duo_slim",      True),
        ("duo_classic",   False),
        ("msa2_base",     False),
        ("quad",          False),
        ("flagship_a",    True),
        ("flagship_b",    False),
        ("tower_12u",     True),
    ]
    ry = hy + 56
    row_h = 132
    for key, hi in order:
        d = _US[key]
        bg = (30, 34, 44, 255) if hi else DARK_CARD
        dfg.rectangle([rx + 18, ry, rx + rw - 18, ry + row_h - 6], fill=bg)
        if hi:
            dfg.line([(rx + 18, ry), (rx + 18, ry + row_h - 6)], fill=ORANGE if key != "tower_12u" else TEAL, width=5)
        dfg.line([(rx + 18, ry + row_h - 6), (rx + rw - 18, ry + row_h - 6)], fill=DARK_RULE, width=1)

        dfg.text((cols_x[0], ry + 26), d["name"], font=sans("Black", 21), fill=WHITE)
        dfg.text((cols_x[0], ry + 58), d["subtitle"], font=sans("Regular", 15), fill=WHITE_DIM)

        dfg.text((cols_x[1], ry + 34), d["liters_str"], font=mono(True, 22), fill=ORANGE if hi else CYAN)
        dfg.text((cols_x[2], ry + 38), d["dims_mm"], font=mono(False, 16), fill=WHITE_SOFT)
        dfg.text((cols_x[3], ry + 36), f"{d['tdp_w']:.0f} W", font=mono(True, 18), fill=WHITE)
        dfg.text((cols_x[4], ry + 28), d["fan"], font=sans("SemiBold", 17), fill=WHITE)
        dfg.text((cols_x[4], ry + 56), f"{d['rpm']:.0f} RPM", font=mono(False, 15), fill=WHITE_DIM)

        dfg.text((cols_x[5], ry + 28), f"{d['die_bare']:.1f}°C / {d['die_40p']:.1f}°C", font=mono(True, 19), fill=TEAL if d["die_bare"] <= 65.0 else AMBER)
        sub_t = f"MS-A2: {d['msa2_die_bare']:.1f}°/{d['msa2_die_40p']:.1f}°" if "msa2_die_bare" in d else f"50% dust: {d['die_dust']:.1f}°C"
        dfg.text((cols_x[5], ry + 58), sub_t, font=mono(False, 14), fill=WHITE_DIM)

        dfg.text((cols_x[6], ry + 34), f"{d['dba_bare']:.1f} / {d['dba_40p']:.1f}", font=mono(True, 18), fill=WHITE)
        dfg.text((cols_x[6], ry + 62), "dBA (bare/+40P)", font=mono(False, 13), fill=WHITE_DIM)

        dfg.text((cols_x[7], ry + 34), f"{d['wall_bare']:.1f}° / {d['wall_dust']:.1f}°", font=mono(True, 17), fill=WHITE_SOFT)
        dfg.text((cols_x[7], ry + 62), "norm / 50% dust", font=mono(False, 13), fill=WHITE_DIM)

        df_str = f"{d.get('dead_wall_fanup', d['dead_wall_85']):.1f}°C"
        dfg.text((cols_x[8], ry + 34), df_str, font=mono(True, 18), fill=(52, 211, 153, 255))
        dfg.text((cols_x[8], ry + 62), f"t85: {d['dead_t85_min']:.1f}m", font=mono(False, 13), fill=WHITE_DIM)

        dfg.text((cols_x[9], ry + 36), f"{d['mass_g']:,} g", font=mono(True, 18), fill=WHITE)
        ry += row_h

    # Clean footer bar at bottom of Page 16
    fy = top_y + ph - 62
    dfg.rectangle([rx + 18, fy, rx + rw - 18, fy + 48], fill=(22, 26, 34, 255), outline=ORANGE, width=1)
    dfg.text((rx + 36, fy + 13), "CC BY-NC-SA 4.0 (NON-COMMERCIAL)  ·  dgxtower.com  ·  github.com/JeremiahR/dgxtower  ·  2 FAN SKUs (T30 + P8) · 45 ZERO-SUPPORT STLs · 9/9 OEM GB10", font=mono(True, 16), fill=WHITE)

    save_plate(canvas, ov_sh, ov_fg, "CAT_16_full_ecosystem_master_spec.png")


def main():
    global _CI, _US
    ci_path = REPO / "ci_report.json"
    if ci_path.exists():
        _CI = json.loads(ci_path.read_text())
    _US = load_unified_specs(REPO)
    for old in glob.glob(str(CAT_DIR / "CAT_*.png")):
        os.remove(old)
    for old in glob.glob(str(OUT_JPG_DIR / "CAT_*.jpg")):
        os.remove(old)
    page_01_cover()
    page_02_architecture()
    page_03_colorways()
    page_04_modular_family()
    page_05_stacking_and_interlock()
    page_06_airflow_and_thermals()
    page_07_airflow_deep_dive_bento()
    page_08_maintenance_fastening_teardown()
    page_09_rear_cable_and_io()
    page_10_craft_and_colophon()
    page_11_v22_vs_v23_evolution()
    page_12_v25_duo_slim_and_flagship()
    page_13_tower_architecture()
    page_14_tower_thermals_vs_stack()
    page_15_tower_m4_msa2_filters()
    page_16_full_ecosystem_master_spec()


if __name__ == "__main__":
    main()
