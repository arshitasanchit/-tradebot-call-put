[app]
title = Tradebot
package.name = tradebot
package.domain = com.tradebot
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
source.exclude_dirs = tests, .git, __pycache__
version = 0.1.0
requirements = python3,kivy==2.1.0,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.ndk = 25b
p4a.branch = 2023.9.16
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
