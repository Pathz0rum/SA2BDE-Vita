# Building the three-edition release

Use a clean output directory and your own Steam game with the Battle DLC. The builder reads both original mod packs locally and preserves their contents except for the French UI replacements and settings. It never uploads files.

## Requirements

Install Python 3.12, Node.js 24 or later with npm, and FFmpeg with libx264 on your PATH. Allow at least 8 GB of free space. The platform launchers create a local virtual environment and install the Python and Node dependencies from PyPI and npm. They need an internet connection for setup.

Extract the builder for your platform. Create an inputs folder beside the launcher and put these four original files in it.

- SA2BDE-v0.9.vpk from the original Definitive Edition release. Rename the unmodified VPK to this filename if needed.
- SA2V-ModPack-2026.12.23.1.zip from the original Definitive Edition builder.
- SA2B-Vita-v1.0.1.vpk from the [upstream hotfix](https://github.com/CoolPain6315/SA2B-Vita/releases/tag/v1.0.1).
- SA2V-ModPack-0.9.zip from the builder attached to that hotfix. The pack retains its original upstream version number.

Run Build.cmd on Windows, Build.command on macOS or sh Build.sh on Linux. Enter the path to the Steam directory containing sonic2app.exe. A new Output folder contains the VPK, sa2v and sa2b. Keep the two data folders separate. Back up existing saves before copying anything to the Vita.

Copy both directories into ux0:data. Install the single VPK with VitaShell. The title ID SAVP00011 is shared with the original app, so installation replaces its application files. Use left and right to choose, then press Cross. Hold Triangle while starting the chosen engine to request settings. Definitive Edition and Original share saves. Battle uses its own folder. The optional file ux0:data/sa2v/edition.txt starts a specific edition directly when its first character is 0, 1, 2 or 3 respectively for Definitive Edition, Battle, Sonic Adventure 2 or Settings. Omit the file for the menu.

## Source and verification

The public Battle sources include the upstream pause fix. The builder applies localized string, path and pause-handler edits to hash-checked, locally supplied executables and checks the full reconstructed ELF digest for each mode. It does not lift or relink the three game executables. The original DE runtime source is unavailable. Its mode presets are stored in opt_mod.cfg and opt_sa2.cfg. The Settings card uses set.cfg and the Definitive Edition options file. Use the outer launcher to switch engines. The Version page inside the v0.9 settings selects a preset within that engine. The opening override depends on the cutscene fixes option in DE.

From a repository checkout, build the selector using VitaSDK on PATH, then run the builder with Python and the dependencies in tools/requirements-editions.txt and tools/french_ui/package-lock.json.

    arm-vita-eabi-gcc -O2 -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -Wl,-q tools/french_ui/selector.c -lSceAppUtil_stub -lSceDisplay_stub -lSceCtrl_stub -lSceAppMgr_stub -lSceSysmem_stub -o select.elf
    vita-elf-create -s select.elf select.velf
    vita-make-fself -s -c select.velf selector.bin
    python tools/editions.py /path/to/steam/game --inputs inputs --output Output

The Windows build pipeline and Vita3K launch paths have been exercised. Physical hardware, full gameplay, macOS and Linux are unverified. French text uses the original fonts. Some native menus have ASCII-only glyphs. Voices, proper names and logos retain the original presentation.

## Pause regression test

The stock renderer already consumes the guest return address. Both v0.9 entry points used to consume it again. The backport preserves the separate custom renderer return, passes the stock guest program counter and skips drawing when the signed pause flag is negative. See tools/french_ui/pause.S for the Thumb code. Its offsets are relative to the verified v0.9 code segment at 0x13b000. The corresponding call relocation moves from 0x13efba to 0x13efc4.

With Unicorn installed, run the following against your locally built VPK.

    python tools/test_editions_pause.py Output/SA2BDE-Vita-1.0.1-FR.vpk

The test executes the stock ARM renderer with synthetic game state. It stubs the nested graphics calls and the custom renderer, checks the stack adjustment, and verifies that the slot list is restored. It does not test play on a physical Vita.
