# Agent Skill: Build Android TV APK

Use this when asked to build, diagnose, or refresh the native Android APK for Super Wilma Fighter.

## Known working target

- Package: `com.engdan77.superwilmafighter`
- Entry point: `src/main.py`
- Build config: `buildozer.spec`
- Android TV tested ABI: `armeabi-v7a`
- Known working APK path: `bin/superwilmafighter-0.1.0-armeabi-v7a-debug.apk`

The tested Android TV reported:

```bash
adb shell getprop ro.product.cpu.abilist
# armeabi-v7a,armeabi
```

So do not ship only `arm64-v8a` for that TV. `INSTALL_FAILED_NO_MATCHING_ABIS` means the APK native libraries do not match the device ABI.

## Required Buildozer settings

`buildozer.spec` should keep these important values:

```ini
[app]
title = Super Wilma Fighter
package.name = superwilmafighter
package.domain = com.engdan77
source.dir = src
source.include_exts = py,png,ogg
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
```

The Python pins are intentional. Current python-for-android tried newer Python and failed building the pygame recipe. Python `3.10.12` built successfully.

## Source compatibility fix

python-for-android installs app modules as compiled `.pyc` files. On Android, `src/main.py` must not require the source text `game.py` to exist. The working fix is in `get_namespace_from_source`: if `game.py` is absent and this is not the Python 2/OnionOS path, import `game` and return `game.__dict__`.

The crash this fixed looked like:

```text
FileNotFoundError: /data/data/com.engdan77.superwilmafighter/files/app/game.py
Python for android ended.
```

Do not change `onionos_src/`; it is frozen.

## Build commands

From the repo root:

```bash
cd /root/git/super_wilma_fighter
export APP_ANDROID_ACCEPT_SDK_LICENSE=1
export BUILDOZER_WARN_ON_ROOT=0
/root/apk_example/.venv/bin/python -m py_compile src/*.py
/root/apk_example/.venv/bin/buildozer -v android debug
```

Expected artifact:

```text
bin/superwilmafighter-0.1.0-armeabi-v7a-debug.apk
```

Verify the APK ABI before installing:

```bash
unzip -Z1 bin/superwilmafighter-0.1.0-armeabi-v7a-debug.apk 'lib/*/*.so' \
  | cut -d/ -f2 \
  | sort -u
# armeabi-v7a
```

## Install and launch on Android TV

```bash
adb connect 10.2.0.27
adb install -r bin/superwilmafighter-0.1.0-armeabi-v7a-debug.apk
adb shell monkey -p com.engdan77.superwilmafighter -c android.intent.category.LAUNCHER 1
```

Check that the process stays alive:

```bash
adb shell pidof com.engdan77.superwilmafighter
```

Capture proof if needed:

```bash
adb exec-out screencap -p > /tmp/superwilma-tv.png
```

## Crash diagnosis workflow

Clear logs, launch, then filter relevant lines:

```bash
PKG=com.engdan77.superwilmafighter
adb logcat -c
adb shell am force-stop "$PKG" || true
adb shell monkey -p "$PKG" -c android.intent.category.LAUNCHER 1
sleep 8
adb shell pidof "$PKG" || true
adb logcat -d -v time \
  | grep -E "($PKG|Python|python|pygame|SDL|Kivy|AndroidRuntime|FATAL EXCEPTION|Traceback|Exception|Fatal signal|crash|CRASH|libpython|superwilma|org.kivy)" \
  | tail -300
```

Read the app's own boot/crash log:

```bash
adb shell "run-as com.engdan77.superwilmafighter cat files/app/crash_report.log" 2>/dev/null || true
```

Healthy launch reaches:

```text
Boot: joystick device count <n>
Boot: game controller count 2
Boot: Wilma controller: <controller name>
Boot: Daniel controller: <controller name>
Boot: player objects ready
Boot: namespace loaded; GAME_PATH=/data/data/com.engdan77.superwilmafighter/files/app
Boot: running asyncio game loop (attempt 1)
Boot: entering game loop
```

Controller support is initialized at launch with `pygame.joystick`. Controller 1 controls Wilma; controller 2 controls Daniel in 2-player mode. The APK must be rebuilt/reinstalled after controller mapping changes.

## Host/toolchain caveats seen on this machine

- If `adb install` fails with `INSTALL_FAILED_NO_MATCHING_ABIS`, inspect device ABI and rebuild with matching `android.archs`.
- If p4a tries Python 3.14 and pygame fails compiling, restore the `python3==3.10.12,hostpython3==3.10.12` pins.
- If p4a tar extraction fails on this QNAP/Linux host with many `Cannot change mode ... Bad address` errors, patch the checked-out p4a cache under `.buildozer/android/platform/python-for-android/pythonforandroid/recipe.py` in the tar unpack branch to avoid treating tar chmod warnings as fatal, then rebuild. This cache is intentionally ignored by git.

## Files intentionally generated but not committed

- `.buildozer/`
- `bin/`
- `log.txt`
- `crash_report.log`

They are ignored in `.gitignore`.
