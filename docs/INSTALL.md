# Installation, Language Switching & Save Preservation Guide

## 1. First-Time Installation

1. Download your preferred APK (`EN`, `VI`, or `CN-Raw`) from [GitHub Releases](https://github.com/Heagon/plants-vs-zombies-shenren-android/releases).
2. If you previously installed an APK signed by a different publisher, uninstall that old copy first (Android rejects signature mismatches).
3. Tap the downloaded APK on your Android device (Android 7.0+ / `arm64-v8a`) and allow installing from unknown sources if prompted.
4. On first launch, the app extracts bundled `game-resources.zip` (~4–5 seconds) and loads directly into the Title Screen.

## 2. Switching Languages Without Losing Saves (`CN-Raw ↔ EN ↔ VI`)

All three APKs in this repository (`CN-Raw`, `EN`, `VI`) share:
- **Package ID:** `io.github.wszqkzqk.pvzportable.shenren`
- **Version Code:** `2026103001`
- **Unified Release Certificate:** Heagon's release keystore
- **Automatic Resource Refresh:** Each localized APK updates its `archive_sha256` inside `classes.dex`, so installing another language edition directly over your existing installation automatically refreshes `game-resources.zip` while keeping your `userdata/` save files untouched.

Simply download the other language APK and install it directly over the installed app (or via `adb install -r <file>.apk`).
