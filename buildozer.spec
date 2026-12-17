[app]
title = Dust & Honor
package.name = dustandhonor
package.domain = org.belcoolboys2cell
source.dir = .
source.include_exts = py,wav,txt,md
version = 0.1.0

requirements = python3,ursina

orientation = landscape
fullscreen = 1

android.api = 31
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a
android.allow_backup = True

ios.kivy_ios_url = https://github.com/kivy/ios
ios.kivy_ios_branch = master
ios.portrait = 0

[buildozer]
log_level = 2
warn_on_root = 1
