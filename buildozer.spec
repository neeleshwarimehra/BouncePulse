[app]
title = BouncePulse
package.name = BouncePulse
package.domain = com.dreamindiainfotech

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

version = 1.0.0
requirements = python3,kivy
icon.filename = %(source.dir)s/assets/icon-512.png

orientation = portrait
fullscreen = 1

android.permissions =
android.api = 34
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a

# Production release output: "aab" is required for Google Play Store uploads
android.release_artifact = aab
android.debug_artifact = apk

# Uncomment and set when signing a production release locally or in CI
# p4a.release_key = /path/to/my-release-key.keystore
# p4a.release_alias = my-key-alias

[buildozer]
log_level = 2
warn_on_root = 1
