[app]
title = BouncePulse
package.name = bouncepulse
package.domain = com.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

version = 1.0.0
requirements = python3,kivy

orientation = portrait
fullscreen = 1

android.permissions =
android.api = 34
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a

# Production release output: use "aab" for Google Play or "apk" for direct install
android.release_artifact = apk
android.debug_artifact = apk

# Uncomment and set when signing a production release locally or in CI
# p4a.release_key = /path/to/my-release-key.keystore
# p4a.release_alias = my-key-alias

[buildozer]
log_level = 2
warn_on_root = 1
