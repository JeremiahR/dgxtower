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
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SLR_DIR = "/home/jeremiah/code/msa2frame/desktop_dual_spark/renders/gallery_20_slr"
CAT_DIR = os.path.join(SLR_DIR, "catalog")
os.makedirs(CAT_DIR, exist_ok=True)

W, H = 3200, 1800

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


def draw_folio_bar(dfg, dsh, page_num: str, section: str, title: str, theme: str = "dark", right_text: str = "DGX STACK · 10-PAGE MONOGRAPH"):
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
        dsh.text((tx + 2, my + 3), f"{page_num} / 10  —  ", font=f_num, fill=SHADOW)
    dfg.text((tx, my + 1), f"{page_num} / 10  —  ", font=f_num, fill=ORANGE if theme == "paper" else WHITE)
    tx2 = tx + int(dfg.textlength(f"{page_num} / 10  —  ", font=f_num))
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
    dst = os.path.join(CAT_DIR, dst_name)
    out.save(dst, optimize=False)
    print(f"[10P MONOGRAPH] {dst}")


def load_slr(name):
    return Image.open(os.path.join(SLR_DIR, name)).convert("RGBA")


# =============================================================================
# PAGE 01 — COVER & WIDE DESK REVEAL (SLR 10)
# =============================================================================
def page_01_cover():
    base = add_edge_vignette(load_slr("10_hero_wide_penthouse_workspace_slr.png"), top_h=340, bot_h=360, top_alpha=185, bot_alpha=225)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    draw_tracked(dfg, 92, 54, "EDITION 02  ·  OPEN-HARDWARE DESKTOP COMPUTE MONOGRAPH", mono(True, 19), ORANGE, tracking=2)
    rt = "ZERO-SUPPORT 3D PRINTED ARCHITECTURE  ·  2026"
    rw = int(dfg.textlength(rt, font=mono(False, 18)))
    dfg.text((W - 92 - rw, 56), rt, font=mono(False, 18), fill=WHITE_SOFT)
    dfg.line([(92, 92), (W - 92, 92)], fill=(255, 255, 255, 110), width=1)

    dsh.text((92, 108), "DGX STACK", font=sans("Black", 172), fill=(0, 0, 0, 175))
    dfg.text((88, 104), "DGX STACK", font=sans("Black", 172), fill=WHITE)

    dfg.rectangle([W - 350, 128, W - 92, 232], fill=(14, 16, 22, 182), outline=(255, 255, 255, 145), width=1)
    dfg.text((W - 328, 142), "PAGES 01 — 10", font=mono(True, 18), fill=ORANGE)
    dfg.text((W - 328, 172), "SOLO · DUO · QUAD", font=mono(False, 16), fill=WHITE)
    dfg.text((W - 328, 198), "MS-A2 + SWITCH", font=mono(False, 16), fill=WHITE_SOFT)

    dfg.line([(92, H - 246), (W - 92, H - 246)], fill=(255, 255, 255, 115), width=1)
    dfg.line([(92, H - 246), (420, H - 246)], fill=ORANGE, width=4)
    dsh.text((94, H - 220), "750 W ON A DESK. 23.2 DBA.", font=sans("ExtraBold", 56), fill=SHADOW)
    dfg.text((92, H - 222), "750 W ON A DESK. 23.2 DBA.", font=sans("ExtraBold", 56), fill=WHITE)
    dfg.text((92, H - 148), "Four NVIDIA DGX Sparks, a Ryzen 9 coordinator, and an 8-port switch —", font=serif(True, 30), fill=WHITE_SOFT)
    dfg.text((92, H - 106), "cooled by three Phanteks T30 blowers inside a 246.8 × 236.0 mm zero-support enclosure.", font=serif(True, 30), fill=WHITE_SOFT)

    stats = [("247×236", "MM FOOTPRINT"), ("-17.7°C", "VS SIDE-PULL"), ("0.00 cm²", "SUPPORTS")]
    sx = W - 1100
    for val, lbl in stats:
        dsh.text((sx + 2, H - 208), val, font=sans("Black", 58), fill=SHADOW)
        dfg.text((sx, H - 210), val, font=sans("Black", 58), fill=ORANGE if val.startswith("-") else WHITE)
        dfg.text((sx + 4, H - 134), lbl, font=mono(True, 16), fill=WHITE_SOFT)
        sx += 355

    save_plate(base, ov_sh, ov_fg, "CAT_01_cover_desk_reveal.png")


# =============================================================================
# PAGE 02 — HERO ARCHITECTURE & DIMENSIONS (SLR 02, Warm Paper 70/30)
# =============================================================================
def page_02_architecture():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    split_x = 2160
    photo, cb = _fit_crop(load_slr("02_hero_front_34_desk_slr.png"), split_x, H, fx=0.50, fy=0.52)
    canvas.paste(photo, (0, 0))

    draw_dims(dfg, dsh, 0, 0, split_x, H, [
        (0.371, 0.875, 0.525, 0.892, "236.0 mm D", (0, 28)),
        (0.530, 0.892, 0.646, 0.835, "246.8 mm W", (34, 24)),
        (0.668, 0.232, 0.668, 0.808, "391 mm H",   (70, 0)),
    ], crop_box=cb, font_size=21)
    draw_numbered_pins(dfg, dsh, 0, 0, split_x, H, cb, [
        ("01", 0.468, 0.340),
        ("02", 0.529, 0.300),
        ("03", 0.568, 0.454),
        ("04", 0.478, 0.635),
        ("05", 0.595, 0.695),
    ], radius=21)

    sx, sw = split_x + 76, W - (split_x + 76) - 76
    dfg.line([(split_x, 0), (split_x, H)], fill=ORANGE, width=5)
    dfg.text((sx, 54), "01  ·  ARCHITECTURE", font=mono(True, 17), fill=ORANGE)
    dfg.text((W - 190, 54), "PAGE 02 / 10", font=mono(True, 17), fill=INK_MUTED)
    dfg.line([(sx, 92), (W - 76, 92)], fill=INK_RULE, width=1)

    dfg.text((sx - 6, 110), "01", font=sans("Thin", 144), fill=INK_RULE)
    y = draw_wrapped(dfg, sx, 272, "BUILT FOR THE DESK, NOT THE RACK.", sans("Black", 56), INK_DARK, sw, line_gap=4)
    y = draw_wrapped(dfg, sx, y + 22, "Six devices compressed into a single matte-graphite architectural volume — whisper-quiet beside a studio monitor, printable without a single support.", serif(True, 25), INK_MUTED, sw, line_gap=10)
    dfg.line([(sx, y + 24), (W - 76, y + 24)], fill=INK_RULE, width=1)
    y += 50

    legend = [
        ("01", "MATCHED 120×30 MM T30 APERTURE", "One 3-pack of Phanteks T30-120 cools both Quad & Head-Unit."),
        ("02", "SIGNAL ORANGE RETAINER SEAL",    "4 mm plate with 2 mm recessed fan seat · 0.0% side bypass."),
        ("03", "0.6 MM INTERLOCKING SEAM",       "45° pyramidal feet drop into matching top sockets · 0.0 mm play."),
        ("04", "7.2 MM IEC LOUVER FASCIA",       "Finger-safe slats + tool-free top-loading 40 PPI foam cassette."),
        ("05", "WRAP-AROUND 45° V-GROOVES",      "Continuous horizontal rhythm · prints upright on 250 mm beds."),
    ]
    for num, ttl, desc in legend:
        dfg.rectangle([sx, y + 4, sx + 40, y + 36], fill=ORANGE)
        dfg.text((sx + 9, y + 9), num, font=mono(True, 17), fill=WHITE)
        dfg.text((sx + 56, y + 2), ttl, font=sans("Bold", 21), fill=INK_DARK)
        y = draw_wrapped(dfg, sx + 56, y + 32, desc, sans("Regular", 18), INK_MUTED, sw - 56, line_gap=5) + 22

    by = H - 235
    dfg.rectangle([sx, by, W - 76, H - 64], fill=PAPER_CARD)
    dfg.line([(sx, by), (W - 76, by)], fill=INK_DARK, width=3)
    specs = [("FOOTPRINT", "246.8 × 236.0 mm"), ("STACK HEIGHT", "390.6 mm (15.4 in)"), ("POWER LOAD", "750 W Sustained"), ("FASTENERS", "12× M4×50 · 5× M4×25")]
    for idx, (k, v) in enumerate(specs):
        cx = sx + 24 + (idx % 2) * (sw // 2)
        cy = by + 22 + (idx // 2) * 74
        dfg.text((cx, cy), k, font=mono(True, 14), fill=ORANGE)
        dfg.text((cx, cy + 22), v, font=sans("Bold", 22), fill=INK_DARK)

    save_plate(canvas, ov_sh, ov_fg, "CAT_02_hero_architecture_dims.png")


# =============================================================================
# PAGE 03 — FOUR PRINT-READY COLORWAYS & PANTONE SWATCHES (SLR 01, Warm Paper)
# =============================================================================
def page_03_colorways():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "03", "MATERIAL & FINISH", "FOUR PRINT-READY FILAMENT COLORWAYS", theme="paper")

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
        ("01", "STEALTH BLACK CF",  False, [(26, 28, 33), (22, 24, 28), (236, 86, 20)], "Matte Black PETG-CF body & bezel + Signal Orange retainer"),
        ("02", "TWO-TONE GRAPHITE", True,  [(84, 90, 98), (30, 33, 39), (236, 86, 20)], "Dark Graphite ASA body · Charcoal bezel · Signal Orange seam"),
        ("03", "COOL SLATE GRAY",   False, [(126, 134, 146), (42, 46, 54), (236, 86, 20)], "Medium Slate ASA body · Charcoal bezel · Signal Orange seam"),
        ("04", "ARCTIC WHITE",      False, [(232, 234, 238), (94, 100, 110), (236, 86, 20)], "Matte White ASA body · Graphite bezel · Signal Orange seam"),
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
            dfg.text((scx + 6, scy + 68), ["BODY", "FASCIA", "ACCENT"][si], font=mono(False, 12), fill=scol)
        if is_hero:
            dfg.rectangle([cx + cw - 178, cy0 + 26, cx + cw - 24, cy0 + 58], fill=ORANGE)
            dfg.text((cx + cw - 164, cy0 + 32), "HERO EDITION", font=mono(True, 15), fill=WHITE)
        dfg.text((cx + 28, cy0 + 132), f"{num}  ·  {name}", font=sans("ExtraBold", 25), fill=tcol)
        draw_wrapped(dfg, cx + 28, cy0 + 172, desc, sans("Regular", 19), scol, cw - 56, line_gap=6)
        dfg.line([(cx + 28, cy1 - 54), (cx + cw - 28, cy1 - 54)], fill=DARK_RULE if is_hero else INK_RULE, width=1)
        dfg.text((cx + 28, cy1 - 40), "QUAD ~1.28 kg  ·  HEAD ~820 g  ·  0.20 mm / 3 WALLS", font=mono(False, 14), fill=ORANGE if is_hero else INK_MUTED)

    save_plate(canvas, ov_sh, ov_fg, "CAT_03_colorways_swatch_spread.png")


# =============================================================================
# PAGE 04 — THE 4 MODULAR BUILDING BLOCKS (SLR 24, Warm Paper 4-Col Matrix)
# =============================================================================
def page_04_modular_family():
    canvas = Image.new("RGBA", (W, H), PAPER_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "04", "MODULAR FAMILY · v2.1", "FIVE INTERLOCKING BUILDING BLOCKS — SHARED 246.8 × 236.0 MM FOOTPRINT", theme="paper")

    px0, py0, pw, ph = 72, 92, W - 144, 1120
    im, cb = _fit_crop(load_slr("24_family_4_modules_lineup_slr.png"), pw, ph, fx=0.50, fy=0.50)
    canvas.paste(im, (px0, py0))
    dfg.rectangle([px0, py0, px0 + pw, py0 + ph], outline=INK_DARK, width=2)
    draw_numbered_pins(dfg, dsh, px0, py0, pw, ph, cb, [
        ("01", 0.195, 0.580),
        ("02", 0.345, 0.568),
        ("03", 0.495, 0.545),
        ("04", 0.648, 0.485),
        ("05", 0.798, 0.545),
    ], radius=21)
    draw_dims(dfg, dsh, px0, py0, pw, ph, [
        (0.130, 0.655, 0.255, 0.655, "247×236 mm", (0, 28)),
        (0.565, 0.405, 0.565, 0.635, "246.6 mm H", (-68, -62)),
        (0.880, 0.488, 0.880, 0.635, "144.0 mm H", (76, 0)),
    ], crop_box=cb, font_size=19)

    cols = [
        ("01", "SOLO 80 / 92",  "1× DGX Spark GB10 (2 fans)", "84 / 96 mm H", "80mm P8 · 92mm NF-A9",   "140 W · 69.4 / 65.0°C", "~600–650 g · 6× M4"),
        ("02", "DUO v2.1",      "2× DGX Spark GB10",          "144.0 mm H",   "1× 140×25 Noctua A14",  "280 W · 61.3°C sim",    "~800 g · 6× M4"),
        ("03", "QUAD v2.1",     "4× DGX Spark GB10",          "246.6 mm H",   "2× 120×30 Phanteks T30","560 W · 66.8°C sim",    "~1.28 kg · 11× M4"),
        ("04", "HEAD-UNIT v2.1","Minisforum MS-A2 + Switch",  "144.0 mm H",   "1× 120×30 Phanteks T30","175 W · 60.3°C sim",    "~820 g · 6× M4"),
    ]
    cy0, cy1, gap = py0 + ph + 26, H - 48, 24
    cw = (pw - 3 * gap) // 4
    for i, (num, title, dev, h_dim, fan, therm, hw) in enumerate(cols):
        cx = px0 + i * (cw + gap)
        dfg.rectangle([cx, cy0, cx + cw, cy1], fill=PAPER_CARD)
        dfg.line([(cx, cy0), (cx + cw, cy0)], fill=ORANGE if i >= 2 else INK_DARK, width=5)
        dfg.rectangle([cx + 22, cy0 + 22, cx + 62, cy0 + 54], fill=ORANGE)
        dfg.text((cx + 26 if i == 0 else cx + 31, cy0 + 27), "1/2" if i == 0 else f"0{i+2}", font=mono(True, 16), fill=WHITE)
        dfg.text((cx + 76, cy0 + 18), title, font=sans("Black", 28), fill=INK_DARK)
        dfg.text((cx + 76, cy0 + 56), dev, font=serif(True, 19), fill=INK_MUTED)
        ry = cy0 + 114
        for rk, rv in [("HEIGHT", h_dim), ("BLOWER", fan), ("THERMAL", therm), ("PRINT / BOM", hw)]:
            dfg.line([(cx + 22, ry), (cx + cw - 22, ry)], fill=INK_RULE, width=1)
            dfg.text((cx + 22, ry + 14), rk, font=mono(True, 14), fill=ORANGE)
            dfg.text((cx + 148, ry + 11), rv, font=sans("SemiBold", 19), fill=INK_DARK)
            ry += 56
        dfg.text((cx + 22, cy1 - 42), "BASE: 246.8 × 236.0 MM  ·  45/45 OEM CI PASS", font=mono(False, 13), fill=INK_MUTED)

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

    # Top Full-Width Panoramic Strip: 5 Stacking Configurations (SLR 25)
    th = 830
    im_top, cb_top = _fit_crop(load_slr("25_stacking_configurations_desk_slr.png"), pw, th, fx=0.50, fy=0.49)
    canvas.paste(im_top, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + pw, top_y + th], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, mx, top_y, pw, th, [
        (0.205, 0.525, 0.145, 0.365, "left", "01 · SOLO + SOLO",      "168 mm · 280 W"),
        (0.350, 0.480, 0.305, 0.325, "left", "02 · DUO + SOLO",       "228 mm · 420 W"),
        (0.495, 0.440, 0.460, 0.310, "left", "03 · DUO + DUO",        "288 mm · 560 W · 64°C"),
        (0.645, 0.440, 0.630, 0.350, "left", "04 · DUO + HEAD-UNIT",  "288 mm · 455 W"),
        (0.795, 0.370, 0.720, 0.305, "left", "05 · QUAD + HEAD-UNIT", "391 mm · 750 W · 1× T30 3-Pack"),
    ], crop_box=cb_top, scale=0.84, pill_bg=True)
    draw_dims(dfg, dsh, mx, top_y, pw, th, [
        (0.145, 0.525, 0.145, 0.668, "168 mm", (-46, 0)),
        (0.875, 0.368, 0.875, 0.668, "391 mm H", (60, 0)),
    ], crop_box=cb_top, font_size=18)
    draw_panel_badge(dfg, mx, top_y + th - 44, pw, 44, "A", "FIVE REAL-WORLD INTERLOCKING STACKS", "280 W to 750 W in the exact same 246.8 × 236.0 mm desk footprint")

    # Bottom Row: Left 58% Backlit Interlock Photo (18) + Right 42% 0.0 MM Vector Interlock Engineering Panel!
    by = top_y + th + gap
    bh = H - 48 - by
    lw = int((pw - gap) * 0.58)
    im_bot, cb_bot = _fit_crop(load_slr("18_stacking_hover_interlock_slr.png"), lw, bh, fx=0.48, fy=0.48)
    canvas.paste(im_bot, (mx, by))
    dfg.rectangle([mx, by, mx + lw, by + bh], outline=DARK_RULE, width=1)
    draw_arrows(dfg, dsh, mx, by, lw, bh, [(0.537, 0.488, 0.536, 0.585, "")], crop_box=cb_bot)
    draw_callouts(dfg, dsh, mx, by, lw, bh, [
        (0.340, 0.534, 0.085, 0.440, "left", "SOLID-ROOF FRONT-LEFT SOCKET", "(-98, -192 mm) 100% solid roof"),
        (0.537, 0.468, 0.640, 0.250, "left", "45° PYRAMIDAL FOOT (3.2 MM)",  "Self-supporting · 0 supports"),
        (0.536, 0.605, 0.640, 0.665, "left", "MATCHING 45° TOP SOCKET",      "3.5 mm tapered gravity lock"),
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
    dfg.text((rx + 118, ly_b - 36), "LOWER MODULE ROOF (3.5 MM SOCKET)", font=mono(True, 15), fill=WHITE)
    dfg.text((rx + rw - 285, ly_t + 30), "3.5 mm POCKET", font=mono(True, 15), fill=CYAN)

    # Bottom mini spec bar inside right card
    sy = dy1 + 26
    for i, (k, v) in enumerate([("SEAM REVEAL", "0.6 mm Shadow Line"), ("PRINT ANGLE", "45° Zero Supports"), ("UNSTACKED", "Runs Side-by-Side Too")]):
        bx = rx + 36 + i * ((rw - 72) // 3)
        dfg.text((bx, sy), k, font=mono(True, 14), fill=ORANGE)
        dfg.text((bx, sy + 24), v, font=sans("Bold", 20), fill=WHITE)
    dfg.text((rx + 36, by + bh - 44), "TWIN 0.85 MM × 45° PERIMETER CHAMFERS CREATE A CRISP HORIZONTAL REVEAL", font=mono(False, 13), fill=WHITE_DIM)

    save_plate(canvas, ov_sh, ov_fg, "CAT_05_stacking_and_interlock.png")


# =============================================================================
# PAGE 06 — INTERNAL AIRFLOW I: VERTICAL CUTAWAY & 3D CHT THERMAL CHART (SLR 21)
# =============================================================================
def page_06_airflow_and_thermals():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)

    split_x = 2120
    im, cb = _fit_crop(load_slr("21_internal_cutaway_airflow_slr.png"), split_x, H, fx=0.49, fy=0.50)
    canvas.paste(im, (0, 0))

    draw_numbered_pins(dfg, dsh, 0, 0, split_x, H, cb, [
        ("01", 0.418, 0.305),
        ("02", 0.545, 0.245),
        ("03", 0.555, 0.485),
        ("04", 0.545, 0.625),
        ("05", 0.435, 0.745),
    ], radius=22)

    dfg.rectangle([60, 44, 650, 126], fill=(14, 16, 22, 208))
    dfg.line([(60, 44), (60, 126)], fill=CYAN, width=5)
    dfg.text((84, 56), "INTERNAL AIRFLOW I  ·  VERTICAL CUTAWAY", font=mono(True, 17), fill=CYAN)
    dfg.text((84, 84), "Pressurized Co-Flow Across All 6 Compute Devices", font=sans("SemiBold", 21), fill=WHITE)

    sx, sw = split_x + 68, W - (split_x + 68) - 68
    dfg.line([(split_x, 0), (split_x, H)], fill=CYAN, width=5)
    dfg.text((sx, 54), "AIRFLOW & 3D CHT THERMALS", font=mono(True, 17), fill=CYAN)
    dfg.text((W - 190, 54), "PAGE 06 / 10", font=mono(True, 17), fill=WHITE_DIM)
    dfg.line([(sx, 92), (W - 68, 92)], fill=DARK_RULE, width=1)

    dfg.text((sx, 118), "-22.9°C", font=sans("Black", 122), fill=ORANGE)
    dfg.text((sx + 4, 248), "v2.1 100-GEN AERO REDUCTION VS SIDE-PULL DUCT", font=mono(True, 16), fill=WHITE_SOFT)

    cy = 314
    dfg.rectangle([sx, cy, W - 68, cy + 510], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.text((sx + 26, cy + 22), "v2.1 100-GEN 3D CHT PEAK DIE TEMP  (24°C AMBIENT)", font=mono(True, 15), fill=CYAN)
    chart = [
        ("Conventional Side-Pull Duct", 89.7, CRIMSON, "BASELINE"),
        ("Quad 4× GB10 (+40 PPI Foam)", 69.7, AMBER,   "560 W · 69.5 CFM"),
        ("Quad 4× GB10 (v2.1 Bare)",    66.8, ORANGE,  "560 W · 0.44°C spread"),
        ("Duo 2× GB10 (v2.1 140mm)",    61.3, CYAN,    "280 W · 0.00°C spread"),
        ("MS-A2 + Switch Head (v2.1)",  60.3, TEAL,    "175 W · 78% Bay-1 weir"),
    ]
    by, bmw = cy + 72, sw - 52
    for lbl, temp, col, sub in chart:
        dfg.text((sx + 26, by), lbl, font=sans("SemiBold", 20), fill=WHITE)
        ts = f"{temp:.1f}°C"
        dfg.text((W - 94 - int(dfg.textlength(ts, font=mono(True, 21))), by - 2), ts, font=mono(True, 21), fill=col)
        dfg.rectangle([sx + 26, by + 32, sx + 26 + bmw, by + 54], fill=(38, 42, 52, 255))
        frac = max(0.08, min(1.0, (temp - 40.0) / 55.0))
        dfg.rectangle([sx + 26, by + 32, sx + 26 + int(bmw * frac), by + 54], fill=col)
        dfg.text((sx + 34, by + 35), sub, font=mono(True, 13), fill=(16, 18, 24, 255))
        by += 84

    ly = cy + 548
    for num, ttl, desc in [
        ("01", "6× GRADUATED 90° TURNING VANES",  "100-gen GA aero · -5.3°C Quad · -5.2°C MS-A2"),
        ("02", "GRADUATED THROAT METERING",       "Balances 4× Quad bays from 7.14°C -> 0.44°C spread"),
        ("03", "100% AIRTIGHT REAR PLENUM",       "Eliminates 25.3% empty-remote leak (external clip)"),
        ("04", "LOW-DRAG 1.0 MM V-CHEVRONS",      "Maximizes static CFM while scrubbing boundary layer"),
        ("05", "OPTIONAL SOLO 92MM UPGRADE",      "96 mm H · Noctua NF-A9 · 65.0°C sim @ 19.9 dBA"),
    ]:
        dfg.rectangle([sx, ly + 4, sx + 40, ly + 36], fill=ORANGE)
        dfg.text((sx + 9, ly + 9), num, font=mono(True, 17), fill=WHITE)
        dfg.text((sx + 56, ly + 2), ttl, font=sans("Bold", 20), fill=WHITE)
        ly = draw_wrapped(dfg, sx + 56, ly + 30, desc, sans("Regular", 17), WHITE_SOFT, sw - 56, line_gap=4) + 20

    dfg.text((sx, H - 56), "* All thermal figures are coupled 3D CHT simulations @ 24°C ambient.", font=mono(False, 14), fill=WHITE_DIM)
    save_plate(canvas, ov_sh, ov_fg, "CAT_06_airflow_and_thermals.png")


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
    draw_callouts(dfg, dsh, mx, top_y, w1, th, [
        (0.525, 0.265, 0.655, 0.165, "left",  "SWITCH + ORANGE TRAY", "22 mm weir -> 78% Bay 1"),
        (0.465, 0.355, 0.305, 0.285, "right", "MS-A2 PLENUM v2.1",    "60.3°C sim · 175 W"),
        (0.625, 0.560, 0.660, 0.485, "left",  "58°C EXHAUST PLUMES",  "3-lane hooked rear gate"),
        (0.460, 0.620, 0.305, 0.625, "right", "4× GB10 BAYS (560 W)", "66.8°C · 0.44°C spread"),
    ], crop_box=cb1, scale=0.78, pill_bg=True)
    draw_panel_badge(dfg, mx, top_y + th - 44, w1, 44, "A", "INTERNAL AIRFLOW II — REAR EXHAUST CUTAWAY", "Segmented baffles + 3-lane top-to-bottom channels")

    # Top-Right (48%): Internal Airflow III — Horizontal Section A–A (SLR 28)
    rx = mx + w1 + gap
    w2 = W - mx - rx
    im2, cb2 = _fit_crop(load_slr("28_internal_airflow_topdown_section_slr.png"), w2, th, fx=0.49, fy=0.50)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + w2, top_y + th], outline=DARK_RULE, width=1)
    # Blueprint Stamp
    dfg.rectangle([rx + w2 - 340, top_y + 20, rx + w2 - 20, top_y + 92], fill=(14, 16, 22, 215), outline=CYAN, width=2)
    dfg.text((rx + w2 - 322, top_y + 32), "SECTION A–A // Z = 59.5 MM", font=mono(True, 15), fill=CYAN)
    dfg.text((rx + w2 - 322, top_y + 58), "v2.1 AIRTIGHT PLENUM & 6 VANES", font=mono(False, 13), fill=WHITE_SOFT)
    draw_callouts(dfg, dsh, rx, top_y, w2, th, [
        (0.365, 0.665, 0.275, 0.495, "right", "24°C T30 INTAKE",    "40 PPI + Retainer"),
        (0.355, 0.465, 0.295, 0.240, "right", "AIRTIGHT REAR CHEEK","0.0% empty-remote leak"),
        (0.620, 0.545, 0.675, 0.665, "left",  "6× TURNING VANES",   "-22.9°C v2.1 gain"),
        (0.495, 0.255, 0.655, 0.260, "left",  "55°C REAR EXIT",     "Hooked 3-lane gate"),
    ], crop_box=cb2, scale=0.78, pill_bg=True)
    draw_panel_badge(dfg, rx, top_y + th - 44, w2, 44, "B", "INTERNAL AIRFLOW III — HORIZONTAL SECTION A–A", "6× graduated vanes & sealed rear plenum")

    # Bottom Row: Left 62% Open Fan-Plenum Photo (SLR 22) + Right 38% 3×120 Fan & Filter Telemetry Card!
    by = top_y + th + gap
    bh = H - 48 - by
    bw1 = int((pw - gap) * 0.62)
    im3, cb3 = _fit_crop(load_slr("22_fan_plenum_intake_view_slr.png"), bw1, bh, fx=0.49, fy=0.47)
    canvas.paste(im3, (mx, by))
    dfg.rectangle([mx, by, mx + bw1, by + bh], outline=DARK_RULE, width=1)
    draw_callouts(dfg, dsh, mx, by, bw1, bh, [
        (0.355, 0.285, 0.220, 0.245, "right", "10.8 MM BEZEL",       "7.2 mm IEC slats"),
        (0.435, 0.345, 0.220, 0.505, "right", "40 PPI FOAM",         "94.5% dust capture"),
        (0.495, 0.285, 0.640, 0.230, "left",  "ORANGE RETAINER",     "2 mm recessed seat"),
        (0.555, 0.355, 0.680, 0.445, "left",  "PHANTEKS T30-120",    "30 mm LCP blower"),
        (0.555, 0.655, 0.680, 0.695, "left",  "45° M4 NUT BOSSES",   "0.00 cm² overhang"),
    ], crop_box=cb3, scale=0.76, pill_bg=True)
    draw_panel_badge(dfg, mx, by + bh - 44, bw1, 44, "C", "OPEN FAN-CHAMBER & FILTRATION STACK-UP", "Bezel · 40 PPI Foam · Orange Retainer · 3× T30 · Captive M4 Bosses")

    bx2 = mx + bw1 + gap
    bw2 = W - mx - bx2
    dfg.rectangle([bx2, by, bx2 + bw2, by + bh], fill=DARK_CARD, outline=DARK_RULE, width=1)
    dfg.line([(bx2, by), (bx2 + bw2, by)], fill=ORANGE, width=4)
    dfg.text((bx2 + 34, by + 24), "3×120", font=sans("Black", 98), fill=WHITE)
    dfg.text((bx2 + 390, by + 38), "ONE T30 3-PACK COOLS ALL 6 DEVICES", font=mono(True, 16), fill=ORANGE)
    draw_wrapped(dfg, bx2 + 390, by + 70, "Matched 120×30 mm apertures across Quad & Head-Unit eliminate mixed fan SKUs and simplify PWM control.", serif(True, 22), WHITE_SOFT, bw2 - 424, line_gap=6)

    ry = by + 218
    for k, v in [
        ("CHAMBER DEPTH",     "30.2 mm (Clears 30 mm T30 & 25 mm Fans)"),
        ("QUAD AIRFLOW",      "82.2 CFM Bare  ·  69.5 CFM +40 PPI Foam"),
        ("HEAD-UNIT AIRFLOW", "62.6 CFM Bare  ·  53.8 CFM +40 PPI Foam"),
        ("FILTER IMPEDANCE",  "5.0 Pa Clean  ·  6.5 Pa @ 50% Dust Load"),
        ("DESK ACOUSTICS",    "23.2–24.7 dBA @ 75% PWM (Noctua NA-FC1)"),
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
        (0.292, 0.565, 0.235, 0.285, "right", "1. SLIDE UP (0 TOOLS)",   "Open-top 8 mm Bezel slot"),
        (0.578, 0.425, 0.720, 0.380, "left",  "ANTI-SUCK ORANGE GRID",   "90%-open Retainer support"),
        (0.468, 0.852, 0.295, 0.840, "right", "2. RINSE & REINSERT",     "Reusable 40 PPI PU foam"),
    ], crop_box=cb1, scale=0.76, pill_bg=True)
    draw_panel_badge(dfg, mx, top_y + th - 44, hw, 44, "A", "TOOL-FREE 40 PPI FILTER CLEANING", "Solo 74² · Head 118² · Duo 134² · Quad 140×234 mm")

    rx = mx + hw + gap
    im2, cb2 = _fit_crop(load_slr("17_macro_exploded_bolts_and_nuts_slr.png"), hw, th, fx=0.48, fy=0.47)
    canvas.paste(im2, (rx, top_y))
    dfg.rectangle([rx, top_y, rx + hw, top_y + th], outline=INK_DARK, width=2)
    draw_callouts(dfg, dsh, rx, top_y, hw, th, [
        (0.125, 0.220, 0.085, 0.140, "left", "01 · M4×50 SHCS",    "48.4 mm steel clamp"),
        (0.282, 0.280, 0.275, 0.140, "left", "02 · 40 PPI FOAM",   "94.5% dust capture"),
        (0.382, 0.310, 0.455, 0.195, "left", "03 · ORANGE SEAL",   "2 mm fan pocket"),
        (0.515, 0.345, 0.655, 0.140, "left", "04 · DUAL T30-120",  "81.2 CFM bare"),
        (0.602, 0.505, 0.665, 0.785, "left", "05 · CAPTIVE NUTS",  "+Y slide-in slots"),
    ], crop_box=cb2, scale=0.74, pill_bg=True)
    draw_panel_badge(dfg, rx, top_y + th - 44, hw, 44, "B", "EXPLODED CAPTIVE M4 HEX-NUT STACK-UP", "Zero heat-set inserts · single 3 mm hex key")

    # Bottom Row: Left 58% Full Tabletop Teardown (16 — Separate Switch & MS-A2!) + Right 42% Warm Paper Clamp Stack-Up Diagram!
    by = top_y + th + gap
    bh = H - 48 - by
    bw1 = int((pw - gap) * 0.58)
    im3, cb3 = _fit_crop(load_slr("16_disassembled_full_tabletop_slr.png"), bw1, bh, fx=0.49, fy=0.52)
    canvas.paste(im3, (mx, by))
    dfg.rectangle([mx, by, mx + bw1, by + bh], outline=INK_DARK, width=2)
    draw_callouts(dfg, dsh, mx, by, bw1, bh, [
        (0.395, 0.380, 0.445, 0.195, "left",  "QUAD BODY (249.8 MM)", "Fits 250 mm bed"),
        (0.605, 0.465, 0.640, 0.255, "left",  "HEAD-UNIT BODY",       "45° stacking feet"),
        (0.752, 0.485, 0.735, 0.365, "left",  "REAR LOCK FRAME",      "188 mm open bay"),
        (0.410, 0.705, 0.310, 0.805, "right", "NA-FC1 + M4 NUTS",     "Steel ISO 4032"),
        (0.540, 0.680, 0.495, 0.805, "right", "ORANGE SWITCH TRAY",   "45° diamond grid"),
        (0.672, 0.685, 0.615, 0.815, "left",  "TL-SG108 SWITCH",      "8-port desktop"),
        (0.795, 0.635, 0.755, 0.725, "left",  "MINISFORUM MS-A2",     "w/ PCIe x16 NIC"),
    ], crop_box=cb3, scale=0.72, pill_bg=True)
    draw_panel_badge(dfg, mx, by + bh - 44, bw1, 44, "C", "COMPLETE ZERO-SUPPORT TABLETOP TEARDOWN", "Separate Switch, Minisforum MS-A2 & Rear Lock Frame")

    # Bottom-Right Warm Paper Clamp Stack-Up & Bolt Schedule Card
    bx2 = mx + bw1 + gap
    bw2 = W - mx - bx2
    dfg.rectangle([bx2, by, bx2 + bw2, by + bh], fill=PAPER_CARD, outline=INK_RULE, width=1)
    dfg.line([(bx2, by), (bx2 + bw2, by)], fill=INK_DARK, width=4)

    dfg.text((bx2 + 32, by + 28), "48.4 MM", font=sans("Black", 72), fill=INK_DARK)
    dfg.text((bx2 + 395, by + 34), "FULL-STEEL CLAMP STACK-UP", font=mono(True, 16), fill=ORANGE)
    draw_wrapped(dfg, bx2 + 395, by + 64, "Every bolt threads strictly into an ISO 4032 steel M4 hex nut dropped into an open-top printed slot.", serif(True, 22), INK_MUTED, bw2 - 427, line_gap=6)

    # Proportional Clamp Bar
    bar_y, bar_h, bar_w = by + 188, 78, bw2 - 64
    segs = [("BEZEL", 10.8, (38, 42, 50, 255), WHITE), ("RET.", 4.0, ORANGE, WHITE), ("30 MM PHANTEKS T30 FRAME", 30.0, (76, 82, 92, 255), WHITE), ("NUT", 3.6, (186, 192, 200, 255), INK_DARK)]
    sx = bx2 + 32
    for nm, mm, col, tc in segs:
        sw = int(bar_w * (mm / 48.4))
        dfg.rectangle([sx, bar_y, sx + sw - 3, bar_y + bar_h], fill=col)
        dfg.text((sx + 8, bar_y + 12), nm, font=mono(True, 13), fill=tc)
        dfg.text((sx + 8, bar_y + 38), f"{mm:.1f}", font=sans("Black", 22 if sw > 120 else 17), fill=tc)
        sx += sw

    # Exact Fastener BOM Table
    ry = bar_y + bar_h + 44
    dfg.text((bx2 + 32, ry - 12), "VERIFIED ISO 4762 FASTENER SCHEDULE", font=mono(True, 15), fill=ORANGE)
    ry += 22
    for k, v in [
        ("SOLO (1× 80 mm)",  "4× M4×45  ·  2× M4×25  ·  6× M4 Hex Nuts"),
        ("DUO (1× 140 mm)",  "4× M4×45  ·  2× M4×25  ·  6× M4 Hex Nuts"),
        ("QUAD (2× 120 T30)","8× M4×50  ·  3× M4×25  ·  11× M4 Hex Nuts"),
        ("HEAD (1× 120 T30)","4× M4×50  ·  2× M4×25  ·  6× M4 Hex Nuts"),
    ]:
        dfg.line([(bx2 + 32, ry), (bx2 + bw2 - 32, ry)], fill=INK_RULE, width=1)
        dfg.text((bx2 + 32, ry + 14), k, font=mono(True, 15), fill=INK_DARK)
        dfg.text((bx2 + 275, ry + 12), v, font=sans("SemiBold", 19), fill=INK_DARK)
        ry += 56
    dfg.text((bx2 + 32, by + bh - 44), "REAR CHEEK: M4×25 SHCS  ·  ZERO HEAT-SET INSERTS  ·  3 MM HEX KEY ONLY", font=mono(True, 14), fill=INK_MUTED)

    save_plate(canvas, ov_sh, ov_fg, "CAT_08_maintenance_fastening_teardown.png")


# =============================================================================
# PAGE 09 — REAR I/O, 3-LANE LOCK GATE & HIDDEN NOCTUA NA-FC1 (SLR 11 + 15 + 13 + 12)
# =============================================================================
def page_09_rear_cable_and_io():
    canvas = Image.new("RGBA", (W, H), DARK_BG)
    ov_fg, ov_sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dfg, dsh = ImageDraw.Draw(ov_fg), ImageDraw.Draw(ov_sh)
    draw_folio_bar(dfg, dsh, "09", "REAR I/O & CABLES · v2.2", "1 CORD OFF THE DESK — RIGID DROP-IN L-HOOK 3-LANE GATE & ZERO-FLEX NA-FC1", theme="dark")

    mx, top_y, gap = 72, 92, 24
    pw, ph = W - 2 * mx, H - 48 - 92

    # Left Column (45% width, full height): Hero Rear 3/4 Integrated Cable Management (11) w/ "1 CORD." Header + 01-07 Pins!
    lw = int((pw - gap) * 0.45)
    im_l, cb_l = _fit_crop(load_slr("11_rear_34_full_cabled_slr.png"), lw, ph - 245, fx=0.52, fy=0.50)
    canvas.paste(im_l, (mx, top_y))
    dfg.rectangle([mx, top_y, mx + lw, top_y + ph], outline=DARK_RULE, width=1)
    draw_numbered_pins(dfg, dsh, mx, top_y, lw, ph - 245, cb_l, [
        ("01", 0.518, 0.200),
        ("02", 0.595, 0.195),
        ("03", 0.595, 0.312),
        ("04", 0.574, 0.455),
        ("05", 0.655, 0.615),
        ("06", 0.494, 0.780),
        ("07", 0.610, 0.720),
    ], radius=19)

    # Compact "1 CORD." Legend Box right under Panel A
    ly0 = top_y + ph - 245
    dfg.rectangle([mx, ly0, mx + lw, top_y + ph], fill=DARK_CARD)
    dfg.line([(mx, ly0), (mx + lw, ly0)], fill=ORANGE, width=3)
    dfg.text((mx + 24, ly0 + 14), "1 CORD.", font=sans("Black", 52), fill=WHITE)
    dfg.text((mx + 265, ly0 + 26), "7 POWER LEADS + UPLINK -> ONE SLEEVED UMBILICAL", font=mono(True, 14), fill=ORANGE)
    dfg.text((mx + 265, ly0 + 50), "Rigid drop-in L-hook 3-lane gate (zero flex, 0.00 cm² overhang) + neat 6.2×6.4 mm PWM notch.", font=sans("Regular", 16), fill=WHITE_SOFT)
    # Two-column numbered key (01..07)
    keys = [
        ("01", "Port-8 Cat6a Uplink"), ("02", "8-Port Switch (Bay 2)"),
        ("03", "MS-A2 + PCIe NIC (Bay 1)"), ("04", "Center Cat6a Channel"),
        ("05", "Zero-Flex Slide-On NA-FC1"), ("06", "Right Power Trunk + Exit"),
        ("07", "200GbE QSFP28 Raceway"),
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
        (0.585, 0.285, 0.680, 0.145, "left",  "6.2×6.4 MM PWM NOTCH", "Tight 4-pin groove · 0% leak"),
        (0.520, 0.480, 0.395, 0.250, "right", "SLIDE-ON NA-FC1",      "Zero-flex drop-in clip"),
        (0.576, 0.505, 0.680, 0.365, "left",  "ROTARY DIAL",          "Fingertip rear access"),
        (0.742, 0.510, 0.680, 0.675, "left",  "CAPTIVE M4 SLOT",      "0.00 cm² overhang"),
    ], crop_box=cb_r2, scale=0.72, pill_bg=True)
    draw_panel_badge(dfg, rx, rby + rbh - 44, rbw, 44, "C", "ZERO-FLEX NA-FC1 CLIP & 6.2×6.4 MM PWM NOTCH", "")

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
        (0.596, 0.220, 0.305, 0.145, "left", "BEZEL (+X FLAT LAYERS)",       "0.20 mm strata along 10.8 mm wall"),
        (0.625, 0.320, 0.670, 0.145, "left", "ORANGE RETAINER (+X FLAT)",    "4 mm strata flush with Bezel"),
        (0.735, 0.485, 0.665, 0.375, "left", "45° PYRAMIDAL FOOT TERRACES",  "Self-supporting stepped contours"),
        (0.745, 0.745, 0.665, 0.775, "left", "BODY (+Y UPRIGHT LAYERS)",     "Vertical grain crosses 7.2 mm grooves"),
        (0.435, 0.745, 0.305, 0.855, "left", "TEXTURED PEI FRONT FACE",      "Face-down print · matte · 0 bridges"),
    ], crop_box=cb, scale=0.82, pill_bg=True)

    # Right Warm Archival Paper Monograph Colophon & Rust CI Scorecard
    sx, sw = split_x + 80, W - (split_x + 80) - 80
    dfg.line([(split_x, 0), (split_x, H)], fill=ORANGE, width=6)

    dfg.text((sx, 54), "COLOPHON  ·  HONEST MANUFACTURING", font=mono(True, 17), fill=ORANGE)
    dfg.text((W - 196, 54), "PAGE 10 / 10", font=mono(True, 17), fill=INK_MUTED)
    dfg.line([(sx, 92), (W - 80, 92)], fill=INK_RULE, width=1)

    dfg.text((sx, 120), "DGX STACK", font=sans("Black", 96), fill=INK_DARK)
    dfg.text((sx + 4, 236), "ZERO SUPPORTS · PERPENDICULAR LAYER CRAFT · RUST CI", font=mono(True, 17), fill=INK_MUTED)
    y = draw_wrapped(dfg, sx, 286, "Instead of hiding 3D-printed layer lines, DGX Stack orchestrates them — +X flat bezel strata meeting +Y upright body micro-grain and 45° stepped pyramidal feet. Every STL is mechanically verified at 0.20 mm slice height.", serif(True, 25), INK_DARK, sw, line_gap=10)

    cards = [
        ("35 / 35", "STLS PASS ZERO-SUPPORT CI",  "0.20 mm Rust dgx-ci · 0 islands · 0 cantilevers"),
        ("45 / 45", "OEM PARTNER MATRIX PASS",    "5 GB10 Enclosures × 9 OEM SKUs · 0 collisions"),
        ("5 / 5",   "HOOK LOCK & CABLE-FLOW CI",  "45° snap-hooks + 3-lane top-to-bottom trunks"),
        ("7 / 7",   "3D CHT & AIRTIGHT PLENUM",   "99.3–100.0% continuity · 0.3–0.8% leak"),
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
        ("PRINT BED FIT",    "Max 249.8 mm · Fits Every 250 × 250 mm CoreXY Bed"),
        ("RECOMMENDED FANS", "T30-120 (Quad/Head) · A14 (Duo) · P8 / NF-A9 (Solo)"),
        ("FILTER MEDIA",     "40 PPI Washable Open-Cell PU Foam (8–10 mm) · Tool-Free Top Load"),
        ("OPEN HARDWARE",    "github.com/JeremiahR/dgxtower  ·  dgxtower.com"),
    ]:
        dfg.text((sx, ry), k, font=mono(True, 15), fill=ORANGE)
        dfg.text((sx + 240, ry - 2), v, font=sans("SemiBold", 20), fill=INK_DARK)
        ry += 56
        dfg.line([(sx, ry - 16), (W - 80, ry - 16)], fill=INK_RULE, width=1)

    save_plate(canvas, ov_sh, ov_fg, "CAT_10_craft_and_colophon.png")


def main():
    for old in glob.glob(os.path.join(CAT_DIR, "CAT_*.png")):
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


if __name__ == "__main__":
    main()
