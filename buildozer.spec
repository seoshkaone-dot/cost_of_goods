[app]
title = Интерактивная книга рецептов
package.name = recipebook
package.domain = org.interactive
source.dir = .
source.include_exts = py,json,png
version = 1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.api = 33
android.minapi = 21
android.ndk = 28c
android.archs = arm64-v8a
android.sdk_path = .buildozer/android/platform/android-sdk
android.accept_sdk_license = True
android.skip_update = True
# Белый список файлов
source.include_patterns = main.py, kivy_app.py, cost_manager.py, products_and_recipes.json, Butcher’s Ledger Kitchen Background.png

[buildozer]
log_level = 2
warn_on_root = 0

[app:android]
android.permissions =
