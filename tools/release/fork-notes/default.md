**Unofficial build from a fork** of Yharnam Together v@VERSION@, for Windows and Linux. It plays with players on the official v@VERSION@ release: the server compares the version and the co-op protocol, and both are v@VERSION@'s. This is build @BUILD@ of that version from this fork. The launcher's updater takes the next one from this page.

## What this fork adds
- **Updates on Linux too.** The launcher downloads the release, checks its SHA-256, installs it over its own folder and opens again, as the Windows one does with its setup. Saves and settings are kept.
- **Add to Steam with the library pictures.** The co-op page's *Add to Steam* puts *Bloodborne Seamless Co-op* in the Steam library, on Windows and Linux. It comes with its portrait and wide capsules, the hero, the logo and the icon. The shortcut opens the launcher, where PLAY starts the co-op and, for the host, the server.
- **Linux:** the native port (#598), the texture cache marks from the live VRAM budget (#603), and the co-op event files made with zlib, so they match the Windows release's.

## Install
- **Windows:** run `YharnamTogether-v@VERSION@-setup.exe`. To skip the installer, unpack the portable zip and start `BLauncher.exe`.
- **Linux (Arch family):** `tar xzf YharnamTogether-v@VERSION@-linux-x86_64.tar.gz`, then `./Yharnam-Together.sh` in its folder. `./install-desktop.sh` adds a menu entry. The packages it needs are in `README-Linux.md`.

Built by GitHub Actions from `@COMMIT@`. SHA-256:
