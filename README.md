# PvZ Shenren Edition Android APK – English, Việt hóa & Chinese

Unofficial **Plants vs. Zombies: Shenren Edition** (`植物大战僵尸：神人版` / `Bản Thần Nhân`) Android APK downloads in **English (`EN`)**, **Vietnamese (`VI` / Việt hóa)**, and **Original Simplified Chinese (`CN-Raw`)**.

[Download APK](#downloads) · [Install guide](docs/INSTALL.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.cn.md) · [Credits & original sources](CREDITS.md#original-sources) · [Build history](CHANGELOG.md)

<div align="center">

<img src="assets/hero-en.svg" alt="Plants vs. Zombies: Shenren Edition — Android" width="100%"/>

<br/>

<p>
  <a href="README.md"><img src="assets/lang-en-active.svg" alt="English" height="36"/></a>&nbsp;
  <a href="README.vi.md"><img src="assets/lang-vi.svg" alt="Bản Việt Hóa" height="36"/></a>&nbsp;
  <a href="README.cn.md"><img src="assets/lang-cn.svg" alt="简体中文" height="36"/></a>
</p>

<p>
  <a href="https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.2"><img src="https://img.shields.io/badge/Game%20Version-v2026.10.30-2ea44f?style=flat-square" alt="v2026.10.30"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.2"><img src="https://img.shields.io/badge/Release-B.0.2-8957e5?style=flat-square" alt="Release B.0.2"/></a>
  <img src="https://img.shields.io/badge/Strings-1,003%20Localized-d29922?style=flat-square" alt="1,003 Strings"/>
  <img src="https://img.shields.io/badge/UI%20Textures-61%20Patched-1f6feb?style=flat-square" alt="53 Textures"/>
  <img src="https://img.shields.io/badge/Arch-ARM64-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

<a id="downloads"></a>
## APK Downloads

Release `v2026.10.30-B.0.2` provides all **three Android APKs (`EN`, `VI`, and `CN-Raw`)**. All three APKs share the same package ID (`io.github.wszqkzqk.pvzportable.shenren`), Android `versionCode` (`2026103001`), and Heagon's unified release signing certificate, with automatic `archive_sha256` resource re-extraction so you can **switch languages in-place (`CN-Raw` ↔ `EN` ↔ `VI`) while preserving your save data**. See the [installation & save-preservation guide](docs/INSTALL.md).

| Edition | Language | Package File | Size | Download |
| :--- | :--- | :--- | :---: | :---: |
| **English** · `B.0.2` | English (`EN`) | `PvZ-Shenren-2026.10.30-EN-B.0.2.apk` | `56.97 MiB` | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Download EN"/>](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/download/v2026.10.30-B.0.2/PvZ-Shenren-2026.10.30-EN-B.0.2.apk) |
| **Vietnamese** · `B.0.2` | Tiếng Việt (`VI`) | `PvZ-Shenren-2026.10.30-VI-B.0.2.apk` | `57.00 MiB` | [<img src="assets/btn-dl-vi-stable.svg" height="30" alt="Download VI"/>](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/download/v2026.10.30-B.0.2/PvZ-Shenren-2026.10.30-VI-B.0.2.apk) |
| **Chinese Raw** · `B.0.2` | 简体中文 (`CN-Raw`) | `PvZ-Shenren-2026.10.30-CN-Raw-B.0.2.apk` | `58.05 MiB` | [<img src="assets/btn-dl-cn-stable.svg" height="30" alt="Download CN-Raw"/>](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/download/v2026.10.30-B.0.2/PvZ-Shenren-2026.10.30-CN-Raw-B.0.2.apk) |

### Verify Checksums (`SHA-256`)

| File | Exact Byte Size | SHA-256 Checksum |
| :--- | :---: | :--- |
| `PvZ-Shenren-2026.10.30-EN-B.0.2.apk` | `59,735,408` | `3beee00045ac08372c146141c9e23c99887a0cda45c9ad9933f45f5c7c056fcc` |
| `PvZ-Shenren-2026.10.30-VI-B.0.2.apk` | `59,764,083` | `dc336b855d0f1ecc50637464b1d7c44ef238cee4207670d5346e55f3add8c7f0` |
| `PvZ-Shenren-2026.10.30-CN-Raw-B.0.2.apk` | `60,865,905` | `13b6b044e628e88acdf34be9175220321c5fbbb0b8d0a87e36307934d958f92e` |

- **Upstream Official Source (`v2026.10.30`):** `e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de` (`60,732,478` bytes)

---

## Highlights & Engineering Coverage

- **100% Text Localization (`1,003 / 1,003` Keys):** Every custom Shenren plant, zombie, tooltip, Almanac entry, Crazy Dave dialogue, Mini-Game, Puzzle, Survival mode, Shop item, Options dialog, and Credit line is translated in both `EN` and `VI` with `0` missing keys, `0` tag/placeholder mismatches, and `0` CJK leaks.
- **Crisp Vietnamese & Latin-Extended Bitmap Font (`+161` Glyphs):** Extended `font/Unicode.png` (`4096×4096`, `LA`) and `font/Unicode.txt` with `161` proportional Vietnamese & Latin-Extended glyphs (`0` uncovered codepoints) and stripped opaque black boxes from `data/HouseofTerror28.png`.
- **61 Localized UI Textures (EN & VI):** Play Notice (keeping the clickable **`灵风-_-`** creator badge intact), Title Logo, Main Menu wooden signs & carved tombstone mode buttons, bottom icons, Options header, Shop sign, Almanac legend, Flag Meter, battle banners, and all 7 dark-ink Zombie Notes.
- **Real-Device Verified (`TECNO LG8n`, `arm64-v8a`):** Verified smooth native SDL2 performance across Title, Play Notice, Main Menu, Options, Help, Almanac (Plants & Zombies), Shop, Adventure, Mini-Games, Puzzle, Survival, and bidirectional in-place `CN-Raw → VI → EN → CN-Raw` switching with `0` fatal crashes.

---

## Screenshots (Real Device Verification)

| Vietnamese Title (`VI`) | Vietnamese Play Notice (`VI`) | Vietnamese Main Menu (`VI`) |
| :---: | :---: | :---: |
| <img src="screenshots/vi_01_title.png" alt="VI Title" width="280"/> | <img src="screenshots/vi_02_notice.png" alt="VI Notice" width="280"/> | <img src="screenshots/vi_03_menu.png" alt="VI Menu" width="280"/> |
| **Almanac Plants (`VI`)** | **Mini-Games Live (`VI`)** | **English Title (`EN`)** |
| <img src="screenshots/vi_06_almanac_plants.png" alt="VI Almanac" width="280"/> | <img src="screenshots/vi_10_minigame_live.png" alt="VI Mini-Game" width="280"/> | <img src="screenshots/en_01_title.png" alt="EN Title" width="280"/> |

---

## Documentation

- [Installation, Language Switching & Save Preservation Guide](docs/INSTALL.md)
- [Build History & Changelog](CHANGELOG.md)
- [Full Credits & Copyright Disclaimer](CREDITS.md)
- [Build Scripts (`tools/`) & Translations (`translations/`)](tools/)

---

## Credits & Copyright Notice

- **Original Mod Creator:** **灵风-_- (Lingfeng-_-)** — [Official Bilibili Space](https://space.bilibili.com/1790214341) · [Official Pinned Download Post](https://www.bilibili.com/opus/1061489158520832022) · [Official Quark Release](https://pan.quark.cn/s/5179317f2d73).
- **Upstream Open-Source Engine:** **wszqkzqk** — [`wszqkzqk/PvZ-Portable`](https://github.com/wszqkzqk/PvZ-Portable).
- **English & Vietnamese Localization, Typography, Textures & Android Packaging:** **Heagon** (<https://github.com/Heagon>).
- **Trademark Disclaimer:** *Plants vs. Zombies* is a trademark of **PopCap Games / Electronic Arts**. This project is strictly a **free, non-commercial fan localization** — never pay for APKs anywhere. See [`CREDITS.md`](CREDITS.md) for full acknowledgments.
