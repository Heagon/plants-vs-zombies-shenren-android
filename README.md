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
  <a href="https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.8"><img src="https://img.shields.io/badge/Game%20Version-v2026.10.30-2ea44f?style=flat-square" alt="v2026.10.30"/></a>
  <a href="https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.8"><img src="https://img.shields.io/badge/Release-B.0.8-8957e5?style=flat-square" alt="Release B.0.8"/></a>
  <img src="https://img.shields.io/badge/Strings-1,003%20Localized-d29922?style=flat-square" alt="1,003 Strings"/>
  <img src="https://img.shields.io/badge/UI%20Textures-61%20Patched-1f6feb?style=flat-square" alt="53 Textures"/>
  <img src="https://img.shields.io/badge/Arch-ARM64-6e7681?style=flat-square" alt="ARM64"/>
</p>

</div>

---

<a id="downloads"></a>
## APK Downloads (`v2026.10.30-B.0.8`)

One unified **All-in-One APK (`简体中文` · `English` · `Tiếng Việt`)** containing all three editions. `B.0.8` rebuilds native PopCap Vietnamese font layers (`BrianneTod*`, `DwarvenTodcraft*`, `HouseofTerror*`, `ContinuumBold14*`, `Pico129`, `Pix118Bold`) so all diacritics, green/gold color layers, and small-caps render crisply. Open **Options** in-game and tap the active-language button to pick a language with a **2-step Confirm / Cancel popup** (`Cancel` stays in-game; `Confirm` relaunches cleanly while keeping all save data). Same package ID (`io.github.wszqkzqk.pvzportable.shenren`), `versionCode` (`2026103001`), and unified signing certificate (`install -r` over `B.0.7` / `B.0.2` preserves saves).

| Edition | Language | Package File | Size | Download |
| :--- | :--- | :--- | :---: | :---: |
| **All-in-One** · `B.0.8` | `简体中文` · `English` · `Tiếng Việt` | `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.8.apk` | `91.56 MiB` (`96.0 MB`) | [<img src="assets/btn-dl-en-stable.svg" height="30" alt="Download All-in-One APK"/>](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/download/v2026.10.30-B.0.8/PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.8.apk) |

### Verify Checksums (`SHA-256`)

| File | Exact Byte Size | SHA-256 Checksum |
| :--- | :---: | :--- |
| `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.8.apk` | `96,011,401` | `8e727acec2c9873dd40a4ad16e9eeb8f6d34e9dbcccf29c68b777d68146634a4` |

- **Upstream Official Source (`v2026.10.30`):** `e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de` (`60,732,478` bytes)
- **Signing Certificate SHA-256:** `0240760843400889e49e0030ea741eace8e6e97d64b47c560d609438943339f2`
---

## Highlights & Engineering Coverage

- **100% Text Localization (`1,003 / 1,003` Keys):** Every custom Shenren plant, zombie, tooltip, Almanac entry, Crazy Dave dialogue, Mini-Game, Puzzle, Survival mode, Shop item, Options dialog, and Credit line is translated in both `EN` and `VI` with `0` missing keys, `0` tag/placeholder mismatches, and `0` CJK leaks.
- **Native PopCap Vietnamese Bitmap Fonts (All `20` UI Font Variants):** Built crisp native PopCap bitmap glyphs & color/outline layers across `BrianneTod*`, `DwarvenTodcraft*`, `HouseofTerror*`, `ContinuumBold14*`, `Pico129`, and `Pix118Bold` (fixing broken baselines, small-caps mismatch, flat white diacritic chars, `₫`/`ĩ`, and atlas bleed) while extending `font/Unicode.png`.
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
