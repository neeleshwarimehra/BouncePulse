# Bouncing Ball (Python / Kivy -> Android APK)

A simple, touch-friendly bouncing ball game built with **Python + Kivy** and configured with **Buildozer** to package as an Android APK.

## Features
- Touch/drag paddle control on Android (and Left/Right arrow keys on desktop)
- Score, persistent high score (`JsonStore`), and 3 lives
- Gradual speed increase on every paddle hit
- Start and Game Over overlays with one-tap replay
- Production-ready `buildozer.spec` targeting API 34 (`arm64-v8a` & `armeabi-v7a`)

## 1. Run Locally on Desktop
```bash
cd bouncing_ball_game
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## 2. Build the Android APK (Linux / WSL / CI)
Buildozer officially runs on Linux. On macOS, use **GitHub Actions** (included at `.github/workflows/build-apk.yml`), **WSL2**, or **Docker**.

### Option A: Local Linux / WSL2
```bash
pip install buildozer cython
cd bouncing_ball_game
buildozer android debug
```
The APK will be generated inside `bouncing_ball_game/bin/`.

### Option B: Production Release APK (Signed)
1. Generate a keystore (keep it safe and out of git):
   ```bash
   keytool -genkey -v -keystore my-release-key.keystore -alias bouncingball -keyalg RSA -keysize 2048 -validity 10000
   ```
2. Build the unsigned release APK:
   ```bash
   buildozer android release
   ```
3. Sign and zipalign using Android SDK build-tools:
   ```bash
   zipalign -v 4 bin/bouncingball-1.0.0-arm64-v8a_armeabi-v7a-release-unsigned.apk bin/bouncingball-aligned.apk
   apksigner sign --ks my-release-key.keystore --out bin/bouncingball-production.apk bin/bouncingball-aligned.apk
   ```
4. For Google Play Store uploads, set `android.release_artifact = aab` in `buildozer.spec` and run `buildozer android release`.
