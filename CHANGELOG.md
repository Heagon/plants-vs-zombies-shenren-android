# Changelog / Lịch Sử Phát Hành

## [`v2026.10.30-B.0.8`](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.8) (2026-12-05)

- **Fixed All Vietnamese PopCap Bitmap Fonts (`tools/build_popcap_vi.py`, `tools/verify_vi_font.py`):**
  - Replaced mixed fallback routing in `ImageFont::DrawStringEx` with native PopCap bitmap glyphs & matched multi-layer color/outline sets across all 20 UI fonts (`BrianneTod12/16/32*`, `DwarvenTodcraft12/15/18/24/36*`, `HouseofTerror16/20/28`, `ContinuumBold14*`, `Pico129`, `Pix118Bold`).
  - Eliminated subscript-like baseline dropping in Almanac descriptions (`Độ bền`, `Sát thương`, `Đặc điểm`, `Chăm chỉ`), restored uniform gold/carved texture on `ĐẬU BẮN` and full green fill on Options stone buttons (`ĐỘI NGŨ`, `NGÔN NGỮ: TIẾNG VIỆT`), aligned small-caps height (`THIẾU XU`, `BẠN CHƯA ĐỦ XU...`), fixed `Menu chính` / `₫` / `ĩ` metrics, and eliminated `HouseofTerror28` vertical bleed.
- **Hardware QA Verified (`TECNO LG8n`):** Save-safe update (`install -r`) verified live across Almanac Plants (`ĐẬU BẮN`), Options (`ĐỘI NGŨ`, `NGÔN NGỮ: TIẾNG VIỆT`), and Crazy Dave's Shop (`THIẾU XU`, `Menu chính`, `Hết hàng`). ([Release Notes](RELEASE_NOTES-2026.10.30-B.0.8.md))

### Release Artifacts (`SHA-256`)

- `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.8.apk` (`96,011,401` B) — `8e727acec2c9873dd40a4ad16e9eeb8f6d34e9dbcccf29c68b777d68146634a4`

## [`v2026.10.30-B.0.7`](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.7) (2026-12-05)

- **Unified All-in-One APK (`CN + EN + VI` in 1 APK):** Merged **简体中文**, **English**, and **Tiếng Việt** into [`PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.7.apk`](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/download/v2026.10.30-B.0.7/PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.7.apk) (`87,803,386` B / `83.74 MiB`), retaining all `1,003` localized strings, `61` localized UI textures/lang, and `+161` Vietnamese bitmap glyphs.
- **In-Game Options 2-Step Language Picker + Confirm/Cancel (`build_multi_dex.py`):** Replaced floating language buttons with an active-language button in Options opening Popup 1 (`✓` on active) -> Popup 2 (**Confirm / Cancel**), cleanly triggering `:relaunch` with `FLAG_ACTIVITY_MULTIPLE_TASK` (zero BAL abort) while keeping Cancel safe.
- **Hardware QA Verified (`TECNO LG8n`):** Save `ShenrenFull!` preserved (`install -r`), Cancel returns to Options without restarting, Confirm relaunches cleanly into Vietnamese. ([Release Notes](RELEASE_NOTES-2026.10.30-B.0.7.md))

### Release Artifacts (`SHA-256`)

- `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.7.apk` (`87,803,386` B) — `c17993dcf34bf07f1ed80b6581ecfb239af512d25bc2126a7d8a0af49e18f967`

## `v2026.10.30-B.0.2` (2026-12-03)

- **UI Localization Polish (`61` textures per language, up from `53`):**
  - Localized Zen Garden Shop key button (`images/zenshopbutton.png` & `zenshopbutton_highlight.png` -> `SHOP` / `TIỆM`).
  - Localized Crazy Dave's Shop tail-light navigation buttons (`images/Store_PrevButton*.png` & `Store_NextButton*.png` -> `PREV` / `NEXT` and `TRƯỚC` / `SAU`).
- **2-Pass Real-Device Verification (`TECNO LG8n`, `arm64-v8a`):**
  - Verified 2 full independent passes across `EN`, `VI`, and `CN-Raw` covering Title, Play Notice, Main Menu, Options, Help, Almanac (Plants + Shenren Repeater + Zombies), Shop, Zen Garden, Adventure, Mini-Games, Puzzle, Survival, and in-place `B.0.1 → B.0.2` & `CN-Raw ↔ EN ↔ VI` switching with `0` fatal crashes.

### Release Artifacts (`SHA-256`)

- `PvZ-Shenren-2026.10.30-EN-B.0.2.apk` (`59,735,408` B) — `3beee00045ac08372c146141c9e23c99887a0cda45c9ad9933f45f5c7c056fcc`
- `PvZ-Shenren-2026.10.30-VI-B.0.2.apk` (`59,764,083` B) — `dc336b855d0f1ecc50637464b1d7c44ef238cee4207670d5346e55f3add8c7f0`
- `PvZ-Shenren-2026.10.30-CN-Raw-B.0.2.apk` (`60,865,905` B) — `13b6b044e628e88acdf34be9175220321c5fbbb0b8d0a87e36307934d958f92e`

## `v2026.10.30-B.0.1` (2026-12-03)

- **Upstream Base:** `植物大战僵尸神人版-手机版-arm64-2026.10.30-手机版.apk.1` by **灵风-_-** ([Bilibili](https://space.bilibili.com/1790214341) · [Official Quark](https://pan.quark.cn/s/5179317f2d73)), SHA-256 `e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de`.
- **Full Localization (`EN` & `VI`):**
  - 100% translation of all `1,003` `properties/LawnStrings.txt` keys (`0` missing keys, `0` tag/placeholder mismatches, `0` CJK leaks).
  - Safe in-place `.rodata` string localization in `lib/arm64-v8a/libmain.so` (preserving engine identifiers).
  - Extended `font/Unicode.png` (`4096×4096`, `LA`) + `font/Unicode.txt` with `161` crisp proportional Vietnamese & Latin-Extended glyphs (`0` uncovered codepoints).
  - Rebuilt `53` UI textures per language (`ShenrenPlayNotice.png` keeping clickable **`灵风-_-`** badge intact, `PvZ_Logo`, Main Menu wooden signs & carved tombstone mode buttons with corrected PopCap slot mapping, Options header, Shop sign, Almanac Index legend, Flag Meter, battle banners, dark-ink Zombie Notes, and cleaned opaque black ASCII boxes in `data/HouseofTerror28.png`).
- **Unified Signature & Auto Cache Invalidation:**
  - All 3 APKs (`CN-Raw`, `EN`, `VI`) signed with Heagon's unified release certificate and aligned (4 B `STORED`, 4096 B `.so`).
  - Updated `archive_sha256` inside `classes.dex` (keeping DEX `string_ids` strictly sorted + recomputing SHA-1 & Adler-32) for seamless in-place `CN-Raw ↔ EN ↔ VI` switching with save preservation.
- **Real-Device Verified (`TECNO LG8n`, `arm64-v8a`):** Tested Title, Play Notice, Main Menu, Options, Help, Almanac (Plants & Zombies), Shop, Adventure, Mini-Games, Puzzle, Survival, and `CN-Raw → VI → EN → CN-Raw` round-trip with `0` fatal crashes.

### Release Artifacts (`SHA-256`)

- `PvZ-Shenren-2026.10.30-EN-B.0.1.apk` (`59,747,697` B) — `b5941eb23ffc355b029ded53c6f83a26748b3b10e0020f20f3adb4c2118c4a00`
- `PvZ-Shenren-2026.10.30-VI-B.0.1.apk` (`59,776,374` B) — `22a9e2405b291a85b278cf19f2486ed89840295e20d2e4c6b8e66a57d312e18c`
- `PvZ-Shenren-2026.10.30-CN-Raw-B.0.1.apk` (`60,865,905` B) — `13b6b044e628e88acdf34be9175220321c5fbbb0b8d0a87e36307934d958f92e`
