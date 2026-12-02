#!/usr/bin/env python3
"""
Build & audit all 3 PvZ Shenren Edition Android APKs (v2026.10.30):
  - PvZ-Shenren-2026.10.30-CN-Raw-B.<x.y>.apk
  - PvZ-Shenren-2026.10.30-EN-B.<x.y>.apk
  - PvZ-Shenren-2026.10.30-VI-B.<x.y>.apk

All 3 share identical applicationId (`io.github.wszqkzqk.pvzportable.shenren`),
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
import sys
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
KEYSTORE_PASS = os.environ.get("PVZ_KS_PASS", "")
KEY_ALIAS = os.environ.get("PVZ_KS_ALIAS", "")
KEY_PASS = os.environ.get("PVZ_KS_KEY_PASS", "")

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


def load_and_audit_translations(lang: str, available_unicode: set[str]) -> tuple[dict[str, str], bytes]:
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

        # Check glyph coverage (ASCII 0..127 handled by data/*.txt; >127 handled by font/Unicode.txt)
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


def build_game_resources_zip(
    orig_gr_bytes: bytes,
    lawnstrings_bytes: bytes,
    unicode_png: bytes,
    unicode_txt: bytes,
    tex_dir: str,
) -> tuple[bytes, str]:
    # Collect all localized textures
    tex_map = {}
    for root, _, files in os.walk(tex_dir):
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, tex_dir).replace("\\", "/")
            with open(full, "rb") as f:
                tex_map[rel] = f.read()

    # Build new game-resources.zip in memory
    out_buf = io.BytesIO()
    replaced_tex = set()
    replaced_ls = False
    replaced_upng = False
    replaced_utxt = False

    with zipfile.ZipFile(io.BytesIO(orig_gr_bytes), "r") as zin, zipfile.ZipFile(out_buf, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            if name == "properties/LawnStrings.txt":
                data = lawnstrings_bytes
                replaced_ls = True
            elif name == "font/Unicode.png":
                data = unicode_png
                replaced_upng = True
            elif name == "font/Unicode.txt":
                data = unicode_txt
                replaced_utxt = True
            elif name in tex_map:
                data = tex_map[name]
                replaced_tex.add(name)
            else:
                data = zin.read(name)

            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zout.writestr(zi, data)

    assert replaced_ls and replaced_upng and replaced_utxt, "Missing core asset replacement in game-resources.zip"
    unmatched = set(tex_map.keys()) - replaced_tex
    assert not unmatched, f"Silent texture skip detected! Unmatched: {sorted(unmatched)}"
    assert len(replaced_tex) == 61, f"Expected 61 textures replaced, got {len(replaced_tex)}"

    # Grind a 4-byte ZIP end-of-central-directory comment so SHA-256 starts with '3'..'7'
    # (keeps DEX string_ids strictly sorted between '2026.10.30-repeater-sun-debt' and '8-bit'!)
    base_bytes = out_buf.getvalue()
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


def pack_aligned_apk(src_apk: str, dst_unsigned_apk: str, overrides: dict[str, bytes]):
    """
    Repack APK preserving original compression per entry, stripping ONLY old JAR
    signature files (keeping META-INF/services/* intact), and aligning STORED
    entries to 4 bytes and uncompressed .so libraries to 4096 bytes.
    """
    with zipfile.ZipFile(src_apk, "r") as zin, zipfile.ZipFile(dst_unsigned_apk, "w") as zout:
        for info in zin.infolist():
            name = info.filename
            if is_signature_file(name):
                continue
            data = overrides[name] if name in overrides else zin.read(name)

            zi = zipfile.ZipInfo(name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr

            if zi.compress_type == zipfile.ZIP_STORED:
                align = 4096 if name.endswith(".so") else 4
                # Local file header size = 30 + len(filename_bytes) + len(extra)
                fname_len = len(name.encode("utf-8"))
                cur_pos = zout.fp.tell()
                data_start = cur_pos + 30 + fname_len
                rem = data_start % align
                if rem != 0:
                    pad = align - rem
                    zi.extra = b"\x00" * pad

            zout.writestr(zi, data)

    # Verify alignment of every STORED entry in dst_unsigned_apk
    with zipfile.ZipFile(dst_unsigned_apk, "r") as zchk:
        for info in zchk.infolist():
            if info.compress_type == zipfile.ZIP_STORED:
                with open(dst_unsigned_apk, "rb") as f:
                    f.seek(info.header_offset + 26)
                    fn_len, ex_len = struct.unpack("<HH", f.read(4))
                data_off = info.header_offset + 30 + fn_len + ex_len
                req = 4096 if info.filename.endswith(".so") else 4
                assert data_off % req == 0, f"Misaligned STORED entry {info.filename}: offset={data_off} mod {req} != 0"


def sign_apk(unsigned_apk: str, final_apk: str):
    sign_tmp = os.path.join(WORK_DIR, "sign_tmp")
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
    os.makedirs(os.path.dirname(final_apk), exist_ok=True)
    shutil.move(signed_candidates[0], final_apk)

    # Verify signature with uber-apk-signer --verify
    v = subprocess.run([JAVA_EXE, "-jar", UBER_SIGNER, "--verify", "--apks", final_apk], capture_output=True, text=True)
    if v.returncode != 0 or "verify" not in v.stdout.lower():
        print(v.stdout)
        print(v.stderr)
        raise RuntimeError(f"Signature verification failed for {final_apk}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", default="B.0.1", help="Build ID (e.g. B.0.1)")
    args = ap.parse_args()
    build_id = args.build
    assert re.match(r"^B\.\d+\.\d+$", build_id), f"Invalid build ID: {build_id}"

    # 1. Verify upstream source APK SHA-256
    src_sha = sha256_file(SOURCE_APK)
    assert src_sha == EXPECTED_SOURCE_SHA256, f"Source SHA-256 mismatch: {src_sha}"
    print(f"Verified upstream source APK SHA-256: {src_sha}")

    # 2. Load Vietnamese Unicode font assets
    sys.path.insert(0, os.path.join(WORKSPACE, "scripts"))
    import build_vi_font
    unicode_png, unicode_txt, available_unicode = build_vi_font.build_unicode_font()

    # 3. Read original game-resources.zip, libmain.so, classes.dex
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

    manifest_path = os.path.join(OUT_DIR, f"checksums-{GAME_VERSION}-{build_id}.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"\nALL 3 APKs BUILT & VERIFIED! Checksums saved to {manifest_path}")


if __name__ == "__main__":
    main()
