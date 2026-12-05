"""Extend the native PopCap UI font layers with Vietnamese glyphs."""
import io
import re
import unicodedata
from dataclasses import dataclass
from pathlib import PurePosixPath

from PIL import Image, ImageChops, ImageFilter

from build_vi_font import VI_DIACRITICS

NATIVE_CHARS = VI_DIACRITICS + "—₫×“”"
CHAR_TOKEN = re.compile(r"""(['"])(.*?)\1""", re.S)
IMAGE_COMMAND = re.compile(r"""LayerSetImage\s+(\w+)\s+(['"])(.*?)\2;""")
RECT_TOKEN = re.compile(r"\(([^()]*)\)")
PADDED_ATLAS = "HouseofTerror28"
MARK_PATHS = {
    "\u0300": ((0, 0), (1, 1)),
    "\u0301": ((0, 1), (1, 0)),
    "\u0302": ((0, 1), (.5, 0), (1, 1)),
    "\u0303": ((0, .8), (.3, .3), (.7, .7), (1, .2)),
    "\u0306": ((0, 0), (.25, .85), (.75, .85), (1, 0)),
    "\u0309": ((0, 0), (.7, 0), (1, .4), (.55, .9), (.5, 1)),
    "\u031b": ((0, 1), (.65, .8), (1, .45), (1, 0)),
}
MARK_DONORS = {
    "\u0300": ("à", "è", "ò", "À"),
    "\u0301": ("á", "é", "ó", "Á"),
    "\u0302": ("â", "ê", "ô", "Â"),
    "\u0303": ("ã", "õ", "ñ", "Ã"),
    "\u0306": ("ŭ", "ă", "Ă"),
}


@dataclass(frozen=True)
class Cell:
    advance: int
    rect: tuple[int, int, int, int]
    offset: tuple[int, int] = (0, 0)

    def crop(self, atlas):
        x, y, w, h = self.rect
        return atlas.crop((x, y, x + w, y + h))


def font_paths(resources):
    return sorted(
        name for name in resources.namelist()
        if name.startswith("data/") and name.endswith(".txt")
        and IMAGE_COMMAND.search(resources.read(name).decode("utf-8", "surrogateescape"))
    )


def decode_descriptor(raw):
    # Some stock descriptors store Western glyph tokens as single CP1252 bytes.
    return "".join(
        bytes([ord(ch) - 0xdc00]).decode("cp1252", "replace")
        if 0xdc80 <= ord(ch) <= 0xdcff else ch
        for ch in raw.decode("utf-8-sig", "surrogateescape")
    )


def list_values(text, name, token=None):
    match = re.search(rf"Define\s+{name}\s*\((.*?)\)\s*;", text, re.S)
    if not match:
        return []
    if token == CHAR_TOKEN:
        return [entry[2] for entry in token.finditer(match[1])]
    if token == RECT_TOKEN:
        return [tuple(map(int, entry.split(","))) for entry in token.findall(match[1])]
    return [int(value) for value in match[1].split(",")]


def source_cells(descriptor):
    chars = list_values(descriptor, "CharList", CHAR_TOKEN)
    widths = list_values(descriptor, "WidthList")
    rects = list_values(descriptor, "RectList", RECT_TOKEN)
    offsets = list_values(descriptor, "OffsetList", RECT_TOKEN) or [(0, 0)] * len(chars)
    cells = {ch: Cell(width, rect, offset)
             for ch, width, rect, offset in zip(chars, widths, rects, offsets, strict=True)}
    space = re.search(r"""LayerSetCharWidths\s+\w+\s+\(['"] ['"]\)\s+\((\d+)\)""", descriptor)
    if space:
        cells[" "] = Cell(int(space[1]), (0, 0, 0, 0))
    return cells


def source_atlas(resources, font_path, image_name):
    path = PurePosixPath(font_path).with_name(image_name)
    names = set(resources.namelist())
    for candidate in (path, path.with_suffix(".png"), path.with_suffix(".gif")):
        if str(candidate) in names:
            return Image.open(io.BytesIO(resources.read(str(candidate)))).convert("RGBA")
    for suffix in (".png", ".gif"):
        mask = path.with_name("_" + path.name).with_suffix(suffix)
        if str(mask) in names:
            alpha = Image.open(io.BytesIO(resources.read(str(mask)))).convert("L")
            atlas = Image.new("RGBA", alpha.size, "white")
            atlas.putalpha(alpha)
            return atlas
    raise ValueError(f"Missing atlas {image_name} for {font_path}")


def base_char(ch):
    return {"Đ": "D", "đ": "d", "₫": "d", "—": "-", "×": "x", "“": '"', "”": '"'}.get(
        ch, unicodedata.normalize("NFD", ch)[0]
    )


def visible(image):
    return image.getchannel("A").getbbox()


def trim_atlas_padding(descriptor, atlas):
    """Keep the local outline and remove the opaque padding within stock cells."""
    atlas = atlas.copy()
    cells = source_cells(descriptor)
    trimmed = {}
    for ch, cell in cells.items():
        x, y, width, _ = cell.rect
        if not width:
            continue
        ink = cell.crop(atlas)
        outline = foreground(ink).filter(ImageFilter.MaxFilter(5))
        ink.putalpha(ImageChops.multiply(ink.getchannel("A"), outline))
        left, top, right, bottom = visible(ink)
        atlas.paste(ink, (x, y))
        # Crop the repaired cell without changing where its ink sits on the pen.
        trimmed[ch] = Cell(cell.advance, (x + left, y + top, right - left, bottom - top),
                           (cell.offset[0] + left, cell.offset[1] + top))

    chars = list_values(descriptor, "CharList", CHAR_TOKEN)
    for name, attr in (("RectList", "rect"), ("OffsetList", "offset")):
        entries = list_values(descriptor, name, RECT_TOKEN)
        values = ",".join(str(getattr(trimmed[ch], attr) if ch in trimmed else value)
                          for ch, value in zip(chars, entries, strict=True))
        descriptor = re.sub(rf"(Define\s+{name}\s*)\(.*?\)\s*;",
                            lambda match: f"{match[1]}({values});", descriptor, count=1, flags=re.S)
    return descriptor, atlas


def foreground_style(image_name):
    return image_name.startswith("DwarvenTodcraft") or image_name == PADDED_ATLAS


def foreground(ink):
    red, green, blue, alpha = ink.split()
    brightness = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return ImageChops.multiply(brightness, alpha).point(lambda value: 255 if value >= 90 else 0)


def foreground_ink(ink):
    red, green, blue, _ = max(ink.get_flattened_data(), key=lambda pixel: max(pixel[:3]) * pixel[3])
    return Image.new("RGBA", (1, 1), (red, green, blue, 255))


def glyph_parts(ch, cells, atlas):
    cell = cells[ch]
    ink = cell.crop(atlas)
    x, y, right, bottom = visible(ink)
    return ink.crop((x, y, right, bottom)), (cell.offset[0] + x, cell.offset[1] + y)


def separated_top(ink):
    alpha = ink.getchannel("A")
    # A genuine dot or accent has a blank row before the letterform.
    return next((y for y in range(1, ink.height // 2 + 1)
                 if not alpha.crop((0, y, ink.width, y + 1)).getbbox()), None)


def base_parts(ch, cells, atlas, use_foreground, stem_top=None):
    body, (x, y) = glyph_parts(ch, cells, atlas)
    if ch != "i":
        return body, (x, y)
    if stem_top is not None:
        split = stem_top - y
    elif use_foreground:
        # A baked outline can bridge the i dot and stem. The e supplies the
        # lowercase body height for the small-cap faces with no clear gap.
        face = foreground(body)
        first = face.getbbox()[1]
        split = next((row + 1 for row in range(first + 1, body.height // 2)
                      if not face.crop((0, row, body.width, row + 1)).getbbox()), None)
        if split is None:
            e, (_, ey) = glyph_parts("e", cells, atlas)
            split = ey + foreground(e).getbbox()[1] - y
    else:
        split = separated_top(body)
    if split and 0 < split < body.height:
        stem = body.crop((0, split, body.width, body.height))
        left, top, right, bottom = visible(stem)
        return stem.crop((left, top, right, bottom)), (x + left, y + split + top)
    return body, (x, y)


def outline_stem_top(resources, path, descriptor):
    layers = {layer: image for layer, _, image in IMAGE_COMMAND.findall(descriptor)}
    if "Outline" in layers and "Main" in layers:
        # The outline can bridge the i dot and stem. Use the fill's stem row
        # to remove the original dot at the same pen position in both layers.
        atlas = source_atlas(resources, path, layers["Main"])
        return base_parts("i", source_cells(descriptor), atlas, False)[1][1]
    return None


def native_mark(mark, cells, atlas):
    for donor in MARK_DONORS.get(mark, ()):
        if donor not in cells or not cells[donor].rect[2]:
            continue
        ink, (_, y) = glyph_parts(donor, cells, atlas)
        _, (_, base_y) = glyph_parts(base_char(donor), cells, atlas)
        split = separated_top(ink)
        if split and y + split <= base_y + 1:
            top = ink.crop((0, 0, ink.width, split))
            return top.crop(visible(top))
    return None


def stroke(points, dot, width, height, thickness):
    # Stamp the layer's punctuation ink to keep its color, antialiasing and shading.
    brush = dot.resize((thickness, thickness), Image.Resampling.BOX)
    brush_ink = brush.getchannel("A").point(lambda a: 255 if a else 0)
    result = Image.new("RGBA", (width, height))
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(width, height)
        for i in range(steps + 1):
            x = round((x1 + (x2 - x1) * i / steps) * (width - thickness))
            y = round((y1 + (y2 - y1) * i / steps) * (height - thickness))
            result.paste(brush, (x, y), brush_ink)
    return result


def compose_glyph(ch, cells, atlas, marks, dot, cap_height, use_foreground, stem_top):
    base = base_char(ch)
    body, (x, y) = glyph_parts(base, cells, atlas)
    advance = cells[base].advance
    if ch in "—×“”" and ch in cells and cells[ch].rect[2] and visible(cells[ch].crop(atlas)):
        ink, offset = glyph_parts(ch, cells, atlas)
        return ink, offset, cells[ch].advance
    if ch == "—":
        return body.resize((body.width * 2, body.height), Image.Resampling.NEAREST), (x, y), advance * 2
    if ch in "“”":
        return body, (x, y), advance
    thickness = max(1, round(cap_height / 12))
    if ch == "×":
        diagonal = stroke(MARK_PATHS["\u0300"], dot, body.width, body.height, thickness)
        diagonal.alpha_composite(stroke(MARK_PATHS["\u0301"], dot, body.width, body.height, thickness))
        return diagonal, (x, y), advance

    decomposition = unicodedata.normalize("NFD", ch)
    body, (x, y) = base_parts(base, cells, atlas, use_foreground, stem_top)
    face = foreground(body).getbbox() if use_foreground else (0, 0, *body.size)
    face_left, face_top, face_right, face_bottom = face
    face_width = face_right - face_left
    face_height = face_bottom - face_top
    center_twice = 2 * (x + face_left) + face_width

    parts = [(body, x, y)]
    if ch in "Đđ₫":
        bar, _ = glyph_parts("-", cells, atlas)
        width = max(2, round(face_width * (.65 if use_foreground else .6)))
        if use_foreground:
            bar = foreground_ink(bar)
        bar = bar.resize((width, thickness), Image.Resampling.BOX)
        extension = max(1, width // (3 if use_foreground else 4))
        left = x + face_left - extension if ch == "Đ" else x + face_right - width
        if ch != "Đ" and use_foreground:
            left += extension
        top = y + face_top + round(face_height * (.45 if ch == "Đ" else .18))
        parts.append((bar, left, top))
        if ch == "₫":
            parts.append((bar.resize((body.width, thickness)), x, y + body.height + 1))

    gap = 1 if cap_height < 24 else 2
    top = y + face_top
    # Shape marks attach before tone marks. NFD orders the dot below first.
    for mark in sorted(decomposition[1:], key=lambda value: value not in "\u0302\u0306\u031b"):
        if mark == "\u0323":
            ink = dot.resize((thickness + (cap_height >= 14), thickness), Image.Resampling.BOX)
            parts.append((ink, (center_twice - ink.width) // 2, y + face_bottom + gap))
            continue
        width = max(thickness + 1, round(cap_height * (.32 if mark in "\u0302\u0303\u0306" else .22)))
        height = max(thickness + 1, round(cap_height * (.16 if mark in "\u0303\u0306" else .21)))
        if use_foreground and mark in "\u0302\u0303\u0306\u0309":
            width = max(3, width)
            if mark == "\u0309":
                height = max(3, height)
        ink = marks[mark]
        if ink is None:
            ink = stroke(MARK_PATHS[mark], dot, width, height, thickness)
        if mark == "\u031b":
            # Join the horn to the upper-right shoulder of the original letter.
            mask = foreground(body) if use_foreground else body.getchannel("A")
            shoulder = mask.crop((0, face_top, body.width, face_top + max(1, face_height // 3))).getbbox()[2]
            left = x + shoulder - max(1, ink.width // 2)
            parts.append((ink, left, y + face_top - ink.height + max(1, face_height // 4)))
            advance += max(0, left + ink.width - x - face_right)
        else:
            top -= ink.height + gap
            parts.append((ink, (center_twice - ink.width) // 2, top))

    left = min(px for _, px, _ in parts)
    top = min(py for _, _, py in parts)
    right = max(px + ink.width for ink, px, _ in parts)
    bottom = max(py + ink.height for ink, _, py in parts)
    result = Image.new("RGBA", (right - left, bottom - top))
    for ink, px, py in parts:
        result.alpha_composite(ink, (px - left, py - top))
    return result, (left, top), advance


def extend_atlas(cells, source, use_foreground, stem_top):
    dot, _ = glyph_parts(".", cells, source)
    cap = glyph_parts("H", cells, source)[0]
    cap_height = cap.height
    if use_foreground:
        _, top, _, bottom = foreground(cap).getbbox()
        cap_height = bottom - top
        dot = foreground_ink(dot)
    marks = {mark: None if use_foreground else native_mark(mark, cells, source) for mark in MARK_PATHS}
    x, y, row_height = 2, source.height + 2, 0
    glyphs = {}
    for char in NATIVE_CHARS:
        ink, offset, advance = compose_glyph(char, cells, source, marks, dot, cap_height, use_foreground, stem_top)
        bounds = visible(ink)
        ink = ink.crop(bounds)
        offset = offset[0] + bounds[0], offset[1] + bounds[1]
        if x + ink.width + 2 > source.width:
            x, y, row_height = 2, y + row_height + 2, 0
        glyphs[char] = Cell(advance, (x, y, ink.width, ink.height), offset), ink
        x += ink.width + 2
        row_height = max(row_height, ink.height)

    atlas = Image.new("RGBA", (source.width, y + row_height + 2))
    atlas.paste(source)
    for cell, ink in glyphs.values():
        atlas.paste(ink, cell.rect[:2])
    buffer = io.BytesIO()
    atlas.save(buffer, format="PNG")
    return buffer.getvalue(), {char: cell for char, (cell, _) in glyphs.items()}


def layer_lists(layer, cells, descriptor):
    chars = ",".join(f'"{char}"' for char in cells)
    commands = [
        ("CharWidths", (cell.advance for cell in cells.values())),
        ("CharOffsets", (cell.offset for cell in cells.values())),
        ("ImageMap", (cell.rect for cell in cells.values())),
    ]
    lines = [f"LayerSet{command} {layer} ({chars}) ({','.join(map(str, values))});"
             for command, values in commands]
    pairs = list_values(descriptor, "KerningPairs", CHAR_TOKEN)
    values = list_values(descriptor, "KerningValues")
    variants = {}
    for char in NATIVE_CHARS:
        variants.setdefault(base_char(char), []).append(char)
    extensions = {}
    for (left, right), value in zip(pairs, values, strict=True):
        for first in [left, *variants.get(left, [])]:
            for second in [right, *variants.get(right, [])]:
                if (first, second) != (left, right):
                    extensions[first + second] = value
    if extensions:
        new_pairs = ",".join(f'"{pair}"' for pair in extensions)
        new_values = ",".join(map(str, extensions.values()))
        lines.append(f"LayerSetKerningPairs {layer} ({new_pairs}) ({new_values});")
    return "\n".join(lines)


def build_popcap_fonts(resources):
    files = {}
    atlases = {}
    paths = font_paths(resources)
    if not paths:
        raise ValueError("No native PopCap UI fonts found")
    for path in paths:
        descriptor = decode_descriptor(resources.read(path))
        stem_top = outline_stem_top(resources, path, descriptor)
        additions = []
        for layer, quote, image_name in IMAGE_COMMAND.findall(descriptor):
            original = source_atlas(resources, path, image_name)
            if image_name == PADDED_ATLAS:
                descriptor, original = trim_atlas_padding(descriptor, original)
            atlas_path = str(PurePosixPath(path).with_name(PurePosixPath(image_name).stem + "-vi.png"))
            if atlas_path not in atlases:
                atlases[atlas_path] = extend_atlas(source_cells(descriptor), original, foreground_style(image_name),
                                                   stem_top if layer == "Outline" else None)
            files[atlas_path], glyphs = atlases[atlas_path]
            descriptor = descriptor.replace(f"{quote}{image_name}{quote}", f'"{PurePosixPath(atlas_path).name}"', 1)
            additions.append(layer_lists(layer, glyphs, descriptor))
        files[path] = (descriptor + "\n" + "\n".join(additions) + "\n").encode("utf-8")
    print(f"Native Vietnamese glyphs: {len(NATIVE_CHARS)} per layer, {len(paths)} descriptors, {len(atlases)} atlases")
    return files
