# Credits & Copyright Notice / Ghi Công Tác Giả & Bản Quyền

---

<a id="original-sources"></a>
## Nguồn chính chủ / Original sources / 原作者与来源

- [灵风-_- (Lingfeng-_-) · Bilibili Space (Tác giả gốc / Lead Creator of PvZ Shenren Edition)](https://space.bilibili.com/1790214341)
- [Official Pinned Download Post on Bilibili (`PVZ改版下载链接`)](https://www.bilibili.com/opus/1061489158520832022)
- [Official Quark Release Folder (`神人版 2026.10.30`)](https://pan.quark.cn/s/5179317f2d73)
- [wszqkzqk/PvZ-Portable · Official Cross-Platform Open-Source Engine](https://github.com/wszqkzqk/PvZ-Portable)
- [Plants vs. Zombies · PopCap Games / EA](https://www.ea.com/games/plants-vs-zombies)
- [Heagon · English & Vietnamese Localization, Font/Texture Patching & Android Packaging](https://github.com/Heagon)

### Quyền sử dụng / Rights and permissions / 权利与许可

Đây là bản Anh hóa, Việt hóa và đóng gói Android không chính thức do cộng đồng thực hiện. Toàn bộ thương hiệu, mã nguồn trò chơi, tài nguyên gốc, nội dung do tác giả **灵风-_-** xây dựng cho **植物大战僵尸：神人版 (PvZ Shenren Edition)**, engine mã nguồn mở **PvZ-Portable (`wszqkzqk`)**, và các thư viện bên thứ ba thuộc quyền sở hữu của các chủ thể tương ứng. Việc dẫn nguồn và phát hành miễn phí không thay thế quyền phân phối lại tệp APK hay tài nguyên. Nếu tác giả gốc hoặc chủ sở hữu bản quyền cần đính chính ghi công hoặc yêu cầu gỡ bỏ, vui lòng [liên hệ qua GitHub Issues](https://github.com/Heagon/plants-vs-zombies-shenren-android/issues).

This is an unofficial Android fan localization and packaging repository. Game assets, code, trademarks, and third-party materials remain the property of their respective rights holders. Attribution and free distribution do not grant a redistribution license. Review the upstream creator's terms and the [EA policy for Plants vs. Zombies mods](https://help.ea.com/en/articles/plants-vs-zombies/mod-policy/) before redistributing game files.

本项目是非官方 Android 本地化与打包发布页。商标、游戏程序、素材及第三方内容的权利归各自权利人所有。署名与免费发布并不等同于获得再分发许可。如原作者或权利人需要补充署名或提出下架请求，请通过 [GitHub Issues](https://github.com/Heagon/plants-vs-zombies-shenren-android/issues) 联系。

---

## 1. Original Fan-Game Creator & Engine Maintainers (Tác Giả Gốc)

This repository distributes **unofficial free English (`EN`), Vietnamese (`VI` / Việt hóa), and unified-signature Original Chinese (`CN-Raw`) Android builds** of **Plants vs. Zombies: Shenren Edition** (`植物大战僵尸：神人版` / `Bản Thần Nhân`, `v2026.10.30`).

All original mod gameplay mechanics, custom Shenren plants & zombies (Jiahao Peashooter, Singer Repeater, Tsundere Sunflower, OCD Potato Mine, Stray Dog Puff-shroom, etc.), custom artwork, audio, and updates belong to their original creator:

- **灵风-_- (Lingfeng-_-)** — Lead Creator & Developer of `植物大战僵尸：神人版` (PvZ: Shenren Edition)
  - Official Bilibili Space: <https://space.bilibili.com/1790214341>
  - Official Pinned Download Post: <https://www.bilibili.com/opus/1061489158520832022>
  - Official Quark Release Folder: <https://pan.quark.cn/s/5179317f2d73>
  - *Note:* The clickable **`灵风-_-`** creator badge on the in-game Play Notice (`ShenrenPlayNotice.png`) is intentionally preserved in all editions so players can open the original author's Bilibili page directly from the game.
- **wszqkzqk & PvZ-Portable Contributors** — Cross-platform C++ / SDL2 open-source reimplementation engine ([`wszqkzqk/PvZ-Portable`](https://github.com/wszqkzqk/PvZ-Portable)).

---

## 2. English & Vietnamese Localization and Android Packaging

- **Localization, Bitmap Font Engineering, Texture Reconstruction, DEX Cache Invalidation & Release Packaging:** **Heagon** (<https://github.com/Heagon>)
- Scope (`v2026.10.30`, `B.0.1`):
  - **English (`EN`) & Vietnamese (`VI`):** 100% translation across all `1,003` `LawnStrings.txt` keys (`0` missing keys, `0` tag/placeholder mismatches, `0` CJK leaks) plus safe in-place `.rodata` string patching in `libmain.so`.
  - **Typography (`VI` & `EN`):** Extended `font/Unicode.png` (`4096×4096`, `LA`) and `font/Unicode.txt` with `161` proportional Vietnamese & Latin-Extended glyphs (`0` uncovered codepoints), and cleaned opaque black ASCII boxes in `data/HouseofTerror28.png`.
  - **Localized UI Textures (`53` assets each for `EN` and `VI`):** Rebuilt Play Notice (preserving clickable `灵风-_-`), Title Logo, Main Menu wooden signs & carved tombstone mode buttons, bottom icons, Options header, Crazy Dave's Shop sign, Almanac Index legend, Flag Meter, battle banners (`READY/SET/PLANT`, `FINAL WAVE`, `ZombiesWon`), and all 7 Zombie Notes with crisp dark ink.
  - **Chinese Raw (`CN-Raw`):** Preserves the exact official `assets/game-resources.zip`, `libmain.so`, and `classes.dex` byte-for-byte, signed with Heagon's unified release keystore so players can switch `CN-Raw` ↔ `EN` ↔ `VI` in-place while preserving saves.
  - **Automatic Cache Invalidation (`classes.dex`):** Updates both `archive_sha256` constants in `classes.dex` (keeping DEX `string_ids` strictly sorted + recomputing SHA-1 & Adler-32) so switching editions automatically re-extracts `game-resources.zip` without wiping `userdata/`.

---

## 3. Open-Source Libraries & Tooling

- **Upstream Engine & Libraries:** `PvZ-Portable`, `SDL2`, `libopenmpt`, AndroidX / Kotlin stdlib.
- **Localization & Packaging Tools:** Python 3.14, **[Pillow](https://python-pillow.org/)**, **[uber-apk-signer](https://github.com/patrickfav/uber-apk-signer)**, and **Noto Sans** (SIL OFL 1.1) / community PvZ display fonts.

---

## 4. Trademark & Non-Commercial Disclaimer

- **Plants vs. Zombies** and all related franchise characters, plants, zombies, and base game assets are trademarks and copyrights of **PopCap Games, Inc. / Electronic Arts Inc.**
- This project is a **100% free, non-commercial, fan-made localization**. It contains **no ads, no paywalls, no telemetry, and no monetization**.
- Never pay for APK files anywhere. Always verify downloads against official creator channels and the SHA-256 checksums published in GitHub Releases.
