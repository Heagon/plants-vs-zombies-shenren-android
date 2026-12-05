# PvZ Shenren Edition `v2026.10.30` (`B.0.8`) — All-in-One Tri-Lingual APK (`CN + EN + VI`)

Unified **All-in-One (`简体中文` + `English` + `Tiếng Việt`)** Android release of **Plants vs. Zombies: Shenren Edition** (*植物大战僵尸：神人版* / *Bản Thần Nhân*) — powered by **PvZ-Portable** (`io.github.wszqkzqk.pvzportable.shenren`, `versionCode 2026103001`).

> Release Tag: **[`v2026.10.30-B.0.8`](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.8)** · Changelog: **[`CHANGELOG.md`](https://github.com/Heagon/plants-vs-zombies-shenren-android/blob/main/CHANGELOG.md)**

---

## What's Fixed & New in `B.0.8` · Sửa Lỗi & Điểm Mới Trên Bản `B.0.8`

- **Fixed Corrupted Vietnamese PopCap Fonts Across All UI Families (`build_popcap_vi.py`, `verify_vi_font.py`):**
  - Replaced mixed fallback bitmap glyphs in `ImageFont::DrawStringEx` with native per-font Vietnamese glyphs and matched PopCap texture layers across all 20 UI font descriptors (`BrianneTod12/16/32*`, `DwarvenTodcraft12/15/18/24/36*`, `HouseofTerror16/20/28`, `ContinuumBold14*`, `Pico129`, `Pix118Bold`).
  - Eliminated vertical baseline dropping on Almanac body descriptions (`Độ bền`, `Sát thương`, `Đặc điểm`, `Chăm chỉ`), restored uniform gold/carved gradients (`ĐẬU BẮN`) and full green stone-button outlines (`ĐỘI NGŨ`, `NGÔN NGỮ: TIẾNG VIỆT`), aligned small-caps height (`THIẾU XU`, `BẠN CHƯA ĐỦ XU...`), fixed `Menu chính` / `₫` / `ĩ` offsets, and removed `HouseofTerror28` cell bleed.
- **Unified All-in-One APK (`简体中文` · `English` · `Tiếng Việt`) + 2-Step Options Language Picker:**
  - Keeps 1-APK switching via **Options (`Cài đặt`) → Active Language → Confirm / Cancel** (`:relaunch`), `1,003` localized strings, `61` localized UI textures per language, and **zero floating pill**.
- **100% Save-Safe In-Place Upgrade (`adb install -r`):** Shares identical package ID, `versionCode`, and unified Release Keystore as `B.0.7` / `B.0.2`.
- **Hardware QA Verified (`TECNO LG8n`, Android 12):** Verified live screenshots of Almanac Plants (`ĐẬU BẮN` heading + body card), Options (`ĐỘI NGŨ`, `NGÔN NGỮ: TIẾNG VIỆT`), and Crazy Dave's Shop (`THIẾU XU`, `Menu chính`, `Hết hàng`) with crisp baselines, intact diacritics, and uniform coloring.

## Checksum & File Info

| File | Exact Byte Size | Size | SHA-256 |
| :--- | :---: | :---: | :--- |
| `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.8.apk` | `96,011,401` B | `91.56 MiB` (`96.0 MB`) | `8e727acec2c9873dd40a4ad16e9eeb8f6d34e9dbcccf29c68b777d68146634a4` |

- **Upstream Official Source (`v2026.10.30`):** `e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de` (`60,732,478` bytes)
- **Unified Signing Certificate SHA-256:** `0240760843400889e49e0030ea741eace8e6e97d64b47c560d609438943339f2`

## Credits & Copyright Notice · Ghi Công & Bản Quyền

- **Full Credits & Official Sources:** [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-shenren-android/blob/main/CREDITS.md)
- **Original Mod Creator:** **灵风-_- (Lingfeng-_-)** — [Official Bilibili Space](https://space.bilibili.com/1790214341) · [Official Pinned Download Post](https://www.bilibili.com/opus/1061489158520832022) · [Official Quark Release](https://pan.quark.cn/s/5179317f2d73) (clickable **`灵风-_-`** link preserved inside Play Notice).
- **Upstream Open-Source Engine:** **wszqkzqk & PvZ-Portable Contributors** — [`wszqkzqk/PvZ-Portable`](https://github.com/wszqkzqk/PvZ-Portable).
- **English & Vietnamese Localization, Typography, Textures & Android Packaging:** **Heagon** (<https://github.com/Heagon>).
- **Open-Source Tools:** Python, [Pillow](https://python-pillow.org/), [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer).
- **Trademark & Non-Commercial Disclaimer:** *Plants vs. Zombies* is a registered trademark of **PopCap Games / Electronic Arts Inc. (EA)** (<https://www.ea.com/games/plants-vs-zombies>). This project is a **100% free, ad-free, non-commercial** fan localization — never buy or sell this APK.
