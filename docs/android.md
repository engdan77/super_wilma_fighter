# Android app via Bubblewrap (TWA)

A Trusted Web Activity (TWA) wraps the deployed GitHub Pages site (an installable PWA) in a small Android app.
It does not bundle the game: the app opens the hosted URL in Chrome, so the site must be public HTTPS
and pass PWA installability checks (manifest, icons, service worker; see `tools/make_pwa.py`).

## Needed from you

- GitHub Pages enabled (Settings -> Pages -> Source: GitHub Actions) and the final site URL, e.g. `https://<user>.github.io/wilma-fighter/`.
- A package id, e.g. `com.engdan77.wilmafighter`.
- An Android signing keystore (you create it, keep it private; never commit it).
- JDK 17 (the Android SDK can be downloaded by Bubblewrap itself) and Node.js.
- A decision on touch controls (see caveats).

## Steps

1. Install: `npm i -g @bubblewrap/cli`
2. Verify the site is a valid PWA (Chrome DevTools -> Lighthouse -> PWA / Application -> Manifest).
3. Initialise in an empty folder (kept outside this repo or in a git-ignored `android/`):

   ```
   bubblewrap init --manifest https://<user>.github.io/wilma-fighter/manifest.webmanifest
   ```

   Answer the prompts: package id, app name, and create/point to the keystore.
4. Build: `bubblewrap build` -> produces `app-release-signed.apk` and `app-release-bundle.aab`.
5. Get the signing key fingerprint: `bubblewrap fingerprint` (or `keytool -list -v -keystore <file>`).
6. Host Digital Asset Links so the app opens without the browser address bar. The file must be at
   `https://<user>.github.io/.well-known/assetlinks.json`, i.e. the **root** of the domain:

   ```json
   [{
     "relation": ["delegate_permission/common.handle_all_urls"],
     "target": {
       "namespace": "android_app",
       "package_name": "com.engdan77.wilmafighter",
       "sha256_cert_fingerprints": ["AA:BB:...:FF"]
     }
   }]
   ```

7. Install on a device: `bubblewrap install` (or `adb install app-release-signed.apk`).

## Sub-path caveat

A project site lives under `/wilma-fighter/`, but `assetlinks.json` has to be served from the domain root.
For `<user>.github.io` projects this means a separate `<user>.github.io` repo serving that file.
Without it the app still works but shows a browser address bar. A custom domain pointing at the Pages site
avoids the issue. The manifest uses relative `start_url`/`scope` (`./`) so it matches the sub-path.

## Caveats

- The game currently supports keyboard and gamepad only. On a phone there are no touch controls,
  so the app is unusable without on-screen controls (or an attached gamepad/keyboard). This is a separate piece of work.
- First launch downloads the pygbag/Python WASM runtime (about 10-30 MB); the service worker caches it afterwards.
- Audio and fullscreen need a user gesture; the game shows a "click or press a key to start" screen.
- Bubblewrap was not run as part of this repo setup (no Android toolchain verified); the steps above are the documented recipe.

## Alternatives

- **PWABuilder** (https://www.pwabuilder.com): paste the site URL and download a ready Android package; no local toolchain.
- **Capacitor / WebView app**: bundle the `src/build/web` output into the app assets for fully offline use (needs the pygbag CDN runtime
  to be vendored locally, which is extra work).

## Optional CI

A manual `workflow_dispatch` workflow could run `bubblewrap build` with the keystore stored as GitHub secrets.
It is not included because it needs the keystore and the final package id first.
