<p align="center">
  <img src="assets/sa2bde-logo.png" alt="Sonic Adventure 2: Battle Definitive Edition — PS Vita" width="540" />
</p>

<h1 align="center">Sonic Adventure 2: Battle Definitive Edition — PS Vita</h1>

<p align="center">
  <strong>Native 960×544 • 60 FPS • No Overclock Required • Open Source</strong>
</p>

<p align="center">
  <a href="https://github.com/Pathz0rum/SA2BDE-Vita/releases/tag/sa2bde-v1.0.1"><strong>Download</strong></a> ·
  <a href="EDITIONS.md#first-install"><strong>First install</strong></a> ·
  <a href="EDITIONS.md#update-an-existing-install"><strong>Update an existing install</strong></a> ·
  <a href="EDITIONS.md#troubleshooting"><strong>Troubleshooting</strong></a>
</p>

<p align="center">
  <a href="https://discord.gg/AaXA2N4ADt">
    <img src="https://img.shields.io/badge/Discord-Join%20the%20Community-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Join our Discord server" />
  </a>
</p>

**SA2BDE-Vita** continues Sonic Adventure 2 Battle Definitive Edition for PS Vita. It brings the Definitive Edition features and the original three game choices together with the SA2B-Vita v1.0.1 Battle release and a backport of its pause fix for the other editions.

Definitive Edition, Battle and Sonic Adventure 2 share one `sa2v` folder. The launcher and added Definitive Edition text and graphics are currently French. The game includes the original PC language files, though added text remains French when another language is selected.

> You need your own Steam copy of Sonic Adventure 2 and its Battle DLC to build the data folder.

---

## Highlights

The Battle features below are inherited from SA2B-Vita. Definitive Edition and Sonic Adventure 2 retain the v0.9 engine and their edition-specific features.

- **Native Resolution & 60 FPS** — Runs at native `960×544` and 60 FPS with no overclock required.
- **Complete Game** — Full Hero, Dark, and Last Story campaigns, cutscenes, Boss Attack, Kart Racing, and full **Chao World** (Gardens, Chao Race, Chao Karate, Kindergarten & Black Market).
- **PlayStation Vita Controls & Prompts** — Native Vita button icons and control mappings.
- **Optional Game Settings** — Customize graphics, gameplay, interface, audio, and Chao World tweaks at any time.
- **Cross-Platform Data Builder** — One-click builders for **macOS**, **Windows**, and **Linux** that convert your Steam install and pre-transcode cutscenes for smooth Vita hardware playback.

---

## Optional Tweaks in Game Settings

Open **Game Settings** from the LiveArea settings button or from inside the game to enable or adjust any of the following optional tweaks (or use **Restore Defaults** to reset all settings):

### Graphics
| Setting | Options | Description |
| --- | --- | --- |
| **Graphics Profile** | `Original` / `Optimised` / `Performance` | *Original*: default visuals. *Optimised*: subtle visual tweaks for speed. *Performance*: fewer particles and distant updates for maximum frame rate. |
| **Frame Rate** | `Unlocked` / `30 FPS` | *Unlocked*: up to 60 FPS. *30 FPS*: locked 30 FPS everywhere for even pacing while keeping normal game speed. |
| **Resolution** | `Full` / `Dynamic` / `Lower` | *Full*: native `960×544`. *Dynamic*: scales to `720×408` only when GPU-bound. *Lower*: always `720×408` for maximum headroom. |

### Gameplay
| Setting | Options | Description |
| --- | --- | --- |
| **Light Dash on Triangle** | `Off` / `On` | Press **Triangle** near a trail of rings to Light Speed Dash (Sonic & Shadow), keeping the action button free for other moves. |
| **No Delayed Rail Grinding** | `Off` / `On` | Stay balanced on rails with no side-hanging delay, no unwanted speed loss, and no falling off sharp curves. |
| **Consistent Homing Bounce** | `Off` / `On` | Holding jump after a homing attack consistently gives the high bounce. |
| **Analog Stick Calibration Fix** | `Off` / `On` | Fixes the over-sensitive analog stick curve from the GameCube-era port for smoother rail grinding and precision steering. |
| **Bumper Rail Switching** | `Off` / `Default + Bumper` / `Default only` / `Bumper only` | Reliable high-speed rail switching with the analog stick and/or `L` / `R` bumpers. |
| **Shadow Homing Warp** | `Off` / `On` | Shadow vanishes in a cross of light with a fading afterimage when homing onto an enemy and reappears on impact. |
| **Warp Effect Colour** | `Green` / `Blue` / `Yellow` / `Red` | Chooses the colour of Shadow's Homing Warp light streaks and afterimage (enable *Homing Reticle* to draw effect sprites). |
| **Homing Reticle** | `Off` / `On` + Lock-on Sound + per-character colours | Displays a spinning lock-on reticle on your mid-air homing target for Sonic, Shadow, Amy, and Metal Sonic (7 selectable colours each + optional lock-on beep). |
| **Somersault Colour** | `Original` / `Blue` / `Yellow` / `Pink` / `Dark Purple` / `Green` / `Light Blue` | Per-character colour customization for the somersault flame and Flame Ring (Sonic, Shadow, Amy, Metal Sonic). |
| **Ancient Light Colour** | `Original` / `Blue` / `Red` / `Pink` / `Purple` / `Yellow` / `Green` / `Orange` | Per-character colour customization for the Ancient Light charge glow (Sonic, Shadow, Amy, Metal Sonic). |
| **Chao Walker Mech Speed** | `Off` / `On` | Gives Tails, Eggman, and Dark Chao Walker the Chao Walker's faster mech running speed and acceleration. |
| **Infinite Lives** | `Off` / `On` | Lives never run out; the life icon stays on screen without the counter. |

### Interface
| Setting | Options | Description |
| --- | --- | --- |
| **Hide Loading Screen** | `Off` / `On` / `Hybrid` | *Off*: shows Now Loading everywhere. *On*: hides Omochao tips and Now Loading. *Hybrid*: hides loading screens right before stage title cards while keeping them elsewhere. |
| **Main Menu Chao World Button** | `Off` / `On` | Adds a direct **CHAO WORLD** shortcut button to the main menu. |

### Audio
| Setting | Options | Description |
| --- | --- | --- |
| **Music Volume** | `0% – 100%` | Independent background music volume control. |
| **Sound Effects Volume** | `0% – 100%` | Independent in-game SFX volume control (cutscenes keep their own balance). |
| **Voice Volume** | `0% – 100%` | Independent character voice volume control. |

### Chao World
| Setting | Options | Description |
| --- | --- | --- |
| **Chao Race Prizes** | `Off` / `On` | Every Chao Race awards Chaos Drives and Rings when you return to the garden (capped to available garden space). |
| **Chao Karate Prizes** | `Off` / `On` | Winning a Chao Karate tournament awards Chaos Drives and Rings (+100 Rings per round won). |
| **Prizes When Losing** | `Off` / `On` | A Chao that doesn't finish first still earns a third of the prize. |
| **Prize Preview** | `Off` / `On` | Displays each race's and tournament's rewards directly on the select menus. |
| **Chaos Drive Power** | `Normal` / `x2` / `x3` | Multiplier for how much a Chaos Drive raises its stat. |
| **Lucky Chaos Drives** | `Off` / `On` | Gives a 25% chance for a Chao to leave its Chaos Drive behind to be reused. |
| **Magnetic Chaos Drives** | `Off` / `On` | Chaos Drives dropped by enemies fly straight toward your character. |
| **Immortal Chao** | `Off` / `On` | Chao never die of old age or reincarnate, staying at their current life stage. |
| **Chao World HUD** | `Off` / `On` | Shows your Ring total while inside Chao World. |

---

## Install or update

1. **Download three files** from the release page. Get the **VPK**, the **mod pack ZIP**, and **one builder ZIP** for your operating system.
2. **Build the data folder.** Extract the builder and put the zipped mod pack next to it. Run the builder and select your Steam game folder or your backed-up Vita `sa2v` folder.
3. **Copy and install.** Copy the new `sa2v` folder to `ux0:data` and install the VPK through VitaShell.

**Already installed v0.9 or Battle 1.0.1?** Back up your `sa2v` folder first. See the [update steps](EDITIONS.md#update-an-existing-install) to carry over saves and settings.

[Full installation guide](EDITIONS.md) · [Troubleshooting](EDITIONS.md#troubleshooting) · [Release downloads](https://github.com/Pathz0rum/SA2BDE-Vita/releases/tag/sa2bde-v1.0.1)

## Updating

Install the new VPK over the existing application. If the release notes say the data folder has changed, follow the [installation and upgrade guide](EDITIONS.md) to rebuild `sa2v` and carry over your saves and compatible configuration settings. Back up the existing folder before copying the replacement.

## Building from Source

The upstream Battle engine build is documented below. The Definitive Edition and Original SA2 modes use the v0.9 executable with the pause fix backported. Full instructions for setting up the Remill 5.0.7 Docker lifter, translating your own Steam `sonic2app.exe`, and compiling `eboot.bin` / `.vpk` with VitaSDK & CMake are documented in [BUILD.md](BUILD.md).

---

## Reporting Issues

Please open a [GitHub Issue](../../issues) with:
- Your Vita model (1000/2000) and any enabled Game Settings toggles
- Stage/area and steps to reproduce
- Any screenshots or `.psp2dmp` crash dumps from `ux0:data/`

---

## License & Third-Party Notices

This project is licensed under the **GNU General Public License v3.0 (`GPL-3.0-only`)** — see [LICENSE](LICENSE).

Portions of the runtime (`runtime/crt/opensa2/`) and post-lift x87 IR passes (`research/OpenSA2/tools/`) are derived from **[OpenSA2](research/OpenSA2/NOTICE)** (`Copyright (C) 2026 kittycache`, `GPL-3.0-only`). Full attribution for OpenSA2 and third-party components (`pl_mpeg`, DejaVu/Bitstream Vera Fonts, Wine/Unicode/CLDR locale tables, Remill, and FFmpeg) is provided in [NOTICE](NOTICE) and [research/OpenSA2/THIRD_PARTY_NOTICES.md](research/OpenSA2/THIRD_PARTY_NOTICES.md).

And obviously, thank CoolPain6315 for this :)

---

## Legal Disclaimer

*Sonic Adventure 2* and *Sonic Adventure 2: Battle* are trademarks and © SEGA. This project is an unofficial, non-commercial fan port and is not affiliated with or endorsed by SEGA or Sony Interactive Entertainment. No original game assets, textures, or audio files are distributed in this repository.
