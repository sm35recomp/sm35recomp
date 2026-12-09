<p align="center"><img src="docs/branding/app-icon-256.png" width="128" alt="SM35 Recomp icon"></p>

<h1 align="center">SM35 Recomp</h1>

<p align="center">Super Mario Bros. 35, natively on your computer: a static recompilation of your own copy of the game.</p>

---

SM35 Recomp turns **your own legally dumped** Super Mario Bros. 35 (with its v1.0.2 update) into a native program
for macOS, Windows and Linux (iOS, iPadOS and Android from source). The game's code is translated to C and compiled
for your machine, its system calls run on a native runtime, and its graphics run on Metal or Vulkan. It isn't an
emulator: there is no CPU or GPU emulation at run time.

It is a fork of [SMM2 Recomp](https://github.com/smm2recomp/smm2recomp), which shares its runtime and recompiler.

> **Status: online through Nextendo, and reasonably stable.** The game's online service comes from
> [Nextendo Network](https://nextendo.network), a community server (never Nintendo's). Sign-in, the game's login,
> 35-Player Battle matchmaking, the battle relay and the results are implemented. Course Practice, Special Battle and
> Daily Challenges work.
>
> **Tested by us:** two-player matches from Matching to the final Ranking (a Mac and an iPad), Cancel, dropped
> connections, and the macOS and iPad builds. **Left to testers:** long matches with many players, and Windows and
> Linux on real hardware ([Reporting problems](#reporting-problems)).
>
> Two things to know. **Cancel, Main Menu and Rematch are held, not tapped**: hold the button for about a second.
> **One device per internet connection**: two devices on the same home connection can't share a match. See
> [PROGRESS.md](PROGRESS.md).

## Screenshots

| Main menu | Course Practice, on Nextendo | 35-Player Battle matchmaking |
|---|---|---|
| ![Main menu with 35-Player Battle, Special Battle and Course Practice](docs/screenshots/menu.jpg) | ![Mario jumping at a question block in course 1-1](docs/screenshots/course.jpg) | ![The Matching screen of a 35-Player Battle, the other players' screens around it](docs/screenshots/matching.jpg) |

| Daily Challenges | The setup screen |
|---|---|
| ![Daily Challenges](docs/screenshots/daily.jpg) | ![SM35 Recomp's setup screen: your game, keys and firmware](docs/screenshots/setup.jpg) |

## Nothing of the game is included

- This repository and its releases contain **no** game code, assets, keys or firmware, and nothing derived from them.
- You need your own dump of the game, made from a console and cartridge or download you own: the base game, the
  **v1.0.2 update**, and your console's fonts and system files. Those come from your console's `prod.keys` and
  firmware, or from a folder where you have already extracted them: then no keys are needed at all (see
  [Fonts and system files without keys](#fonts-and-system-files-without-keys)).
- The release is a *launcher plus recompiler*: its setup screen checks your files against the known v1.0.2 version,
  and recompiles the game code on your machine. What it builds stays on your machine: don't share it.
- Every commit and every release package is checked for game content (`scripts/check_no_proprietary.py`,
  `scripts/check_package.py`).

SM35 Recomp is not affiliated with, endorsed by or sponsored by Nintendo. Super Mario Bros. 35 and its characters
are trademarks of Nintendo.

## Platforms

| Platform | Graphics | Status |
|---|---|---|
| macOS 15+, Apple silicon | Metal | Course Practice and matchmaking on Nextendo |
| Windows 10 / 11, x86-64 (AVX2) | Vulkan 1.3 | builds; untested |
| Linux x86-64 (AVX2) / arm64 | Vulkan 1.3 | builds; untested |
| iOS / iPadOS | Metal | from source; plays on an iPad Pro (touch controls, Nextendo sign-in) |
| Android, arm64 | Vulkan 1.3 | from source; not tried yet |

## Play it

1. Download the package for your system from the [releases](https://github.com/sm35recomp/sm35recomp/releases):
   `SM35Recomp-macos-arm64.zip`, `SM35Recomp-windows-x86_64.zip` or `SM35Recomp-linux-<arch>.tar.gz`.
2. Unpack it and start `Super Mario 35.app` / `sm35recomp.exe` / `./sm35recomp`.
3. The setup screen asks for:
   - your Super Mario Bros. 35 with the 1.0.2 update: the NSP / XCI files, or folders with the extracted ExeFS and
     RomFS;
   - your console's fonts and system files, either:
     - your `prod.keys` and the firmware folder (read where they are, never copied; key values are never shown or
       logged), or
     - a folder where you have already extracted them (no keys needed; see below).

   With the game as extracted folders and the fonts as a folder, setup never needs `prod.keys`.
4. Press **Set up and play**. The first time it checks and extracts your files, copies the fonts and recompiles the
   game code (a few minutes to half an hour), then the game starts. Later starts go straight to the game.
5. **Sign in to Nextendo Network.** The game needs its online service even for Course Practice. Make a free account at
   [nextendo.network](https://nextendo.network), verify its e-mail address and link your Discord account there (Nextendo
   lets only accounts with a linked Discord play online), then in the game open the overlay menu (F1 or Esc; the menu button on
   touch screens), go to **Online** and choose **Nextendo account: Sign in**. You sign in in your browser (the game
   never sees your password), then restart the game.

Keyboard: WASD stick, arrows d-pad, K/J/L/I = A/B/X/Y, Q/E = L/R, 1/3 = ZL/ZR, Enter / Backspace = + / -, F1 or Esc
for the overlay menu. Controllers work through SDL.

macOS: the app isn't notarized. The first time, right-click it and choose Open; if macOS still blocks it, run
`xattr -dr com.apple.quarantine "/path/to/Super Mario 35.app"`. Windows: see [docs/windows.md](docs/windows.md).

### Fonts and system files without keys

On the setup screen, under **2. Your console's fonts**, choose **A folder of extracted files** and pick a folder laid
out like this (the same layout setup writes into its data folder):

| In the folder | What it is | |
|---|---|---|
| `fonts/nintendo_udsg-r_std_003.bfttf` | Standard font (system title 0100000000000811) | required |
| `fonts/nintendo_ext_003.bfttf` | button glyphs (0100000000000810) | required |
| `sysdata/0100000000000823/` | word filter 2: the game opens it at startup | required |
| `fonts/nintendo_ext2_003.bfttf` | more button glyphs (0100000000000810) | optional |
| `fonts/nintendo_udsg-r_ko_003.bfttf` | Korean (0100000000000812) | optional |
| `fonts/nintendo_udjxh-db_zh-tw_003.bfttf` | Traditional Chinese (0100000000000813) | optional |
| `fonts/nintendo_udsg-r_org_zh-cn_003.bfttf`, `fonts/nintendo_udsg-r_ext_zh-cn_003.bfttf` | Simplified Chinese (0100000000000814) | optional |
| `sysdata/0100000000000806/` | word filter | optional |
| `sysdata/0100000000000802/` | Mii data | optional |
| `sysdata/010000000000080e/` | time zones | optional |

The fonts are the `.bfttf` files exactly as they are on the console (not converted to `.ttf`). Each `sysdata` folder
holds that system title's RomFS, extracted (for example `sysdata/0100000000000823/ac_1_b1_nx`, ...). Setup also
finds the `.bfttf` files and the title id folders directly in the chosen folder, and each title's RomFS in a folder
named by its title id (with or without a `romfs` folder inside). It names any required file that's missing; the
optional ones are copied when they're there. Without the Korean and Chinese fonts, text in those languages can show
as `?`.

Where to get them, from your own console:

- **Another SM35 Recomp install that was set up with keys:** its data folder has exactly these `fonts/` and `sysdata/`
  folders (macOS: `~/Library/Application Support/org.sm35recomp.sm35recomp`, Windows: next to `sm35recomp.exe`,
  Linux: `~/.local/share/sm35recomp`; an iPhone / iPad: the app's Documents folder).
- **Extract them yourself from your console's firmware**, with any tool that extracts a system title's RomFS: the
  fonts are in the RomFS of the shared font titles 0100000000000810 to 0100000000000814, the `sysdata` folders are the
  RomFS of 0100000000000823, 0100000000000806, 0100000000000802 and 010000000000080e. For example with hactool:
  `hactool -t nca --romfsdir=sysdata/0100000000000823 <that title's .nca>` (`hactool -t nca <file>` shows each
  NCA's title id).

### Reporting problems

Open an [issue](https://github.com/sm35recomp/sm35recomp/issues) with your system (OS, CPU, graphics card), what you
did and what happened, and attach the logs. They hold no keys; the log hides your player id, so it's fine to share.

| System | Game log | Setup logs |
|---|---|---|
| macOS | `~/Library/Application Support/org.sm35recomp.sm35recomp/sm35recomp.log` | `logs/setup.log`, `logs/sysdata.log` in that folder |
| Windows | `sm35recomp.log` next to `sm35recomp.exe` | `logs\setup.log`, `logs\sysdata.log` in that folder |
| Linux | `~/.local/share/sm35recomp/sm35recomp.log` (started from a terminal: the terminal's output) | `logs/setup.log`, `logs/sysdata.log` in that folder |

Before reporting, two things that look like bugs but aren't:

- **Cancel, Main Menu and Rematch are held, not tapped.** On the Matching and Ranking screens, hold the button for
  about a second until its gauge fills.
- **One device per internet connection.** Nextendo tells players apart by their internet address, so two devices on
  the same home connection can't share a match. Testing together at home: put one device on a phone's hotspot.

### iPhone / iPad

There is no download for iOS: the app holds the game's code, so you make your own on a Mac, from the game the Mac app
set up. With Xcode signed in to your Apple account and your device connected once:

    recomp/tools/ios_kit.sh --team <your Apple team id>

It makes `build/ios-kit/SM35Recomp.ipa` (drag it onto your device in Finder) and `build/ios-kit/Documents/` (copy its
contents into the app: Finder, your device, Files, SM 35). A **paid Apple Developer account** is known to work. A free
account is untested: apps signed with one expire after 7 days, and it may not get two entitlements the app needs
(extended virtual addressing and the increased memory limit). If you try one, please report how it went in
[Issues](https://github.com/sm35recomp/sm35recomp/issues).

## Build it

On macOS (Apple silicon) with Xcode's command line tools, Homebrew `sdl3` and Python 3.12+, from your own extracted
dump (by default in `~/smm-work/sm35/`: `base-romfs`, `v101-exefs`, `v101-romfs`):

```sh
make -C recomp venv        # once: the recompiler's Python environment
make -C recomp sm35        # check and lay out your dump, recompile, build
make -C recomp run-sm35    # play
```

Linux, Windows (cross-built with zig), iOS, Android and the player packages: [recomp/README.md](recomp/README.md).
Before committing: `scripts/check.sh` (the same gates as CI) and `scripts/install-hooks.sh` (a pre-commit guard).

## Repository

| Path | What |
|---|---|
| `recomp/runtime/` | the runtime: loader, kernel, IPC and services, NVN on Metal / Vulkan, platform layers, setup screen |
| `recomp/tools/` | the recompiler (AArch64 to C) and the packaging scripts |
| `recomp/games/sm35/` | the game's glue: identity, dump setup and version checks, patches |
| `recomp/docs/` | bring-up findings (names and behaviour only) |
| `scripts/` | the proprietary-content guard and the package check |
| `docs/` | Windows guide, toolchain, branding |

## Credits

- [SMM2 Recomp](https://github.com/smm2recomp/smm2recomp): the runtime, recompiler, setup screen and packaging this
  is forked from.
- [LAS Recomp](https://github.com/peiikai/LASRecomp) (MIT), the recompilation of *Link's Awakening* SMM2 Recomp is
  forked from, and [SuperMarioWonderRecomp](https://github.com/BelmanteGu/SuperMarioWonderRecomp) (MIT) for ideas.
- Dear ImGui, SMAA, bcdec, Mbed TLS, zlib's puff, SDL3, shaderc, zig, python-build-standalone, capstone, unicorn and hactool:
  see [recomp/UPSTREAM.md](recomp/UPSTREAM.md) and each package's `THIRD-PARTY.txt`.
- [Nextendo Network](https://nextendo.network), for the online service (sign-in, Course Practice, 35-Player Battles).

## Licence

[GPL-3.0-or-later](LICENSE). Third-party code keeps its own licence (MIT, BSD, Apache-2.0, zlib and others): LAS
Recomp's notice is `recomp/LICENSE-LASRecomp`, the rest is listed in [recomp/UPSTREAM.md](recomp/UPSTREAM.md) and in
each release package's `THIRD-PARTY.txt`.
