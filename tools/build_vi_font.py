"""Build a proportional UTF-8 extension to Shenren's PopCap fallback font."""
import io
import re
import unicodedata
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WORKSPACE = Path(__file__).resolve().parents[1]
SOURCE_APK = WORKSPACE / "source" / "PvZ-Shenren-2026.10.30-Official.apk"
OUT_DIR = WORKSPACE / "work" / "vi_font"
ATLAS_PATH = "font/Unicode.png"
DESCRIPTOR_PATH = "font/Unicode.txt"
FONT_PATH = Path("C:/Windows/Fonts/seguisb.ttf")
FONT_SIZE = 30
ATLAS_LIMIT = 4096
PADDING = 2

# All twelve vowels, both cases, and all six tones, plus barred D.
VI_DIACRITICS = "".join(
    unicodedata.normalize("NFC", vowel + tone)
    for vowel in "AĂÂEÊIOÔƠUƯYaăâeêioôơuưy"
    for tone in ("", "\u0300", "\u0301", "\u0303", "\u0309", "\u0323")
    if tone or not vowel.isascii()
) + "Đđ"
TYPOGRAPHY = "ÑñÄäËëÏïÖöÜüÇç–—…•×÷°±©™®€₫«»"
EN_CHARS = TYPOGRAPHY
VI_CHARS = VI_DIACRITICS + TYPOGRAPHY


def list_body(descriptor: str, name: str) -> re.Match[str]:
    match = re.search(rf"Define {name} \((.*?)\);", descriptor, re.S)
    if match is None:
        raise ValueError(f"Missing {name} in {DESCRIPTOR_PATH}")
    return match


def parse_unicode_descriptor(descriptor: str) -> dict[str, tuple[int, tuple[int, ...]]]:
    chars = re.findall(r'"([^"]*)"', list_body(descriptor, "CharList")[1])
    widths = [int(width) for width in list_body(descriptor, "WidthList")[1].split(",")]
    rects = [
        tuple(map(int, rect.split(",")))
        for rect in re.findall(r"\(([^()]*)\)", list_body(descriptor, "RectList")[1])
    ]
    if len(set(chars)) != len(chars) or any(len(ch) != 1 for ch in chars):
        raise ValueError(f"Invalid or duplicate character token in {DESCRIPTOR_PATH}")
    return dict(zip(chars, zip(widths, rects, strict=True), strict=True))


def build_unicode_font(
    resources: zipfile.ZipFile, chars: str, *, native_chars: str = "",
) -> tuple[bytes, bytes, set[str]]:
    descriptor = resources.read(DESCRIPTOR_PATH).decode("utf-8")
    original = parse_unicode_descriptor(descriptor)
    # The shipped renderer prefers this global fallback over native layers.
    # Remove overlaps, including stock Unicode entries, for the VI overlay.
    native = set(native_chars)
    if native & original.keys():
        keep = [(ch, advance, rect) for ch, (advance, rect) in original.items() if ch not in native]
        for name, values in (
            ("CharList", (f'"{ch}"' for ch, _, _ in keep)),
            ("WidthList", (str(advance) for _, advance, _ in keep)),
            ("RectList", ("(" + ",".join(map(str, rect)) + ")" for _, _, rect in keep)),
        ):
            match = list_body(descriptor, name)
            descriptor = descriptor[:match.start(1)] + ",".join(values) + descriptor[match.end(1):]
        original = parse_unicode_descriptor(descriptor)
    new_chars = [ch for ch in dict.fromkeys(chars) if not ch.isascii() and ch not in original and ch not in native]
    if not new_chars:
        return resources.read(ATLAS_PATH), descriptor.encode("utf-8"), original.keys() | native

    with Image.open(io.BytesIO(resources.read(ATLAS_PATH))) as source:
        if source.mode != "LA" or source.width != ATLAS_LIMIT or source.height >= ATLAS_LIMIT:
            raise ValueError(f"Unexpected source atlas mode or size: {source.mode} {source.size}")
        canvas = Image.new("LA", (ATLAS_LIMIT, ATLAS_LIMIT), (255, 0))
        canvas.paste(source, (0, 0))
        start_y = source.height + PADDING

    ascent_match = re.search(r"LayerSetAscent Main (\d+);", descriptor)
    if not ascent_match:
        raise ValueError(f"Missing Main ascent in {DESCRIPTOR_PATH}")
    ascent = int(ascent_match[1])
    font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)
    missing_mask = bytes(font.getmask("\uffff"))
    tokens, widths, rects, offsets = [], [], [], []
    x, y = PADDING, start_y
    row_height = 0
    for ch in new_chars:
        left, top, right, bottom = font.getbbox(ch, anchor="ls")
        mask = Image.new("L", (right - left + 2 * PADDING, bottom - top + 2 * PADDING))
        ImageDraw.Draw(mask).text((PADDING - left, PADDING - top), ch, 255, font, anchor="ls")
        bbox = mask.getbbox()
        advance = round(font.getlength(ch))
        if bbox is None or bytes(font.getmask(ch)) == missing_mask or advance <= 0:
            raise ValueError(f"{FONT_PATH} has no visible, advancing glyph for U+{ord(ch):04X}")
        if any(edge < PADDING for edge in (bbox[0], bbox[1], mask.width - bbox[2], mask.height - bbox[3])):
            raise ValueError(f"Clipped glyph U+{ord(ch):04X}")

        width, height = mask.size
        if x + width + PADDING > ATLAS_LIMIT:
            x = PADDING
            y += row_height + PADDING
            row_height = 0
        if x + width + PADDING > ATLAS_LIMIT or y + height + PADDING > ATLAS_LIMIT:
            raise ValueError(f"Unicode atlas overflow at U+{ord(ch):04X}")
        canvas.paste(Image.merge("LA", (Image.new("L", mask.size, 255), mask)), (x, y))
        tokens.append(f'"{ch}"')
        widths.append(str(advance))
        rects.append(f"({x},{y},{width},{height})")
        # PopCap draws each cell at (pen + dx, baseline - ascent + dy).
        offsets.append(f"({left - PADDING},{ascent + top - PADDING})")
        x += width + PADDING
        row_height = max(row_height, height)

    for name, values in (("CharList", tokens), ("WidthList", widths), ("RectList", rects)):
        match = list_body(descriptor, name)
        descriptor = descriptor[:match.end(1)] + "," + ",".join(values) + descriptor[match.end(1):]
    descriptor += (
        f'\r\nLayerSetCharOffsets Main ({",".join(tokens)}) ({",".join(offsets)});\r\n'
    )

    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG")
    print(f"Unicode fallback: {len(new_chars)} added glyphs, atlas {canvas.width}x{canvas.height}")
    return buffer.getvalue(), descriptor.encode("utf-8"), original.keys() | set(new_chars) | native


if __name__ == "__main__":
    with zipfile.ZipFile(SOURCE_APK) as apk:
        with zipfile.ZipFile(io.BytesIO(apk.read("assets/game-resources.zip"))) as resources:
            png, txt, _ = build_unicode_font(resources, VI_CHARS)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "Unicode.png").write_bytes(png)
    (OUT_DIR / "Unicode.txt").write_bytes(txt)
