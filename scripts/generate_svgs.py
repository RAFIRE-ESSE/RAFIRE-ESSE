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

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
FONT = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, DejaVu Sans Mono, monospace"
COND = "Arial Narrow, DejaVu Sans Condensed, Liberation Sans Narrow, sans-serif"
SANS = "-apple-system, BlinkMacSystemFont, Segoe UI, DejaVu Sans, Helvetica, Arial, sans-serif"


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
    # Approximate monospace advance at 13.5px (~8.15px/char) after `    location   = "`:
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


def build_risograph_poster(poster_cfg: dict) -> str:
    raw = Image.open(ROOT / poster_cfg["source_image"]).convert("L")
    crop_top = int(poster_cfg.get("crop_top_px", 0))
    cropped = raw.crop((0, crop_top, raw.width, raw.height))

    target_w = 324
    target_h = int(target_w * cropped.height / cropped.width)
    up = cropped.resize((target_w, target_h), Image.Resampling.BICUBIC)

    riso_w, riso_h = 392, 418
    poster = Image.new("RGB", (riso_w, riso_h), (232, 225, 199))
    random.seed(7)
    px_p = poster.load()
    for y in range(riso_h):
        for x in range(riso_w):
            if random.random() < 0.18:
                d = random.randint(-7, 5)
                r, g, b = px_p[x, y]
                px_p[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))

    field_w, field_h = 352, 292
    field = Image.new("RGB", (field_w, field_h), (72, 102, 42))
    px_f = field.load()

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

    poster.paste(field, (20, 88))
    draw_p = ImageDraw.Draw(poster)
    for _ in range(280):
        rx = random.randint(0, riso_w - 1)
        ry = random.randint(0, riso_h - 1)
        col = (232, 225, 199) if random.random() > 0.35 else (44, 62, 26)
        draw_p.point((rx, ry), fill=col)

    buf = io.BytesIO()
    poster.save(buf, format="JPEG", quality=92, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_featured_svg(cfg: dict) -> str:
    t = cfg["theme"]
    p = cfg["poster"]
    b64_riso = build_risograph_poster(p)

    # Dynamic highlight rows (y=216..396)
    rows_svg = []
    for idx, item in enumerate(cfg["highlights"]):
        row_top = 216 + idx * 60
        text_y = row_top + 35
        tag = esc(item["tag"])
        tag_w = max(68, len(item["tag"]) * 8 + 26)
        tag_x = 576 - tag_w
        if idx > 0:
            rows_svg.append(f'<line x1="0" y1="{row_top}" x2="596" y2="{row_top}" stroke="{esc(t["divider"])}" stroke-width="1"/>')
        rows_svg.append(
            f'<text x="26" y="{text_y}" font-family="{FONT}" font-size="12" font-weight="700" fill="{esc(t["accent"])}">{esc(item["id"])}</text>'
        )
        rows_svg.append(
            f'<text x="58" y="{text_y}" font-family="{SANS}" font-size="14" fill="#f5f5f5">{esc(item["text"])}</text>'
        )
        rows_svg.append(
            f'<rect x="{tag_x}" y="{row_top + 19}" width="{tag_w}" height="22" fill="{esc(t["surface"])}" stroke="{esc(t["border"])}"/>'
        )
        rows_svg.append(
            f'<text x="{tag_x + tag_w / 2:.1f}" y="{row_top + 34}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{esc(t["muted"])}">{tag}</text>'
        )

    # Dynamic stack columns across 596px width
    stack = cfg["stack"]
    col_w = 596 / max(1, len(stack))
    stack_svg = []
    for idx, s_item in enumerate(stack):
        x0 = round(idx * col_w)
        if idx > 0:
            stack_svg.append(f'<line x1="{x0}" y1="396" x2="{x0}" y2="500" stroke="{esc(t["divider"])}" stroke-width="1"/>')
        stack_svg.append(
            f'<text x="{x0 + 20}" y="424" font-family="{FONT}" font-size="10" fill="{esc(t["muted"])}">{esc(s_item["label"])}</text>'
        )
        stack_svg.append(
            f'<text x="{x0 + 20}" y="466" font-family="{FONT}" font-size="15" font-weight="700" fill="{esc(t["cream"])}">{esc(s_item["name"])}</text>'
        )

    cta_text = esc(cfg["cta_label"])
    cta_w = max(210, len(cfg["cta_label"]) * 8 + 38)
    cta_x = 1004 - cta_w

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 500" width="1024" height="500" role="img" aria-label="Featured Work {esc(cfg["title"])}">
  <rect x="1" y="1" width="1022" height="498" fill="{esc(t["bg"])}" stroke="{esc(t["border"])}" stroke-width="2"/>

  <line x1="0" y1="52" x2="1024" y2="52" stroke="{esc(t["border"])}" stroke-width="1.5"/>
  <line x1="596" y1="52" x2="596" y2="500" stroke="{esc(t["border"])}" stroke-width="1.5"/>
  <line x1="0" y1="216" x2="596" y2="216" stroke="{esc(t["border"])}" stroke-width="1.5"/>
  <line x1="0" y1="396" x2="596" y2="396" stroke="{esc(t["border"])}" stroke-width="1.5"/>

  <rect x="20" y="18" width="10" height="16" fill="{esc(t["olive"])}"/>
  <text x="40" y="31" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#f5f5f5" letter-spacing="1.5">{esc(cfg["section_label"])}</text>
  <text x="576" y="31" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="{esc(t["muted"])}">{esc(cfg["meta"])}</text>

  <rect x="{cta_x}" y="11" width="{cta_w}" height="30" fill="{esc(t["cream"])}"/>
  <text x="{cta_x + cta_w / 2:.1f}" y="30" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{esc(t["bg"])}" letter-spacing="0.5">{cta_text}</text>

  <text x="24" y="114" font-family="{COND}" font-size="54" font-weight="700" fill="#ffffff" letter-spacing="1.5">{esc(cfg["title"])}</text>
  <text x="26" y="140" font-family="{FONT}" font-size="12" font-weight="700" fill="{esc(t["accent"])}" letter-spacing="1">{esc(cfg["role"])}</text>
  <text x="26" y="172" font-family="{SANS}" font-size="14.5" fill="#e5e5e5">{esc(cfg["summary_prefix"])} <tspan font-weight="700" fill="#ffffff">{esc(cfg["summary_bold"])}</tspan> {esc(cfg["summary_suffix"])}</text>
  <text x="26" y="194" font-family="{SANS}" font-size="14.5" fill="{esc(t["muted"])}">{esc(cfg["summary_line_2_prefix"])} <tspan fill="{esc(t["cream"])}">{esc(cfg["summary_line_2_accent"])}</tspan>.</text>

  {chr(10).join("  " + r for r in rows_svg)}

  {chr(10).join("  " + s_line for s_line in stack_svg)}

  <line x1="590" y1="52" x2="602" y2="52" stroke="{esc(t["accent"])}" stroke-width="1.5"/>
  <line x1="596" y1="46" x2="596" y2="58" stroke="{esc(t["accent"])}" stroke-width="1.5"/>
  <line x1="590" y1="216" x2="602" y2="216" stroke="{esc(t["accent"])}" stroke-width="1.5"/>
  <line x1="596" y1="210" x2="596" y2="222" stroke="{esc(t["accent"])}" stroke-width="1.5"/>
  <line x1="590" y1="396" x2="602" y2="396" stroke="{esc(t["accent"])}" stroke-width="1.5"/>
  <line x1="596" y1="390" x2="596" y2="402" stroke="{esc(t["accent"])}" stroke-width="1.5"/>

  <image x="614" y="67" width="392" height="418" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64_riso}"/>

  <text x="810" y="110" text-anchor="middle" font-family="{COND}" font-size="38" font-weight="700" fill="{esc(t["bg"])}" letter-spacing="2.5">{esc(p["title"])}</text>
  <text x="810" y="132" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#3a5421" letter-spacing="2.5">{esc(p["subtitle"])}</text>

  <rect x="634" y="155" width="352" height="292" fill="none" stroke="#1b2611" stroke-width="1.5"/>
  <text x="634" y="468" font-family="{FONT}" font-size="10" font-weight="700" fill="#2d3b1e">{esc(p["fig_label"])}</text>
  <text x="986" y="468" text-anchor="end" font-family="{FONT}" font-size="10" font-weight="700" fill="#2d3b1e">{esc(p["footer_right"])}</text>
</svg>
'''


def main() -> None:
    cfg = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    (ROOT / "assets").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "whoami-card.svg").write_text(build_whoami_svg(cfg["whoami"]), encoding="utf-8")
    (ROOT / "assets" / "featured-house-of-esse.svg").write_text(build_featured_svg(cfg["featured_work"]), encoding="utf-8")
    print("Generated assets/whoami-card.svg and assets/featured-house-of-esse.svg")


if __name__ == "__main__":
    main()
