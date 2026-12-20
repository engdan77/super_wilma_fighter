[app]
title = Super Wilma Fighter
package.name = superwilmafighter
package.domain = com.engdan77
source.dir = src
source.include_exts = py,png,ogg
source.exclude_dirs = build,dist,__pycache__
version = 0.1.0
requirements = python3==3.10.12,hostpython3==3.10.12,pygame
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/GFX/android_icon.png
android.add_resources = %(source.dir)s/GFX/android_tv_banner.png:drawable/banner.png
android.extra_manifest_xml = %(source.dir)s/android/extra_manifest.xml
android.extra_manifest_application_arguments = %(source.dir)s/android/manifest_app_args.xml
android.manifest.intent_filters = %(source.dir)s/android/tv_intent_filters.xml
android.archs = armeabi-v7a
android.accept_sdk_license = True
android.minapi = 21
android.api = 35

[buildozer]
log_level = 2
warn_on_root = 0
