#!/usr/bin/env python3
"""
Extend PvZ-Portable Shenren's `font/Unicode.png` + `font/Unicode.txt`
with crisp proportional Vietnamese & typography glyphs (LA mode, 4096x4096).
"""
import io
import os
import re
import zipfile
from PIL import Image, ImageDraw, ImageFont

WORKSPACE = r"d:\Torotic\PC\PVZ\pvz-shenren-workspace"
SOURCE_APK = os.path.join(WORKSPACE, "source", "PvZ-Shenren-2026.10.30-Official.apk")
OUT_DIR = os.path.join(WORKSPACE, "work", "vi_font")

# Crisp Vietnamese TrueType font (SIL OFL NotoSans-Medium / vi_briannetod_body.ttf)
FONT_CANDIDATES = [
    r"d:\Torotic\PC\PVZ\pvz-ultimate-workspace\work\vi_fonts\vi_briannetod_body.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]

# Full Vietnamese diacritics (134 chars) + common Latin-1 & typography symbols
VI_CHARS = (
    "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúý"
    "ĂăĐđĨĩŨũƠơƯư"
    "ẠạẢảẤấẦầẨẩẪẫẬậẮắẰằẲẳẴẵẶặ"
    "ẸẹẺẻẼẽẾếỀềỂểỄễỆệ"
    "ỈỉỊị"
    "ỌọỎỏỐốỒồỔổỖỗỘộỚớỜờỞởỠỡỢợ"
    "ỤụỦủỨứỪừỬửỮữỰự"
    "ỲỳỴỵỶỷỸỹ"
    "ÑñÄäËëÏïÖöÜüÇç"
    "–—…•×÷°±©™®€₫«»"
)


def pick_font_path() -> str:
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("No Vietnamese TTF font found")


def escape_popcap_char(ch: str) -> str:
    if ch == "\\":
        return "\\\\"
    if ch == '"':
        return '\\"'
    return ch


def build_unicode_font(extra_chars: str = "") -> tuple[bytes, bytes, set[str]]:
    os.makedirs(OUT_DIR, exist_ok=True)
    with zipfile.ZipFile(SOURCE_APK) as z:
        gr = zipfile.ZipFile(io.BytesIO(z.read("assets/game-resources.zip")))
        orig_png = gr.read("font/Unicode.png")
        orig_txt = gr.read("font/Unicode.txt").decode("utf-8")

    # Parse existing lists
    m_char = re.search(r"Define CharList \((.*?)\);", orig_txt, re.S)
    m_width = re.search(r"Define WidthList \((.*?)\);", orig_txt, re.S)
    m_rect = re.search(r"Define RectList \((.*?)\);", orig_txt, re.S)
    assert m_char and m_width and m_rect, "Failed to parse font/Unicode.txt"

    existing_chars = re.findall(r'"((?:\\.|[^"\\])*)"', m_char.group(1))
    existing_set = set(existing_chars)

    # Deduplicate requested chars and skip already-present ones
    to_add = []
    seen_add = set()
    for ch in VI_CHARS + extra_chars:
        if ord(ch) < 128:
            continue
        if ch in existing_set or ch in seen_add:
            continue
        seen_add.add(ch)
        to_add.append(ch)

    img = Image.open(io.BytesIO(orig_png)).convert("LA")
    w, h = img.size
    assert w == 4096, f"Unexpected Unicode.png width: {w}"

    cell_h = 41
    # Expand canvas to 4096x4096 (144px added at bottom -> 3 full rows of 41px)
    new_h = max(4096, h + 144)
    canvas = Image.new("LA", (w, new_h), (255, 0))
    canvas.paste(img, (0, 0))

    font_path = pick_font_path()
    # Size 33pt matches ASCII cap-height while keeping stacked Vietnamese diacritics (Ệ, Ặ, Ữ) unclipped inside 41px
    font = ImageFont.truetype(font_path, 33)
    # Render onto temporary L mask then compose into LA (L=255, A=mask)
    cur_x = 4
    cur_y = h + 4
    pad_x = 4
    pad_y = 4

    added_char_tokens = []
    added_widths = []
    added_rects = []

    for ch in to_add:
        # Measure glyph
        tmp = Image.new("L", (64, cell_h), 0)
        d = ImageDraw.Draw(tmp)
        # Anchor baseline at y=33 (ascent=36, leaves 8px below baseline for descenders g/y/p/ụ/ỵ and 33px above for Ệ/Ắ)
        d.text((2, 33), ch, fill=255, font=font, anchor="ls")
        bbox = tmp.getbbox()
        adv = int(round(font.getlength(ch)))
        if adv < 10:
            adv = 12
        if bbox:
            gx0, gy0, gx1, gy1 = bbox
            gw = max(adv + 2, gx1 - gx0 + 2)
            # Re-render horizontally centered in gw if it clipped left/right
            cell_w = min(48, max(gw, 12))
            cell_l = Image.new("L", (cell_w, cell_h), 0)
            dc = ImageDraw.Draw(cell_l)
            # Align left bearing cleanly
            x_off = max(1, (cell_w - adv) // 2)
            dc.text((x_off, 33), ch, fill=255, font=font, anchor="ls")
            # Clamp if right edge got clipped
            b2 = cell_l.getbbox()
            if b2 and b2[2] >= cell_w:
                cell_w = min(52, b2[2] + 2)
                cell_l = Image.new("L", (cell_w, cell_h), 0)
                dc = ImageDraw.Draw(cell_l)
                dc.text((1, 33), ch, fill=255, font=font, anchor="ls")
        else:
            cell_w = max(adv, 12)
            cell_l = Image.new("L", (cell_w, cell_h), 0)

        if cur_x + cell_w + pad_x > w:
            cur_x = 4
            cur_y += cell_h + pad_y
            assert cur_y + cell_h <= new_h, f"Unicode.png overflow at y={cur_y}"

        # Paste into LA canvas (L=255 everywhere, A=cell_l)
        cell_la = Image.merge("LA", (Image.new("L", (cell_w, cell_h), 255), cell_l))
        canvas.paste(cell_la, (cur_x, cur_y))

        added_char_tokens.append(f'"{escape_popcap_char(ch)}"')
        added_widths.append(str(adv + 1))
        added_rects.append(f"({cur_x},{cur_y},{cell_w},{cell_h})")
        cur_x += cell_w + pad_x

    # Patch Unicode.txt by appending to CharList, WidthList, RectList
    new_char_body = m_char.group(1) + "," + ",".join(added_char_tokens)
    new_width_body = m_width.group(1) + "," + ",".join(added_widths)
    new_rect_body = m_rect.group(1) + "," + ",".join(added_rects)

    new_txt = orig_txt[:m_char.start(1)] + new_char_body + orig_txt[m_char.end(1):]
    # Re-find WidthList and RectList in new_txt
    m_w2 = re.search(r"Define WidthList \((.*?)\);", new_txt, re.S)
    new_txt = new_txt[:m_w2.start(1)] + new_width_body + new_txt[m_w2.end(1):]
    m_r2 = re.search(r"Define RectList \((.*?)\);", new_txt, re.S)
    new_txt = new_txt[:m_r2.start(1)] + new_rect_body + new_txt[m_r2.end(1):]

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=False)
    png_bytes = buf.getvalue()
    txt_bytes = new_txt.encode("utf-8")

    # Save debug copies & preview strip
    with open(os.path.join(OUT_DIR, "Unicode.png"), "wb") as f:
        f.write(png_bytes)
    with open(os.path.join(OUT_DIR, "Unicode.txt"), "wb") as f:
        f.write(txt_bytes)

    # Save cropped preview of added rows on dark background for visual QA
    strip = canvas.crop((0, h, 2048, new_h)).convert("RGBA")
    bg = Image.new("RGBA", strip.size, (30, 30, 40, 255))
    bg.alpha_composite(strip)
    bg.save(os.path.join(OUT_DIR, "vi_glyphs_preview.png"))

    all_chars = existing_set | set(to_add)
    print(f"build_vi_font: added {len(to_add)} glyphs (total {len(all_chars)}), PNG={w}x{new_h} ({len(png_bytes):,} bytes)")
    return png_bytes, txt_bytes, all_chars


if __name__ == "__main__":
    build_unicode_font()
