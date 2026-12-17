#!/usr/bin/env python3
"""Generate self-contained GitHub profile SVGs from profile.json."""

from __future__ import annotations

import base64
import html
import io
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, DejaVu Sans Mono, monospace"
COND = "Arial Narrow, DejaVu Sans Condensed, Liberation Sans Narrow, sans-serif"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def img_to_b64(im: Image.Image, quality: int = 90) -> str:
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_whoami_svg(cfg: dict) -> str:
    theme = cfg["theme"]
    poster_file = ROOT / cfg["poster_path"]
    im = Image.open(poster_file).convert("RGB")
    im_resized = im.resize((580, int(580 * im.height / im.width)), Image.Resampling.LANCZOS)
    b64 = img_to_b64(im_resized, quality=90)

    kw, cls_c, var_c, str_c, punc_c = "#ff7b72", "#ffa657", "#e6edf3", "#a5d6ff", "#c9d1d9"

    def line(x: int, y: int, body: str) -> str:
        return (
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="13.5" '
            f'font-weight="400" fill="{var_c}" xml:space="preserve">{body}</text>'
        )

    def span(fill: str, text: str, weight: str | None = None, dx: int | None = None) -> str:
        w_attr = f' font-weight="{weight}"' if weight else ""
        dx_attr = f' dx="{dx}"' if dx is not None else ""
        return f'<tspan fill="{fill}"{w_attr}{dx_attr}>{esc(text)}</tspan>'

    location_str = cfg["location"]
    show_flag = bool(cfg.get("show_indian_flag", False))
    flag_x = 54 + round((18 + len(location_str) + 1) * 8.05)

    domains = cfg["domains"]
    philosophy = cfg["philosophy"]

    y = 112
    lines = [line(54, y, f'{span(kw, "class")} {span(cls_c, "Vigneshwaran", "600")}{span(punc_c, ":")}')]
    y += 30
    for key, val in [
        ("name", cfg["name"]),
        ("alias", cfg["alias"]),
        ("role", cfg["role"]),
        ("company", cfg["company"]),
    ]:
        pad = " " * max(1, 11 - len(key))
        quoted_val = f'"{val}"'
        lines.append(line(54, y, f'    {span(var_c, key)}{pad}{span(kw, "=")} {span(str_c, quoted_val)}'))
        y += 22

    loc_pad = " " * (11 - len("location"))
    if show_flag:
        loc_open = f'"{location_str} '
        quote_ch = '"'
        lines.append(
            line(
                54,
                y,
                f'    {span(var_c, "location")}{loc_pad}{span(kw, "=")} '
                f'{span(str_c, loc_open)}{span(str_c, quote_ch, dx=16)}',
            )
        )
    else:
        loc_full = f'"{location_str}"'
        lines.append(
            line(
                54,
                y,
                f'    {span(var_c, "location")}{loc_pad}{span(kw, "=")} {span(str_c, loc_full)}',
            )
        )
    flag_y = y - 10
    y += 34

    lines.append(line(54, y, f'    {span(var_c, "domains")}    {span(kw, "=")} {span(punc_c, "[")}'))
    y += 22
    for idx, dom in enumerate(domains):
        comma = span(punc_c, ",") if idx < len(domains) - 1 else ""
        quoted_dom = f'"{dom}"'
        lines.append(line(54, y, f'        {span(str_c, quoted_dom)}{comma}'))
        y += 22
    lines.append(line(54, y, f'    {span(punc_c, "]")}'))
    y += 32

    triple_q = '"""'
    lines.append(line(54, y, f'    {span(var_c, "philosophy")} {span(kw, "=")} {span(str_c, triple_q)}'))
    y += 22
    for idx, pline in enumerate(philosophy):
        prefix = '"' if idx == 0 else " "
        suffix = '"' if idx == len(philosophy) - 1 else ""
        lines.append(line(54, y, f'        {span(str_c, f"{prefix}{pline}{suffix}")}'))
        y += 22
    lines.append(line(54, y, f'    {span(str_c, triple_q)}'))

    card_bottom = max(492, y + 20)
    svg_height = max(550, card_bottom + 58)
    poster_h = svg_height - 50

    flag_svg = ""
    if show_flag:
        flag_svg = f'''
  <g transform="translate({flag_x}, {flag_y})" clip-path="url(#flag-clip)">
    <rect x="0" y="0" width="16" height="3.67" fill="#FF9933" />
    <rect x="0" y="3.67" width="16" height="3.67" fill="#FFFFFF" />
    <rect x="0" y="7.33" width="16" height="3.67" fill="#138808" />
    <circle cx="8" cy="5.5" r="1.45" fill="none" stroke="#000080" stroke-width="0.65" />
    <circle cx="8" cy="5.5" r="0.35" fill="#000080" />
  </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 {svg_height}" width="1024" height="{svg_height}" role="img" aria-label="{esc(cfg["name"])} whoami profile card">
  <defs>
    <clipPath id="poster-clip">
      <rect x="612" y="25" width="388" height="{poster_h}" rx="2" />
    </clipPath>
    <clipPath id="flag-clip">
      <rect x="0" y="0" width="16" height="11" rx="1.5" />
    </clipPath>
  </defs>

  <rect x="1" y="1" width="1022" height="{svg_height - 2}" rx="8" fill="{esc(theme["frame_bg"])}" stroke="{esc(theme["frame_border"])}" stroke-width="2" />

  <g transform="translate(32, 34)">
    <rect x="4" y="0" width="3" height="3" fill="#a371f7"/>
    <rect x="15" y="0" width="3" height="3" fill="#a371f7"/>
    <rect x="7" y="3" width="8" height="3" fill="#a371f7"/>
    <rect x="4" y="6" width="14" height="6" fill="#a371f7"/>
    <rect x="7" y="8" width="3" height="3" fill="#0d141e"/>
    <rect x="12" y="8" width="3" height="3" fill="#0d141e"/>
    <rect x="1" y="9" width="3" height="6" fill="#a371f7"/>
    <rect x="18" y="9" width="3" height="6" fill="#a371f7"/>
    <rect x="4" y="12" width="14" height="3" fill="#a371f7"/>
    <rect x="4" y="15" width="3" height="3" fill="#a371f7"/>
    <rect x="15" y="15" width="3" height="3" fill="#a371f7"/>
    <rect x="7" y="18" width="3" height="2" fill="#a371f7"/>
    <rect x="12" y="18" width="3" height="2" fill="#a371f7"/>
  </g>
  <text x="64" y="51" font-family="{FONT}" font-size="18" font-weight="700" fill="#f0f6fc">{esc(cfg["header"])}</text>

  <rect x="30" y="78" width="566" height="{card_bottom - 78}" rx="10" fill="{esc(theme["card_bg"])}" stroke="{esc(theme["card_border"])}" stroke-width="1.5" />

  {chr(10).join("  " + item for item in lines)}
  {flag_svg}

  <image x="612" y="25" width="388" height="{poster_h}" clip-path="url(#poster-clip)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64}" />
</svg>
'''


def render_cad_field(poster_cfg: dict, field_w: int = 310, field_h: int = 248) -> Image.Image:
    raw = Image.open(ROOT / poster_cfg["source_image"]).convert("L")
    crop_top = int(poster_cfg.get("crop_top_px", 0))
    cropped = raw.crop((0, crop_top, raw.width, raw.height))

    target_w = 278
    target_h = int(target_w * cropped.height / cropped.width)
    up = cropped.resize((target_w, target_h), Image.Resampling.BICUBIC)

    field = Image.new("RGB", (field_w, field_h), (72, 102, 42))
    px_f = field.load()
    random.seed(7)

    angle = math.radians(45)
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    spacing = 5.2
    for y in range(field_h):
        for x in range(field_w):
            u = (x * cos_a - y * sin_a) % spacing
            v = (x * sin_a + y * cos_a) % spacing
            if math.hypot(u - spacing / 2, v - spacing / 2) < 1.2:
                px_f[x, y] = (57, 83, 32)
            elif random.random() < 0.04:
                px_f[x, y] = (82, 114, 50)

    px_u = up.load()
    ox = (field_w - target_w) // 2
    oy = (field_h - target_h) // 2

    def extract_alpha(x: int, y: int) -> float:
        val = px_u[x, y]
        a = max(0.0, min(1.0, (val - 73.5) / 21.0))
        return (a ** 0.72) if a > 0.03 else 0.0

    for pass_shift, fg_col, mult in [(3, (22, 32, 14), 0.65), (0, (238, 232, 208), 1.0)]:
        for y in range(target_h):
            for x in range(target_w):
                a = extract_alpha(x, y) * mult
                tx, ty = ox + x + pass_shift, oy + y + pass_shift
                if a > 0.02 and 0 <= tx < field_w and 0 <= ty < field_h:
                    br, bg, bb = px_f[tx, ty]
                    px_f[tx, ty] = (
                        int(br * (1 - a) + fg_col[0] * a),
                        int(bg * (1 - a) + fg_col[1] * a),
                        int(bb * (1 - a) + fg_col[2] * a),
                    )
    return field


def build_textured_olive_canvas(w: int, h: int, seed: int = 42) -> Image.Image:
    """Create rich dark textured olive-charcoal canvas matching reference mockup."""
    base = Image.new("RGB", (w, h), (44, 58, 32)) # #2c3a20
    random.seed(seed)
    px = base.load()
    # Subtle top-to-bottom natural studio vignette + organic paper grain
    for y in range(h):
        # Slightly brighter slate-olive header region, deeper corners
        v_shift = int(6 * math.sin(math.pi * y / h) - 3)
        if y < 64:
            v_shift += 5
        for x in range(w):
            h_shift = int(4 * math.sin(math.pi * x / w) - 2)
            grain = random.randint(-4, 4) if random.random() < 0.65 else random.randint(-9, 8)
            r = max(24, min(74, 44 + v_shift + h_shift + grain))
            g = max(34, min(92, 58 + v_shift + h_shift + grain))
            b = max(18, min(58, 32 + v_shift + h_shift + grain))
            px[x, y] = (r, g, b)
    return base


def build_poster_card_bitmap(poster_cfg: dict, seed: int = 7) -> Image.Image:
    pw, ph = 346, 366
    fw, fh = 310, 248
    card = Image.new("RGB", (pw, ph), (235, 229, 204)) # #ebe5cc warm cream paper
    random.seed(seed)
    px = card.load()
    for y in range(ph):
        for x in range(pw):
            if random.random() < 0.2:
                d = random.randint(-7, 5)
                r, g, b = px[x, y]
                px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))

    if poster_cfg.get("mode") == "risograph_cad":
        field = render_cad_field(poster_cfg, fw, fh)
    else:
        src = Image.open(ROOT / poster_cfg["source_image"]).convert("RGB")
        field = ImageOps.fit(src, (fw, fh), method=Image.Resampling.LANCZOS)

    card.paste(field, (18, 82))
    draw = ImageDraw.Draw(card)
    for _ in range(220):
        rx = random.randint(0, pw - 1)
        ry = random.randint(0, ph - 1)
        col = (235, 229, 204) if random.random() > 0.35 else (44, 62, 26)
        draw.point((rx, ry), fill=col)
    return card


def build_featured_slices(cfg: dict) -> dict[str, str]:
    W, H = 1000, 500
    ROW1_H = 64
    ROW2_H = H - ROW1_H # 436

    canvas = build_textured_olive_canvas(W, H, seed=99)

    # Poster placements on full 1000x500 canvas (centered in left 500 and right 500)
    pw, ph = 346, 366
    left_px, left_py = 84, 98    # inside left half (x=14..500)
    right_px, right_py = 570, 98 # inside right half (x=500..986)

    # Soft drop shadows baked seamlessly into the textured canvas
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    sdraw.rectangle([left_px + 6, left_py + 8, left_px + pw + 6, left_py + ph + 8], fill=(10, 15, 7, 155))
    sdraw.rectangle([right_px + 6, right_py + 8, right_px + pw + 6, right_py + ph + 8], fill=(10, 15, 7, 155))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=9))

    canvas_rgba = canvas.convert("RGBA")
    canvas_rgba = Image.alpha_composite(canvas_rgba, shadow_layer)
    canvas = canvas_rgba.convert("RGB")

    left_card = build_poster_card_bitmap(cfg["left_poster"], seed=11)
    right_card = build_poster_card_bitmap(cfg["right_poster"], seed=7)
    canvas.paste(left_card, (left_px, left_py))
    canvas.paste(right_card, (right_px, right_py))

    # Slice the raster canvas into 4 seamless regions:
    # 1. Header Left:  (0, 0, 760, 64)
    # 2. Header CTA:   (760, 0, 1000, 64)
    # 3. Body Left:    (0, 64, 500, 500)
    # 4. Body Right:   (500, 64, 1000, 500)
    b64_h_left = img_to_b64(canvas.crop((0, 0, 760, ROW1_H)), quality=92)
    b64_h_cta = img_to_b64(canvas.crop((760, 0, W, ROW1_H)), quality=92)
    b64_b_left = img_to_b64(canvas.crop((0, ROW1_H, 500, H)), quality=92)
    b64_b_right = img_to_b64(canvas.crop((500, ROW1_H, W, H)), quality=92)

    border_col = "#6c7b60"
    cross_col = "#c8d2bf"

    # --- Slice 1: Header Left (760x64) ---
    svg_h_left = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {ROW1_H}" width="760" height="{ROW1_H}" role="img" aria-label="{esc(cfg["section_label"])}">
  <defs>
    <clipPath id="tl-round">
      <path d="M 14,0 L 760,0 L 760,{ROW1_H} L 0,{ROW1_H} L 0,14 A 14,14 0 0 1 14,0 Z"/>
    </clipPath>
  </defs>
  <image x="0" y="0" width="760" height="{ROW1_H}" clip-path="url(#tl-round)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64_h_left}"/>
  <path d="M 1,{ROW1_H} L 1,14 A 13,13 0 0 1 14,1 L 760,1" fill="none" stroke="#455739" stroke-width="1.5"/>
  <!-- Seamless Outer Top/Left Frame + Single Header Divider -->
  <path d="M 14,{ROW1_H} L 14,20 A 8,8 0 0 1 22,12 L 760,12" fill="none" stroke="{border_col}" stroke-width="1.2"/>
  <line x1="14" y1="{ROW1_H - 0.6}" x2="760" y2="{ROW1_H - 0.6}" stroke="{border_col}" stroke-width="1.2"/>
  <rect x="30" y="30" width="9" height="14" fill="#6f8b4e"/>
  <text x="48" y="42" font-family="{FONT}" font-size="14" font-weight="700" fill="#eef3e8" letter-spacing="1.4">{esc(cfg["section_label"])}</text>
  <text x="500" y="42" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#9fb092" letter-spacing="0.8">{esc(cfg["meta"])}</text>
  <line x1="500" y1="57" x2="500" y2="{ROW1_H}" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="494" y1="{ROW1_H - 0.6}" x2="506" y2="{ROW1_H - 0.6}" stroke="{cross_col}" stroke-width="1.3"/>
</svg>
'''

    # --- Slice 2: Header CTA (240x64) ---
    cta_txt = esc(cfg["cta_label"])
    cta_w = max(168, len(cfg["cta_label"]) * 8 + 30)
    cta_x = 210 - cta_w
    svg_h_cta = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 {ROW1_H}" width="240" height="{ROW1_H}" role="img" aria-label="{cta_txt}">
  <defs>
    <clipPath id="tr-round">
      <path d="M 0,0 L 226,0 A 14,14 0 0 1 240,14 L 240,{ROW1_H} L 0,{ROW1_H} Z"/>
    </clipPath>
  </defs>
  <image x="0" y="0" width="240" height="{ROW1_H}" clip-path="url(#tr-round)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64_h_cta}"/>
  <path d="M 0,1 L 226,1 A 13,13 0 0 1 239,14 L 239,{ROW1_H}" fill="none" stroke="#455739" stroke-width="1.5"/>
  <path d="M 0,12 L 218,12 A 8,8 0 0 1 226,20 L 226,{ROW1_H}" fill="none" stroke="{border_col}" stroke-width="1.2"/>
  <line x1="0" y1="{ROW1_H - 0.6}" x2="226" y2="{ROW1_H - 0.6}" stroke="{border_col}" stroke-width="1.2"/>
  <rect x="{cta_x + 2}" y="25" width="{cta_w}" height="28" fill="#151c10" fill-opacity="0.45"/>
  <rect x="{cta_x}" y="23" width="{cta_w}" height="28" fill="#ebe5cc" stroke="#1b2414" stroke-width="1"/>
  <rect x="{cta_x + 3}" y="26" width="{cta_w - 6}" height="22" fill="none" stroke="#b8b093" stroke-width="0.8"/>
  <text x="{cta_x + cta_w / 2:.1f}" y="41" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#141a10" letter-spacing="0.6">{cta_txt}</text>
</svg>
'''

    def poster_text_overlay(p_cfg: dict, px: int, py: int) -> str:
        t_size = float(p_cfg.get("title_size", 32))
        ls = "0.4" if len(p_cfg["title"]) > 18 else "1.5"
        ty = py + (36 if t_size >= 30 else 35)
        cx = px + pw / 2
        return f'''  <text x="{cx:.1f}" y="{ty}" text-anchor="middle" font-family="{COND}" font-size="{t_size}" font-weight="700" fill="#141a10" letter-spacing="{ls}">{esc(p_cfg["title"])}</text>
  <text x="{cx:.1f}" y="{py + 58}" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="#3a5421" letter-spacing="1.8">{esc(p_cfg["subtitle"])}</text>
  <rect x="{px + 18}" y="{py + 82}" width="310" height="248" fill="none" stroke="#1b2611" stroke-width="1.4"/>
  <text x="{px + 18}" y="{py + 350}" font-family="{FONT}" font-size="9.5" font-weight="700" fill="#2d3b1e">{esc(p_cfg["fig_label"])}</text>
  <text x="{px + 328}" y="{py + 350}" text-anchor="end" font-family="{FONT}" font-size="9.5" font-weight="700" fill="#2d3b1e">{esc(p_cfg["footer_right"])}</text>'''

    # --- Slice 3: Body Left (CAFA 6, 500x436) ---
    ly = left_py - ROW1_H # 34
    svg_b_left = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 {ROW2_H}" width="500" height="{ROW2_H}" role="img" aria-label="{esc(cfg["left_poster"]["title"])}">
  <defs>
    <clipPath id="bl-round">
      <path d="M 0,0 L 500,0 L 500,{ROW2_H} L 14,{ROW2_H} A 14,14 0 0 1 0,{ROW2_H - 14} Z"/>
    </clipPath>
  </defs>
  <image x="0" y="0" width="500" height="{ROW2_H}" clip-path="url(#bl-round)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64_b_left}"/>
  <path d="M 1,0 L 1,{ROW2_H - 14} A 13,13 0 0 0 14,{ROW2_H - 1} L 500,{ROW2_H - 1}" fill="none" stroke="#455739" stroke-width="1.5"/>
  <!-- Seamless Left/Bottom Frame + Center Divider -->
  <path d="M 14,0 L 14,{ROW2_H - 22} A 8,8 0 0 0 22,{ROW2_H - 14} L 500,{ROW2_H - 14}" fill="none" stroke="{border_col}" stroke-width="1.2"/>
  <line x1="499.4" y1="0" x2="499.4" y2="{ROW2_H - 14}" stroke="{border_col}" stroke-width="1.2"/>
  <!-- Half crosshairs at center divider -->
  <line x1="494" y1="0.6" x2="500" y2="0.6" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="499.4" y1="0" x2="499.4" y2="7" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="494" y1="211" x2="500" y2="211" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="499.4" y1="205" x2="499.4" y2="217" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="494" y1="{ROW2_H - 14}" x2="500" y2="{ROW2_H - 14}" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="499.4" y1="{ROW2_H - 20}" x2="499.4" y2="{ROW2_H - 8}" stroke="{cross_col}" stroke-width="1.3"/>
{poster_text_overlay(cfg["left_poster"], left_px, ly)}
</svg>
'''

    # --- Slice 4: Body Right (House of Esse, 500x436) ---
    rx = right_px - 500 # 70
    ry = right_py - ROW1_H # 34
    svg_b_right = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 {ROW2_H}" width="500" height="{ROW2_H}" role="img" aria-label="{esc(cfg["right_poster"]["title"])}">
  <defs>
    <clipPath id="br-round">
      <path d="M 0,0 L 500,0 L 500,{ROW2_H - 14} A 14,14 0 0 1 486,{ROW2_H} L 0,{ROW2_H} Z"/>
    </clipPath>
  </defs>
  <image x="0" y="0" width="500" height="{ROW2_H}" clip-path="url(#br-round)" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64_b_right}"/>
  <path d="M 0,{ROW2_H - 1} L 486,{ROW2_H - 1} A 13,13 0 0 0 499,{ROW2_H - 14} L 499,0" fill="none" stroke="#455739" stroke-width="1.5"/>
  <!-- Seamless Right/Bottom Frame + Center Divider -->
  <path d="M 0,{ROW2_H - 14} L 478,{ROW2_H - 14} A 8,8 0 0 0 486,{ROW2_H - 22} L 486,0" fill="none" stroke="{border_col}" stroke-width="1.2"/>
  <line x1="0.6" y1="0" x2="0.6" y2="{ROW2_H - 14}" stroke="{border_col}" stroke-width="1.2"/>
  <!-- Half crosshairs at center divider -->
  <line x1="0" y1="0.6" x2="6" y2="0.6" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="0.6" y1="0" x2="0.6" y2="7" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="0" y1="211" x2="6" y2="211" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="0.6" y1="205" x2="0.6" y2="217" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="0" y1="{ROW2_H - 14}" x2="6" y2="{ROW2_H - 14}" stroke="{cross_col}" stroke-width="1.3"/>
  <line x1="0.6" y1="{ROW2_H - 20}" x2="0.6" y2="{ROW2_H - 8}" stroke="{cross_col}" stroke-width="1.3"/>
{poster_text_overlay(cfg["right_poster"], rx, ry)}
</svg>
'''

    return {
        "featured-header-left.svg": svg_h_left,
        "featured-header-cta.svg": svg_h_cta,
        "featured-left-cafa6.svg": svg_b_left,
        "featured-right-houseofesse.svg": svg_b_right,
    }


def main() -> None:
    cfg = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "whoami-card.svg").write_text(build_whoami_svg(cfg["whoami"]), encoding="utf-8")
    for fname, content in build_featured_slices(cfg["featured_work"]).items():
        (assets / fname).write_text(content, encoding="utf-8")
    print("Generated whoami-card.svg and 4 featured slices.")


if __name__ == "__main__":
    main()
