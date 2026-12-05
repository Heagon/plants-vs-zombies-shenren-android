"""Verify the packaged language fonts against the source atlas and glyph rasters."""
import argparse
import hashlib
import io
import re
import subprocess
import tempfile
import unicodedata
import zipfile
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from build_multi_dex import BUILD_TOOLS, PACKAGE, verify_dex
from build_popcap_vi import (
    PADDED_ATLAS, CHAR_TOKEN, IMAGE_COMMAND, NATIVE_CHARS, RECT_TOKEN, Cell,
    base_char, base_parts, decode_descriptor, font_paths, foreground,
    foreground_style, list_values, outline_stem_top, source_atlas, source_cells, trim_atlas_padding, visible,
)
from build_shenren import verify_apk_alignment
from build_vi_font import (
    ATLAS_PATH, DESCRIPTOR_PATH, EN_CHARS, FONT_PATH, FONT_SIZE, OUT_DIR, PADDING, SOURCE_APK,
    VI_CHARS, VI_DIACRITICS, parse_unicode_descriptor,
)

BASE = "assets/game-resources.zip"
STRINGS = "properties/LawnStrings.txt"
FONTS = {ATLAS_PATH, DESCRIPTOR_PATH}
COMPOSITE_LINES = (
    "Đậu Bắn — Độ bền: 300 Sát thương",
    "Đặc điểm Chăm chỉ Ngôn ngữ: Tiếng Việt",
    "Đội ngũ THIẾU XU Bạn chưa đủ xu Menu chính Đđ ₫ ĩ",
)


def archive(apk, path):
    return zipfile.ZipFile(io.BytesIO(apk.read(path)))


def verify_font(overlay, source, requested, native_chars=""):
    source_descriptor = source.read(DESCRIPTOR_PATH).decode("utf-8")
    descriptor = overlay.read(DESCRIPTOR_PATH).decode("utf-8")
    original = parse_unicode_descriptor(source_descriptor)
    updated = parse_unicode_descriptor(descriptor)
    native = set(native_chars)
    assert original.keys() - updated.keys() == original.keys() & native
    assert not updated.keys() & native
    expected = set(requested) - original.keys() - native
    assert updated.keys() - original.keys() == expected
    assert all(updated[ch] == metrics for ch, metrics in original.items() if ch not in native)

    offsets_cmd = re.search(r"LayerSetCharOffsets Main \((.*?)\) \((.*?)\);", descriptor)
    assert offsets_cmd is not None
    offset_chars = re.findall(r'"([^"]*)"', offsets_cmd[1])
    offsets = [(int(x), int(y)) for x, y in re.findall(r"\((-?\d+),(-?\d+)\)", offsets_cmd[2])]
    assert len(offset_chars) == len(set(offset_chars))
    assert set(offset_chars) == expected
    offsets = dict(zip(offset_chars, offsets, strict=True))
    ascent = re.search(r"LayerSetAscent Main (\d+);", descriptor)
    assert ascent is not None and ascent[0] in source_descriptor

    atlas = Image.open(io.BytesIO(overlay.read(ATLAS_PATH)))
    original_atlas = Image.open(io.BytesIO(source.read(ATLAS_PATH)))
    assert atlas.mode == "LA" and atlas.size == (4096, 4096)
    assert atlas.crop((0, 0, *original_atlas.size)).tobytes() == original_atlas.tobytes()
    alpha = atlas.getchannel("A")
    luminance = atlas.getchannel("L")
    remaining_ink = alpha.crop((0, original_atlas.height, atlas.width, atlas.height))
    font = ImageFont.truetype(str(FONT_PATH), FONT_SIZE)
    bounds = {}
    for ch, (advance, (x, y, w, h)) in updated.items():
        assert advance > 0 and w > 0 and h > 0
        assert 0 <= x < x + w <= atlas.width and 0 <= y < y + h <= atlas.height
        if ch not in expected:
            continue
        assert y >= original_atlas.height + PADDING
        bounds[ch] = x, y, x + w, y + h
        glyph = alpha.crop(bounds[ch])
        box = glyph.getbbox()
        assert box and min(box[0], box[1], w - box[2], h - box[3]) >= PADDING
        assert luminance.crop(bounds[ch]).getextrema() == (255, 255)
        ref, (ref_x, ref_y) = font.getmask2(ch, mode="L", anchor="ls")
        ref_image = Image.frombytes("L", ref.size, bytes(ref))
        ref_box = ref_image.getbbox()
        assert ref_box is not None
        assert advance == round(font.getlength(ch))
        assert (offsets[ch][0] + box[0], offsets[ch][1] + box[1] - int(ascent[1])) == (
            ref_x + ref_box[0], ref_y + ref_box[1],
        )
        assert glyph.crop(box).size == ref_image.crop(ref_box).size
        assert ImageChops.difference(glyph.crop(box), ref_image.crop(ref_box)).getbbox() is None
        remaining_ink.paste(0, (x, y - original_atlas.height, x + w, y + h - original_atlas.height))

    for first, second in combinations(bounds.values(), 2):
        assert first[2] <= second[0] or second[2] <= first[0] or first[3] <= second[1] or second[3] <= first[1]
    assert remaining_ink.getbbox() is None
    text = overlay.read(STRINGS).decode("utf-8-sig")
    assert unicodedata.is_normalized("NFC", text)
    assert {ch for ch in text if not ch.isascii()} <= updated.keys() | native
    return len(updated), len(expected)


def command_map(descriptor, command, layer, parse):
    matches = re.findall(rf"^LayerSet{command} {layer} \(([^\r\n]*)\) \(([^\r\n]*)\);", descriptor, re.M)
    assert matches, (command, layer)
    tokens, values = matches[-1]
    chars = [token[2] for token in CHAR_TOKEN.finditer(tokens)]
    assert chars == list(NATIVE_CHARS)
    return dict(zip(chars, parse(values), strict=True))


def tuples(values):
    return (tuple(map(int, token.split(","))) for token in RECT_TOKEN.findall(values))


def verify_native_layer(source, overlay, font_path, layer, source_image, target_image, original, updated):
    old = source_atlas(source, font_path, source_image)
    expected_descriptor = original
    if source_image == PADDED_ATLAS:
        expected_descriptor, old = trim_atlas_padding(original, old)
    target = str(Path(font_path).parent / target_image).replace("\\", "/")
    atlas = Image.open(io.BytesIO(overlay.read(target))).convert("RGBA")
    assert atlas.crop((0, 0, *old.size)).tobytes() == old.tobytes(), target
    offsets = command_map(updated, "CharOffsets", layer, tuples)
    rects = command_map(updated, "ImageMap", layer, tuples)
    widths = command_map(updated, "CharWidths", layer, lambda values: map(int, values.split(",")))
    base_cells = source_cells(updated)
    assert base_cells == source_cells(expected_descriptor), target
    use_foreground = foreground_style(source_image)
    stem_top = outline_stem_top(source, font_path, original) if layer == "Outline" else None
    cells = base_cells | {ch: Cell(widths[ch], rects[ch], offsets[ch]) for ch in NATIVE_CHARS}
    ascent = int(re.search(rf"LayerSetAscent\s+{layer}\s+(\d+);", original)[1])
    # Verify the actual packaged body pixels at their original pen/baseline position.
    for ch in NATIVE_CHARS:
        cell = cells[ch]
        x, y, w, h = cell.rect
        ink = cell.crop(atlas)
        assert x >= 2 and y >= old.height + 2 and x + w + 2 <= atlas.width and y + h + 2 <= atlas.height
        assert visible(ink) == (0, 0, w, h), (target, ch, visible(ink))
        gutter = atlas.crop((x - 1, y - 1, x + w + 1, y + h + 1))
        assert visible(gutter) == (1, 1, w + 1, h + 1), (target, ch, "atlas gutter")
        base = base_char(ch)
        if ch in "—×“”":
            assert cell.advance > 0
            continue
        body, (bx, by) = base_parts(base, base_cells, old, use_foreground, stem_top)
        dx, dy = bx - cell.offset[0], by - cell.offset[1]
        assert 0 <= dx and dx + body.width <= w and 0 <= dy and dy + body.height <= h, (target, ch, "body bounds")
        marks = unicodedata.normalize("NFD", ch)[1:]
        if ch in "Đđ₫":
            if use_foreground:
                mark_ink = foreground(ink)
                left, _, right, _ = foreground(body).getbbox()
                bounds = (0, dy, dx + left, dy + body.height) if ch == "Đ" else (
                    dx + right, dy, w, dy + body.height)
                assert mark_ink.crop(bounds).getbbox(), (target, ch, "missing crossbar")
            continue
        actual = ink.crop((dx, dy, dx + body.width, dy + body.height))
        if "\u031b" not in marks:
            if use_foreground:
                face = foreground(body)
                assert all(actual_pixel == base_pixel for actual_pixel, base_pixel, face_pixel in
                           zip(actual.get_flattened_data(), body.get_flattened_data(), face.get_flattened_data(), strict=True)
                           if face_pixel), (target, ch, "native face")
            else:
                assert actual.getchannel("A").tobytes() == body.getchannel("A").tobytes(), (target, ch, "baseline")
                assert all(actual_pixel == base_pixel for actual_pixel, base_pixel in zip(actual.get_flattened_data(), body.get_flattened_data(), strict=True)
                           if base_pixel[3]), (target, ch, "native color")
            assert cell.advance == base_cells[base].advance, (target, ch, "advance")
        else:
            assert cell.advance >= base_cells[base].advance, (target, ch, "horn advance")
        mark_ink = foreground(ink) if use_foreground else ink.getchannel("A")
        _, face_top, _, face_bottom = foreground(body).getbbox() if use_foreground else (0, 0, *body.size)
        if use_foreground and "\u031b" in marks:
            height = face_bottom - face_top
            shoulder = foreground(body).crop((0, face_top, body.width, face_top + max(1, height // 3))).getbbox()[2]
            top = dy + face_top
            horn = mark_ink.crop((dx + shoulder, max(0, top - 1), w, top + max(1, height // 4)))
            assert horn.getbbox(), (target, ch, "missing horn")
        if "\u0323" in marks:
            assert mark_ink.crop((0, dy + face_bottom, w, h)).getbbox(), (target, ch, "missing dot below")
        above = marks.replace("\u0323", "").replace("\u031b", "")
        if above:
            top = dy + face_top
            rows = [bool(mark_ink.crop((0, row, w, row + 1)).getbbox()) for row in range(top)]
            runs = sum(on and (row == 0 or not rows[row - 1]) for row, on in enumerate(rows))
            assert runs >= len(above), (target, ch, "missing top accents", runs)
            if use_foreground and "\u031b" not in marks:
                assert runs == len(above), (target, ch, "stray top ink", runs)

    pairs = list_values(original, "KerningPairs", CHAR_TOKEN)
    kern = dict(zip(pairs, list_values(original, "KerningValues"), strict=True))
    extra = re.search(rf"LayerSetKerningPairs {layer} \((.*?)\) \((.*?)\);", updated)
    if extra:
        kern.update(zip((token[2] for token in CHAR_TOKEN.finditer(extra[1])), map(int, extra[2].split(",")), strict=True))
    for line in COMPOSITE_LINES:
        for lhs, rhs in zip(line, line[1:]):
            if lhs in NATIVE_CHARS or rhs in NATIVE_CHARS:
                assert kern.get(lhs + rhs, 0) == kern.get(base_char(lhs) + base_char(rhs), 0), (target, lhs, rhs)
    color = (0, 0, 0) if re.search(rf"LayerSetColorMult\s+{layer}\s+0;", original) else (230, 193, 94)
    return atlas, cells, ascent, kern, color, target


def render_composite(layers, line):
    # At native scale PopCap selects the largest layer advance and composites
    # the layer images in descriptor order around a shared baseline.
    commands = []
    pen = 0
    for index, ch in enumerate(line):
        following = line[index + 1:index + 2]
        advance = 0
        for atlas, cells, ascent, kern, color, _ in layers:
            cell = cells[ch]
            advance = max(advance, cell.advance + kern.get(ch + following, 0))
            if not cell.rect[2]:
                assert ch == " "
                continue
            ink = cell.crop(atlas)
            assert visible(ink), ch
            tint = Image.new("RGBA", ink.size, (*color, 255))
            dx, dy = cell.offset
            commands.append((ImageChops.multiply(ink, tint), pen + dx, dy - ascent))
        assert advance > 0, ch
        pen += advance
    left = min(x for _, x, _ in commands)
    top = min(y for _, _, y in commands)
    right = max(x + ink.width for ink, x, _ in commands)
    bottom = max(y + ink.height for ink, _, y in commands)
    result = Image.new("RGBA", (max(right, pen) - left, bottom - top))
    for ink, x, y in commands:
        result.alpha_composite(ink, (x - left, y - top))
    assert visible(result) and result.height > 0
    return result


def verify_native_composites(overlay, source, preview_path):
    rows = []
    verified = set()
    for path in font_paths(source):
        original = decode_descriptor(source.read(path))
        updated = overlay.read(path).decode("utf-8")
        old_layers = IMAGE_COMMAND.findall(original)
        new_layers = IMAGE_COMMAND.findall(updated)
        assert [layer for layer, _, _ in old_layers] == [layer for layer, _, _ in new_layers]
        verified.add(path)
        layers = []
        for (layer, _, old_image), (_, _, new_image) in zip(old_layers, new_layers, strict=True):
            assert old_image != new_image
            data = verify_native_layer(source, overlay, path, layer, old_image, new_image, original, updated)
            layers.append(data)
            verified.add(data[-1])
        rows.append((path, [render_composite(layers, line) for line in COMPOSITE_LINES]))

    if preview_path:
        width = max(row.width for _, lines in rows for row in lines) + 20
        height = sum(29 + sum(row.height + 6 for row in lines) for _, lines in rows) + 10
        preview = Image.new("RGBA", (width, height), "#252525")
        draw = ImageDraw.Draw(preview)
        y = 10
        for path, lines in rows:
            draw.text((10, y), Path(path).stem, fill="white")
            y += 17
            for row in lines:
                preview.alpha_composite(row, (10, y))
                y += row.height + 6
            y += 12
        preview.save(preview_path)
    print(f"VI: composite rendered across {len(rows)} native UI fonts and all their layers")
    return verified


def verify_picker(apk, previous):
    methods = {}
    with tempfile.TemporaryDirectory(dir=OUT_DIR.parent) as scratch:
        for label, release in (("previous", previous), ("current", apk)):
            path = Path(scratch) / f"{label}.dex"
            path.write_bytes(release.read("classes2.dex"))
            dump = subprocess.check_output(
                [str(BUILD_TOOLS / "dexdump.exe"), "-d", str(path)],
                encoding="utf-8", errors="replace",
            )
            assert not re.search(r"(?:\.addContentView:|\.addView:|Landroid/view/WindowManager;)", dump)
            methods[label] = {}
            for block in re.split(r"(?m)^ +#\d+\s+: \(in ", dump):
                if not block.startswith(f"L{PACKAGE}/MultiLanguage"):
                    continue
                name = re.search(r"(?m)^ +name\s+: '([^']+)'", block)
                instructions = re.findall(r"(?m)\|[0-9a-f]+: ([^\r\n]+)", block)
                if instructions and name[1] not in ("overlay", "resourceRoot"):
                    methods[label][(block.splitlines()[0], name[1])] = [
                        insn.split(" // ", 1)[0] for insn in instructions
                    ]
    assert methods["current"] == methods["previous"]
    picker = [insns for (_, name), insns in methods["current"].items() if name == "showLanguagePickerOnUiThread"]
    confirm = [insns for (_, name), insns in methods["current"].items() if name == "showConfirmDialogOnUiThread"]
    assert len(picker) == len(confirm) == 1
    assert all(any(f".{call}:" in line for line in picker[0]) for call in ("setItems", "setNegativeButton"))
    assert all(any(f".{call}:" in line for line in confirm[0]) for call in ("setPositiveButton", "setNegativeButton"))


def verify(apk_path, previous_path, preview_path=None):
    verify_apk_alignment(apk_path, native_alignment=16384)
    with zipfile.ZipFile(apk_path) as apk, zipfile.ZipFile(previous_path) as previous, zipfile.ZipFile(SOURCE_APK) as official:
        assert apk.testzip() is None
        assert apk.read(BASE) == official.read(BASE)
        assert apk.read("lib/arm64-v8a/libmain.so") == official.read("lib/arm64-v8a/libmain.so")
        for name in ("classes.dex", "classes2.dex"):
            verify_dex(apk.read(name))
        for name in (
            "AndroidManifest.xml", "lib/arm64-v8a/libheagon_shenren_lang.so",
            "lib/arm64-v8a/libmain_en.so", "lib/arm64-v8a/libmain_vi.so",
        ):
            assert apk.read(name) == previous.read(name), name

        # U+1EA0..U+1EF9 plus the Vietnamese letters encoded in earlier blocks.
        expected_vi = set(map(chr, range(0x1EA0, 0x1EFA))) | set(
            "ÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝàáâãèéêìíòóôõùúýĂăĐđĨĩŨũƠơƯư"
        )
        assert len(expected_vi) == 134 and set(VI_DIACRITICS) == expected_vi

        with archive(apk, BASE) as base:
            assert base.testzip() is None
            base_names = set(base.namelist())
            for lang, chars in (("en", EN_CHARS), ("vi", VI_CHARS)):
                path = f"assets/lang_{lang}.zip"
                with archive(apk, path) as overlay, archive(previous, path) as old_overlay:
                    names = overlay.namelist()
                    assert len(names) == len(set(names)) and overlay.testzip() is None
                    native = verify_native_composites(overlay, base, preview_path) if lang == "vi" else set()
                    assert set(names) == set(old_overlay.namelist()) | FONTS | native
                    assert set(names) - native <= base_names
                    assert all(overlay.read(name) == old_overlay.read(name)
                               for name in set(old_overlay.namelist()) - FONTS - native)
                    count, added = verify_font(overlay, base, chars, NATIVE_CHARS if lang == "vi" else "")
                digest = hashlib.sha256(apk.read(path)).hexdigest()
                assert digest.encode("ascii") in apk.read("classes2.dex")
                print(f"{lang.upper()}: {count} fallback glyphs, {added} exact raster/advance/baseline matches, {len(names)} overlay entries")
        verify_picker(apk, previous)
    print("PASS: identical compiled picker, confirm/cancel and relaunch code, no floating view calls")
    print("PASS: NFC and full VI coverage, source CN resources, prior strings/textures and native libraries, SHA-keyed overlays, APK CRC and 4B/16KiB alignment")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk")
    parser.add_argument("previous_apk")
    parser.add_argument("--preview", type=Path, help="Save the native composite render as a PNG")
    args = parser.parse_args()
    verify(args.apk, args.previous_apk, args.preview)
