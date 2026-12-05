#!/usr/bin/env python3
"""
Build & audit PvZ Shenren Edition Android APKs (v2026.10.30):
  - PvZ-Shenren-2026.10.30-CN-Raw-B.<x.y>.apk
  - PvZ-Shenren-2026.10.30-EN-B.<x.y>.apk
  - PvZ-Shenren-2026.10.30-VI-B.<x.y>.apk
  - PvZ-Shenren-2026.10.30-CN-EN-VI-B.<x.y>.apk (--editions multi)

All editions share identical applicationId (`io.github.wszqkzqk.pvzportable.shenren`),
identical versionCode (`2026103001`), and Heagon's unified release keystore,
with automatic `game-resources.zip` SHA-256 invalidation in `classes.dex` so
players can switch CN-Raw <-> EN <-> VI in-place while preserving saves.
"""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import tempfile
import unicodedata
import zipfile
import zlib
from collections import Counter

WORKSPACE = r"d:\Torotic\PC\PVZ\pvz-shenren-workspace"
SOURCE_APK = os.path.join(WORKSPACE, "source", "PvZ-Shenren-2026.10.30-Official.apk")
EXPECTED_SOURCE_SHA256 = "e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de"
GAME_VERSION = "2026.10.30"

TRANS_DIR = os.path.join(WORKSPACE, "translations")
WORK_DIR = os.path.join(WORKSPACE, "work")
OUT_DIR = os.path.join(WORKSPACE, "output")

JAVA_EXE = r"D:\LDHeagon\tools\jdk-21.0.12.1+1\bin\java.exe"
UBER_SIGNER = r"D:\Torotic\PC\PVZ\pvz-fusion-en-workspace\tools\uber-apk-signer.jar"
KEYSTORE = r"D:\Torotic\PC\PVZ\pvz-fusion-en-workspace\keystore\pvz-release.keystore"
KEYSTORE_PASS = os.environ.get("PVZ_KS_PASS", "pvz-fusion-english-heagon-2026")
KEY_ALIAS = os.environ.get("PVZ_KS_ALIAS", "pvz-en")
KEY_PASS = os.environ.get("PVZ_KS_KEY_PASS", "pvz-fusion-english-heagon-2026")

ORIG_GR_SHA256 = "28265e52f07c4b2f29172753bfd035e2b39122a024fbc561ba515ee86b7086f9"

# Safe in-place UTF-8 .rodata replacements for libmain.so (strictly <= original byte length).
# NEVER touch engine identifiers like 图层_81 / 图层_82 / 图层_83 / 豌豆射手!
RODATA_PATCHES = {
    "en": {
        "载入中……": "Loading...",
        "全存档通关": "Full Unlock",
        "游戏结束，重新开始！": "Game Over! Restarting!",
        "植物大战僵尸神人版": "PvZ: Shenren Edition",
        "存档读取失败": "Save Load Failed",
    },
    "vi": {
        "载入中……": "Đang tải...",
        "全存档通关": "Mở toàn bộ",
        "游戏结束，重新开始！": "Thua rồi! Chơi lại!",
        "植物大战僵尸神人版": "PvZ: Bản Thần Nhân",
        "存档读取失败": "Lỗi đọc save",
    },
}

TAG_RE = re.compile(r"\{[A-Z0-9_]+\}|%[0-9.]*[sdif]|\x01")
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_and_audit_translations(
    lang: str, available_unicode: set[str], *, write_audit: bool = True,
) -> tuple[dict[str, str], bytes]:
    with open(os.path.join(TRANS_DIR, "lawnstrings_cn_clean.json"), encoding="utf-8") as f:
        cn_map = json.load(f)

    merged = {}
    for idx in (1, 2, 3):
        p = os.path.join(TRANS_DIR, f"{lang}_shard_{idx}.json")
        with open(p, encoding="utf-8") as f:
            part = json.load(f)
        for k, v in part.items():
            assert k not in merged, f"[{lang}] Duplicate key across shards: {k}"
            merged[k] = v

    cn_keys = set(cn_map.keys())
    tr_keys = set(merged.keys())
    missing = cn_keys - tr_keys
    extra = tr_keys - cn_keys
    assert not missing, f"[{lang}] Missing keys: {sorted(missing)[:10]}"
    assert not extra, f"[{lang}] Extra keys: {sorted(extra)[:10]}"

    tag_errors = []
    cjk_errors = []
    ctrl_errors = []
    uncovered = set()

    for k, cn_val in cn_map.items():
        tr_val = merged[k]
        # Normalize non-ASCII minus U+2212 to ASCII '-'
        tr_val = tr_val.replace("\u2212", "-")
        if lang == "vi":
            tr_val = unicodedata.normalize("NFC", tr_val)
        merged[k] = tr_val

        # Check disallowed control chars (allow \n, \r, \t, and \x01 only if present in CN)
        for ch in tr_val:
            code = ord(ch)
            if code < 32 and ch not in ("\n", "\r", "\t"):
                if not (ch == "\x01" and "\x01" in cn_val):
                    ctrl_errors.append((k, repr(ch)))
            elif code == 0x7F:
                ctrl_errors.append((k, "DEL"))

        # Check tag/placeholder parity
        cn_tags = Counter(TAG_RE.findall(cn_val))
        tr_tags = Counter(TAG_RE.findall(tr_val))
        if cn_tags != tr_tags:
            tag_errors.append((k, dict(cn_tags), dict(tr_tags)))

        # Check CJK leftovers
        if CJK_RE.search(tr_val):
            cjk_errors.append((k, tr_val[:80]))

        # Check non-ASCII coverage across the native UI fonts and Unicode fallback.
        for ch in tr_val:
            if ord(ch) >= 128 and ch not in available_unicode:
                uncovered.add(ch)

    assert not ctrl_errors, f"[{lang}] Disallowed control chars: {ctrl_errors[:10]}"
    assert not tag_errors, f"[{lang}] Tag/placeholder mismatches ({len(tag_errors)}): {tag_errors[:10]}"
    assert not cjk_errors, f"[{lang}] CJK leftovers ({len(cjk_errors)}): {cjk_errors[:10]}"
    assert not uncovered, f"[{lang}] Uncovered non-ASCII glyphs: {sorted(uncovered)}"

    # Format as PopCap LawnStrings.txt (UTF-8 with BOM, CRLF)
    lines = []
    for k in cn_map.keys():
        lines.append(f"[{k}]")
        lines.append(merged[k].replace("\r\n", "\n").replace("\r", "\n"))
        lines.append("")
    out_bytes = ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")

    # Save merged JSON & LawnStrings.txt for repo/audit
    if write_audit:
        with open(os.path.join(TRANS_DIR, f"lawnstrings_{lang}.json"), "w", encoding="utf-8") as f:
            json.dump(merged, f, ensure_ascii=False, indent=2)
        with open(os.path.join(TRANS_DIR, f"LAWNSTRINGS_{lang.upper()}.TXT"), "wb") as f:
            f.write(out_bytes)

    print(f"Audit[{lang}]: {len(merged)}/{len(cn_map)} keys OK | 0 CJK | 0 tag mismatches | 0 uncovered glyphs")
    return merged, out_bytes


def patch_libmain_so(so_bytes: bytes, lang: str) -> bytes:
    buf = bytearray(so_bytes)
    patches = RODATA_PATCHES[lang]
    # Locate .rodata bounds so we only patch inside .rodata
    e_shoff = struct.unpack_from("<Q", buf, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", buf, 58)
    shstr_off = struct.unpack_from("<Q", buf, e_shoff + e_shstrndx * e_shentsize + 24)[0]
    ro_off = ro_sz = 0
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sh_name, _, _, _, sh_offset, sh_size = struct.unpack_from("<IIQQQQ", buf, off)
        end = buf.index(b"\x00", shstr_off + sh_name)
        if buf[shstr_off + sh_name:end] == b".rodata":
            ro_off, ro_sz = sh_offset, sh_size
            break
    assert ro_sz > 0, "Could not find .rodata in libmain.so"

    patched = 0
    for src_s, dst_s in patches.items():
        sb = b"\x00" + src_s.encode("utf-8") + b"\x00"
        db_raw = dst_s.encode("utf-8")
        assert len(db_raw) <= len(src_s.encode("utf-8")), f"RODATA overflow: {src_s} -> {dst_s}"
        db = b"\x00" + db_raw + b"\x00" * (len(src_s.encode("utf-8")) - len(db_raw) + 1)
        idx = buf.find(sb, ro_off, ro_off + ro_sz)
        assert idx != -1, f"RODATA string not found: {src_s}"
        buf[idx:idx + len(sb)] = db
        patched += 1
    print(f"libmain.so[{lang}]: patched {patched}/{len(patches)} .rodata strings safely")
    return bytes(buf)


def read_localized_textures(tex_dir: str) -> dict[str, bytes]:
    tex_map = {}
    for root, _, files in os.walk(tex_dir):
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, tex_dir).replace("\\", "/")
            with open(full, "rb") as f:
                tex_map[rel] = f.read()
    return tex_map


def build_game_resources_zip(
    orig_gr_bytes: bytes,
    lawnstrings_bytes: bytes,
    unicode_png: bytes,
    unicode_txt: bytes,
    tex_dir: str,
) -> tuple[bytes, str]:
    tex_map = read_localized_textures(tex_dir)
    base_bytes = replace_resource_entries(orig_gr_bytes, {
        **tex_map,
        "properties/LawnStrings.txt": lawnstrings_bytes,
        "font/Unicode.png": unicode_png,
        "font/Unicode.txt": unicode_txt,
    })
    assert len(tex_map) == 61, f"Expected 61 textures replaced, got {len(tex_map)}"

    # Vary the ZIP end-of-central-directory comment so SHA-256 starts with '3'..'7'
    # (keeps DEX string_ids strictly sorted between '2026.10.30-repeater-sun-debt' and '8-bit'!)
    # EOCD is at the end (no comment originally -> last 2 bytes are 0x0000)
    assert base_bytes[-22:-18] == b"PK\x05\x06" and base_bytes[-2:] == b"\x00\x00"
    prefix = base_bytes[:-2]
    for nonce in range(10000):
        comment = f"SR{nonce:04d}".encode("ascii")
        cand = prefix + struct.pack("<H", len(comment)) + comment
        h = hashlib.sha256(cand).hexdigest()
        if h[0] in "34567":
            print(f"game-resources.zip: {len(cand):,} bytes, SHA-256={h} (nonce={nonce}, replaced 61/61 textures)")
            return cand, h
    raise RuntimeError("Failed to find valid DEX-sorted SHA-256 prefix")


def replace_resource_entries(orig_gr_bytes: bytes, replacements: dict[str, bytes]) -> bytes:
    out_buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(orig_gr_bytes)) as zin, zipfile.ZipFile(out_buf, "w") as zout:
        missing = replacements.keys() - set(zin.namelist())
        assert not missing, f"Missing replacement targets in game-resources.zip: {sorted(missing)}"
        for info in zin.infolist():
            name = info.filename
            data = replacements[name] if name in replacements else zin.read(info)
            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = zipfile.ZIP_STORED if name.endswith(".so") else info.compress_type
            zi.external_attr = info.external_attr
            zout.writestr(zi, data)
    return out_buf.getvalue()


def build_language_overlay(
    lang: str, lawnstrings: bytes, base_files: set[str], font_files: dict[str, bytes],
) -> bytes:
    textures = read_localized_textures(os.path.join(WORK_DIR, f"textures_{lang}"))
    lawnstrings_path = "properties/LawnStrings.txt"
    assert len(textures) == 61, f"[{lang}] Expected 61 overlay textures, got {len(textures)}"
    assert not textures.keys() & (font_files.keys() | {lawnstrings_path})
    entries = {**textures, **font_files, lawnstrings_path: lawnstrings}
    new_atlases = {name for name in font_files if lang == "vi" and re.fullmatch(r"data/[A-Za-z0-9]+-vi\.png", name)}
    missing = entries.keys() - base_files - new_atlases
    assert not missing, f"[{lang}] Missing overlay targets in game-resources.zip: {sorted(missing)}"

    out_buf = io.BytesIO()
    with zipfile.ZipFile(out_buf, "w") as archive:
        for name, data in sorted(entries.items()):
            archive.writestr(zipfile.ZipInfo(name), data, zipfile.ZIP_DEFLATED)
    print(f"assets/lang_{lang}.zip: {len(entries)} entries, SHA-256={hashlib.sha256(out_buf.getbuffer()).hexdigest()}")
    return out_buf.getvalue()


def patch_classes_dex(dex_bytes: bytes, new_sha256: str) -> bytes:
    assert len(new_sha256) == 64 and new_sha256[0] in "34567"
    old_b = ORIG_GR_SHA256.encode("ascii")
    new_b = new_sha256.encode("ascii")
    count = dex_bytes.count(old_b)
    assert count == 2, f"Expected 2 occurrences of archive SHA-256 in classes.dex, found {count}"
    patched = bytearray(dex_bytes.replace(old_b, new_b))

    # Recompute DEX SHA-1 signature (bytes 32..end -> stored at 12..32)
    sha1 = hashlib.sha1(patched[32:]).digest()
    patched[12:32] = sha1
    # Recompute DEX Adler-32 checksum (bytes 12..end -> stored at 8..12)
    adler = zlib.adler32(patched[12:]) & 0xFFFFFFFF
    struct.pack_into("<I", patched, 8, adler)
    print(f"classes.dex: updated both SHA-256 refs -> {new_sha256[:16]}..., recomputed SHA-1 & Adler-32")
    return bytes(patched)


def is_signature_file(name: str) -> bool:
    if not name.startswith("META-INF/"):
        return False
    base = name[len("META-INF/"):]
    if "/" in base:
        return False
    upper = base.upper()
    return upper == "MANIFEST.MF" or upper.endswith((".SF", ".RSA", ".DSA", ".EC"))


def pack_aligned_apk(
    src_apk: str, dst_unsigned_apk: str, overrides: dict[str, bytes], *,
    omit: tuple[str, ...] = (), native_alignment: int = 4096,
):
    """
    Repack APK preserving original compression per entry, stripping ONLY old JAR
    signature files (keeping META-INF/services/* intact), and aligning STORED
    entries to 4 bytes and uncompressed .so libraries to native_alignment.
    """
    with zipfile.ZipFile(src_apk, "r") as zin, zipfile.ZipFile(dst_unsigned_apk, "w") as zout:
        additions = [zipfile.ZipInfo(name) for name in overrides if name not in zin.namelist()]
        for info in [*zin.infolist(), *additions]:
            name = info.filename
            if name in omit or is_signature_file(name):
                continue
            data = overrides[name] if name in overrides else zin.read(name)

            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = zipfile.ZIP_STORED if name.endswith(".so") else info.compress_type
            zi.external_attr = info.external_attr

            if zi.compress_type == zipfile.ZIP_STORED:
                align = native_alignment if name.endswith(".so") else 4
                # Local file header size = 30 + len(filename_bytes) + len(extra)
                fname_len = len(name.encode("utf-8"))
                cur_pos = zout.fp.tell()
                data_start = cur_pos + 30 + fname_len
                pad = -data_start % align
                if pad:
                    if pad < 4:
                        pad += align
                    zi.extra = struct.pack("<HH", 0xD935, pad - 4) + b"\x00" * (pad - 4)

            zout.writestr(zi, data)

    verify_apk_alignment(dst_unsigned_apk, native_alignment)


def verify_apk_alignment(apk_path: str, native_alignment: int = 4096):
    with zipfile.ZipFile(apk_path, "r") as zchk, open(apk_path, "rb") as raw:
        for info in zchk.infolist():
            if info.filename.endswith(".so") and info.compress_type != zipfile.ZIP_STORED:
                raise ValueError(f"Compressed native library: {info.filename}")
            if info.compress_type == zipfile.ZIP_STORED:
                raw.seek(info.header_offset + 26)
                fn_len, ex_len = struct.unpack("<HH", raw.read(4))
                data_off = info.header_offset + 30 + fn_len + ex_len
                req = native_alignment if info.filename.endswith(".so") else 4
                if data_off % req:
                    raise ValueError(f"Misaligned STORED entry {info.filename}: offset={data_off} mod {req} != 0")


def sign_apk(unsigned_apk: str, final_apk: str, *, sign_tmp: str | None = None,
             apksigner_jar: str | None = None, replace_existing: bool = False):
    sign_tmp = sign_tmp or os.path.join(WORK_DIR, "sign_tmp")
    if os.path.exists(sign_tmp):
        shutil.rmtree(sign_tmp)
    os.makedirs(sign_tmp, exist_ok=True)

    cmd = [
        JAVA_EXE, "-jar", UBER_SIGNER,
        "--apks", unsigned_apk,
        "--out", sign_tmp,
        "--ks", KEYSTORE,
        "--ksAlias", KEY_ALIAS,
        "--ksPass", KEYSTORE_PASS,
        "--ksKeyPass", KEY_PASS,
        "--skipZipAlign",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout)
        print(res.stderr)
        raise RuntimeError(f"uber-apk-signer failed (rc={res.returncode})")

    signed_candidates = [os.path.join(sign_tmp, f) for f in os.listdir(sign_tmp) if f.endswith(".apk")]
    assert len(signed_candidates) == 1, f"Expected 1 signed APK, found {signed_candidates}"

    if apksigner_jar is not None:
        signed_apk = signed_candidates[0]
        verify_apk_alignment(signed_apk, native_alignment=16384)
        verification = subprocess.run(
            [JAVA_EXE, "-jar", apksigner_jar, "verify", "--verbose", signed_apk],
            capture_output=True, text=True,
        )
        print(verification.stdout, end="")
        verification.check_returncode()
        for version in (2, 3):
            if f"Verified using v{version} scheme (APK Signature Scheme v{version}): true" not in verification.stdout:
                raise RuntimeError(f"Signed APK failed APK Signature Scheme v{version} verification")
        print("Signed APK alignment verified: 4B STORED / 16KiB native libraries")
        output_dir = os.path.dirname(final_apk)
        os.makedirs(output_dir, exist_ok=True)
        if replace_existing:
            # Create the candidate in output so it inherits the host read ACLs.
            fd, candidate = tempfile.mkstemp(prefix=".rebuild-", suffix=".apk", dir=output_dir)
            try:
                with os.fdopen(fd, "wb") as release, open(signed_apk, "rb") as signed:
                    shutil.copyfileobj(signed, release)
                os.replace(candidate, final_apk)
            finally:
                if os.path.exists(candidate):
                    os.unlink(candidate)
        else:
            with open(signed_apk, "rb") as signed, open(final_apk, "xb") as release:
                shutil.copyfileobj(signed, release)
        return

    os.makedirs(os.path.dirname(final_apk), exist_ok=True)
    shutil.move(signed_candidates[0], final_apk)

    # Verify signature with uber-apk-signer --verify
    v = subprocess.run([JAVA_EXE, "-jar", UBER_SIGNER, "--verify", "--apks", final_apk], capture_output=True, text=True)
    if v.returncode != 0 or "verify" not in v.stdout.lower():
        print(v.stdout)
        print(v.stderr)
        raise RuntimeError(f"Signature verification failed for {final_apk}")


def build_multi_edition(build_id: str, orig_gr: bytes, orig_so: bytes, native_hook: str | None,
                        *, replace_existing: bool = False) -> dict:
    import sys
    import build_vi_font
    from build_multi_dex import BUILD_TOOLS, build_multi_dex
    from build_popcap_vi import NATIVE_CHARS, build_popcap_fonts
    multilang_dir = r"D:\Torotic\PC\PVZ\unity_multilang"
    if multilang_dir not in sys.path:
        sys.path.insert(0, multilang_dir)
    import axml_patch

    final_path = os.path.join(OUT_DIR, f"PvZ-Shenren-{GAME_VERSION}-CN-EN-VI-{build_id}.apk")
    if os.path.exists(final_path) and not replace_existing:
        raise FileExistsError(f"Multi edition releases are immutable: {final_path}")
    hook_entry = "lib/arm64-v8a/libheagon_shenren_lang.so"
    hook_path = native_hook or os.path.join(WORKSPACE, "native", "dist", "arm64-v8a", os.path.basename(hook_entry))
    with open(hook_path, "rb") as hook:
        hook_bytes = hook.read()

    with tempfile.TemporaryDirectory(prefix="multi-", dir=WORK_DIR) as scratch:
        base_sha = hashlib.sha256(orig_gr).hexdigest()
        overrides = {hook_entry: hook_bytes}
        overlay_shas = {}
        with zipfile.ZipFile(io.BytesIO(orig_gr)) as base:
            base_files = {info.filename for info in base.infolist() if not info.is_dir()}
            for lang, chars in (("en", build_vi_font.EN_CHARS), ("vi", build_vi_font.VI_CHARS)):
                png, descriptor, coverage = build_vi_font.build_unicode_font(
                    base, chars, native_chars=NATIVE_CHARS if lang == "vi" else "",
                )
                fonts = {
                    build_vi_font.ATLAS_PATH: png,
                    build_vi_font.DESCRIPTOR_PATH: descriptor,
                }
                if lang == "vi":
                    fonts.update(build_popcap_fonts(base))
                    vi_entry_count = 62 + len(fonts)
                _, lawnstrings = load_and_audit_translations(lang, coverage, write_audit=False)
                overlay = build_language_overlay(lang, lawnstrings, base_files, fonts)
                overrides[f"assets/lang_{lang}.zip"] = overlay
                overrides[f"lib/arm64-v8a/libmain_{lang}.so"] = patch_libmain_so(orig_so, lang)
                overlay_shas[lang] = hashlib.sha256(overlay).hexdigest()

        overrides["classes.dex"], overrides["classes2.dex"] = build_multi_dex(
            SOURCE_APK, JAVA_EXE, scratch, base_sha, overlay_shas, vi_entry_count,
        )
        with zipfile.ZipFile(SOURCE_APK) as src_apk:
            overrides["AndroidManifest.xml"] = axml_patch.add_relaunch_activity(
                src_apk.read("AndroidManifest.xml"),
                "io.github.wszqkzqk.pvzportable.MultiLanguage$RestartActivity",
            )
        unsigned_path = os.path.join(scratch, "unsigned_multi.apk")
        # extractNativeLibs is false. Align every directly mapped library for
        # 16 KiB devices as well as the required 4 KiB boundary.
        pack_aligned_apk(SOURCE_APK, unsigned_path, overrides, native_alignment=16384)
        sign_apk(unsigned_path, final_path, sign_tmp=os.path.join(scratch, "sign"),
                 apksigner_jar=str(BUILD_TOOLS / "lib/apksigner.jar"), replace_existing=replace_existing)

    result = {
        "file": os.path.basename(final_path),
        "size": os.path.getsize(final_path),
        "sha256": sha256_file(final_path),
        "game_resources_sha256": base_sha,
        "language_overlay_sha256": overlay_shas,
    }
    print(f"BUILT CN-EN-VI: {final_path} ({result['size']:,} B, SHA-256={result['sha256']})")
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="B.0.1", help="Build ID (e.g. B.0.1)")
    ap.add_argument("--editions", nargs="+", choices=("cn", "en", "vi", "multi"),
                    default=["cn", "en", "vi"], help="Editions to build (default: cn en vi)")
    ap.add_argument("--native-hook", help="ARM64 Options hook to package in the multi edition")
    ap.add_argument("--replace-existing", action="store_true", help="Replace the requested multi-edition APK")
    args = ap.parse_args()
    build_id = args.build
    assert re.match(r"^B\.\d+\.\d+$", build_id), f"Invalid build ID: {build_id}"

    # 1. Verify upstream source APK SHA-256
    src_sha = sha256_file(SOURCE_APK)
    assert src_sha == EXPECTED_SOURCE_SHA256, f"Source SHA-256 mismatch: {src_sha}"
    print(f"Verified upstream source APK SHA-256: {src_sha}")

    editions = set(args.editions)
    if args.replace_existing and editions != {"multi"}:
        ap.error("--replace-existing requires --editions multi")
    # Read original game-resources.zip, libmain.so, classes.dex
    with zipfile.ZipFile(SOURCE_APK, "r") as zsrc:
        orig_gr = zsrc.read("assets/game-resources.zip")
        orig_so = zsrc.read("lib/arm64-v8a/libmain.so")
        orig_dex = zsrc.read("classes.dex")

    results = {
        "game_version": GAME_VERSION,
        "build_id": build_id,
        "source_apk": os.path.basename(SOURCE_APK),
        "source_sha256": src_sha,
        "variants": {},
    }

    os.makedirs(OUT_DIR, exist_ok=True)

    # Variant 1: CN-Raw (exact official game-resources.zip, libmain.so, classes.dex; unified Heagon signature)
    if "cn" in editions:
        cn_unsigned = os.path.join(WORK_DIR, "unsigned_cn.apk")
        cn_final = os.path.join(OUT_DIR, f"PvZ-Shenren-{GAME_VERSION}-CN-Raw-{build_id}.apk")
        pack_aligned_apk(SOURCE_APK, cn_unsigned, {})
        sign_apk(cn_unsigned, cn_final)
        results["variants"]["CN-Raw"] = {
            "file": os.path.basename(cn_final),
            "size": os.path.getsize(cn_final),
            "sha256": sha256_file(cn_final),
        }
        print(f"BUILT CN-Raw: {cn_final} ({results['variants']['CN-Raw']['size']:,} B)")

    # Variants 2 & 3: EN and VI
    for lang, label in [("en", "EN"), ("vi", "VI")]:
        if lang not in editions:
            continue
        import build_vi_font
        chars = build_vi_font.EN_CHARS if lang == "en" else build_vi_font.VI_CHARS
        with zipfile.ZipFile(io.BytesIO(orig_gr)) as base:
            unicode_png, unicode_txt, available_unicode = build_vi_font.build_unicode_font(base, chars)
        _, ls_bytes = load_and_audit_translations(lang, available_unicode)
        tex_dir = os.path.join(WORK_DIR, f"textures_{lang}")
        new_gr, new_gr_sha = build_game_resources_zip(orig_gr, ls_bytes, unicode_png, unicode_txt, tex_dir)
        new_dex = patch_classes_dex(orig_dex, new_gr_sha)
        new_so = patch_libmain_so(orig_so, lang)

        unsigned_path = os.path.join(WORK_DIR, f"unsigned_{lang}.apk")
        final_path = os.path.join(OUT_DIR, f"PvZ-Shenren-{GAME_VERSION}-{label}-{build_id}.apk")
        pack_aligned_apk(
            SOURCE_APK,
            unsigned_path,
            {
                "assets/game-resources.zip": new_gr,
                "classes.dex": new_dex,
                "lib/arm64-v8a/libmain.so": new_so,
            },
        )
        sign_apk(unsigned_path, final_path)
        results["variants"][label] = {
            "file": os.path.basename(final_path),
            "size": os.path.getsize(final_path),
            "sha256": sha256_file(final_path),
            "game_resources_sha256": new_gr_sha,
        }
        print(f"BUILT {label}: {final_path} ({results['variants'][label]['size']:,} B)")

    if "multi" in editions:
        results["variants"]["CN-EN-VI"] = build_multi_edition(
            build_id, orig_gr, orig_so, args.native_hook, replace_existing=args.replace_existing,
        )

    if editions - {"multi"}:
        manifest_path = os.path.join(OUT_DIR, f"checksums-{GAME_VERSION}-{build_id}.json")
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
        print(f"\nBuilt & verified {len(results['variants'])} APKs. Checksums saved to {manifest_path}")


if __name__ == "__main__":
    main()
