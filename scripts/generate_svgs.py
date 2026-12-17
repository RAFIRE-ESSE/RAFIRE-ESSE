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

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, DejaVu Sans Mono, monospace"
COND = "Arial Narrow, DejaVu Sans Condensed, Liberation Sans Narrow, sans-serif"


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def build_whoami_svg(cfg: dict) -> str:
    theme = cfg["theme"]
    poster_file = ROOT / cfg["poster_path"]
    im = Image.open(poster_file).convert("RGB")
    im_resized = im.resize((580, int(580 * im.height / im.width)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im_resized.save(buf, format="JPEG", quality=90, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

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


def build_cream_paper_base(riso_w: int = 392, riso_h: int = 418, seed: int = 7) -> Image.Image:
    poster = Image.new("RGB", (riso_w, riso_h), (232, 225, 199))
    random.seed(seed)
    px_p = poster.load()
    for y in range(riso_h):
        for x in range(riso_w):
            if random.random() < 0.18:
                d = random.randint(-7, 5)
                r, g, b = px_p[x, y]
                px_p[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    return poster


def render_cad_field(poster_cfg: dict, field_w: int = 352, field_h: int = 292) -> Image.Image:
    raw = Image.open(ROOT / poster_cfg["source_image"]).convert("L")
    crop_top = int(poster_cfg.get("crop_top_px", 0))
    cropped = raw.crop((0, crop_top, raw.width, raw.height))

    target_w = 324
    target_h = int(target_w * cropped.height / cropped.width)
    up = cropped.resize((target_w, target_h), Image.Resampling.BICUBIC)

    field = Image.new("RGB", (field_w, field_h), (72, 102, 42))
    px_f = field.load()
    random.seed(7)

    angle = math.radians(45)
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    spacing = 5.5
    for y in range(field_h):
        for x in range(field_w):
            u = (x * cos_a - y * sin_a) % spacing
            v = (x * sin_a + y * cos_a) % spacing
            if math.hypot(u - spacing / 2, v - spacing / 2) < 1.25:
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


def build_standalone_poster_svg(poster_cfg: dict, seed: int = 7) -> str:
    riso_w, riso_h = 392, 418
    field_w, field_h = 352, 292
    poster = build_cream_paper_base(riso_w, riso_h, seed=seed)

    if poster_cfg.get("mode") == "risograph_cad":
        field = render_cad_field(poster_cfg, field_w, field_h)
    else:
        src = Image.open(ROOT / poster_cfg["source_image"]).convert("RGB")
        field = ImageOps.fit(src, (field_w, field_h), method=Image.Resampling.LANCZOS)

    poster.paste(field, (20, 88))
    draw_p = ImageDraw.Draw(poster)
    random.seed(seed + 1)
    for _ in range(260):
        rx = random.randint(0, riso_w - 1)
        ry = random.randint(0, riso_h - 1)
        col = (232, 225, 199) if random.random() > 0.35 else (44, 62, 26)
        draw_p.point((rx, ry), fill=col)

    buf = io.BytesIO()
    poster.save(buf, format="JPEG", quality=92, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    title_size = float(poster_cfg.get("title_size", 34))
    ls = "0.5" if len(poster_cfg["title"]) > 18 else "1.8"
    title_y = 44 if title_size >= 34 else 42

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {riso_w} {riso_h}" width="{riso_w}" height="{riso_h}" role="img" aria-label="{esc(poster_cfg["title"])} poster">
  <image x="0" y="0" width="{riso_w}" height="{riso_h}" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64}"/>
  <text x="196" y="{title_y}" text-anchor="middle" font-family="{COND}" font-size="{title_size}" font-weight="700" fill="#0d1117" letter-spacing="{ls}">{esc(poster_cfg["title"])}</text>
  <text x="196" y="66" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#3a5421" letter-spacing="2.2">{esc(poster_cfg["subtitle"])}</text>
  <rect x="20" y="88" width="{field_w}" height="{field_h}" fill="none" stroke="#1b2611" stroke-width="1.5"/>
  <text x="20" y="401" font-family="{FONT}" font-size="10" font-weight="700" fill="#2d3b1e">{esc(poster_cfg["fig_label"])}</text>
  <text x="372" y="401" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="700" fill="#2d3b1e">{esc(poster_cfg["footer_right"])}</text>
</svg>
'''


def main() -> None:
    cfg = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (assets / "whoami-card.svg").write_text(build_whoami_svg(cfg["whoami"]), encoding="utf-8")
    (assets / "poster-cafa6.svg").write_text(
        build_standalone_poster_svg(cfg["featured_posters"]["cafa6"], seed=11), encoding="utf-8"
    )
    (assets / "poster-house-of-esse.svg").write_text(
        build_standalone_poster_svg(cfg["featured_posters"]["house_of_esse"], seed=7), encoding="utf-8"
    )
    print("Generated assets/whoami-card.svg, assets/poster-cafa6.svg, and assets/poster-house-of-esse.svg")


if __name__ == "__main__":
    main()
