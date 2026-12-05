# PvZ Shenren Edition `v2026.10.30` (`B.0.7`) — All-in-One Tri-Lingual APK (`CN + EN + VI`)

Unified **All-in-One (`简体中文` + `English` + `Tiếng Việt`)** Android release of **Plants vs. Zombies: Shenren Edition** (*植物大战僵尸：神人版* / *Bản Thần Nhân*) — powered by **PvZ-Portable** (`io.github.wszqkzqk.pvzportable.shenren`, `versionCode 2026103001`).

> Release Tag: **[`v2026.10.30-B.0.7`](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases/tag/v2026.10.30-B.0.7)** · Changelog: **[`CHANGELOG.md`](https://github.com/Heagon/plants-vs-zombies-shenren-android/blob/main/CHANGELOG.md)**

---

## What's New in `B.0.7` · Điểm Mới Trên Bản `B.0.7`

- **Single Unified All-in-One APK (`简体中文` · `English` · `Tiếng Việt`):** Combines original Chinese, English, and Vietnamese (`1,003 / 1,003` localized strings, `61` localized UI textures per language, `+161` Vietnamese glyphs in `font/Unicode.png`) into **one APK** (`PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.7.apk`, `83.74 MiB` / `87.8 MB`).
- **In-Game Options 2-Step Language Picker + Confirm/Cancel (`AlertDialog`):**
  - Open **Options (`选项` / `OPTIONS` / `Cài đặt`)** and tap the active-language button (`语言：简体中文`, `Language: English`, or `Ngôn ngữ: Tiếng Việt`).
  - **Step 1 (Popup 1):** Select target language (`✓` marks active) or tap **Cancel**.
  - **Step 2 (Popup 2):** Confirm or Cancel restart (`Confirm` triggers clean `:relaunch` with `FLAG_ACTIVITY_MULTIPLE_TASK` and zero Android BAL abort; `Cancel` stays safely in-game).
- **Zero Floating Language Overlay:** Clean screen layout with no corner floating language pill.
- **100% Save-Safe Upgrade (`adb install -r`):** Shares identical package ID, `versionCode`, and unified Release Keystore — update over `B.0.2` (`EN`, `VI`, or `CN-Raw`) preserving saves (`ShenrenFull!`).
- **Hardware QA Verified (`TECNO LG8n`, Android 12):** Verified save preservation, Popup 1, Popup 2 Cancel, and Confirm `CN -> VI` clean relaunch into `PLANTS vs. ZOMBIES BẢN THẦN NHÂN` / `Ngôn ngữ: Tiếng Việt`.

## Checksum & File Info

| File | Exact Byte Size | Size | SHA-256 |
| :--- | :---: | :---: | :--- |
| `PvZ-Shenren-2026.10.30-CN-EN-VI-B.0.7.apk` | `87,803,386` B | `83.74 MiB` (`87.8 MB`) | `c17993dcf34bf07f1ed80b6581ecfb239af512d25bc2126a7d8a0af49e18f967` |

- **Upstream Official Source (`v2026.10.30`):** `e47376eead7842a9f9630c7516ce384f08503e6c109599defda8eb17634780de` (`60,732,478` bytes)
- **Unified Signing Certificate SHA-256:** `0240760843400889e49e0030ea741eace8e6e97d64b47c560d609438943339f2`

## Credits & Copyright Notice · Ghi Công & Bản Quyền

- **Full Credits & Official Sources:** [`CREDITS.md`](https://github.com/Heagon/plants-vs-zombies-shenren-android/blob/main/CREDITS.md)
- **Original Mod Creator:** **灵风-_- (Lingfeng-_-)** — [Official Bilibili Space](https://space.bilibili.com/1790214341) · [Official Pinned Download Post](https://www.bilibili.com/opus/1061489158520832022) · [Official Quark Release](https://pan.quark.cn/s/5179317f2d73) (clickable **`灵风-_-`** link preserved inside Play Notice).
- **Upstream Open-Source Engine:** **wszqkzqk & PvZ-Portable Contributors** — [`wszqkzqk/PvZ-Portable`](https://github.com/wszqkzqk/PvZ-Portable).
- **English & Vietnamese Localization, Typography, Textures & Android Packaging:** **Heagon** (<https://github.com/Heagon>).
- **Open-Source Tools:** Python, [Pillow](https://python-pillow.org/), [uber-apk-signer](https://github.com/patrickfav/uber-apk-signer).
- **Trademark & Non-Commercial Disclaimer:** *Plants vs. Zombies* is a registered trademark of **PopCap Games / Electronic Arts Inc. (EA)** (<https://www.ea.com/games/plants-vs-zombies>). This project is a **100% free, ad-free, non-commercial** fan localization — never buy or sell this APK.
