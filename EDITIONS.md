# Installation

Download SA2BDE-Vita-v1.0.1.vpk, SA2DBE-ModPack.zip and the builder ZIP for your operating system from the release. Extract the builder ZIP and put SA2DBE-ModPack.zip in the extracted folder.

Run SA2BDE-Builder.exe on Windows, Build.command on macOS, or sh Build.sh on Linux. Enter the path to your Steam Sonic Adventure 2 game directory when prompted. macOS and Linux require Python 3. The builder creates sa2v beside itself and refuses to overwrite an existing sa2v folder. It uses your Steam game files and the mod pack to create the data folder. The game is not included in the release.

Copy sa2v to ux0:data on the Vita. Install the VPK with VitaShell. This replaces the existing SAVP00011 application. Back up your saves before copying files over an existing installation.

The launcher offers Definitive Edition, Battle, Sonic Adventure 2 and Settings. These choices use one sa2v data folder. The VPK and the mod pack must come from the same release.

Windows building and the three launch paths were exercised locally. Physical Vita gameplay and native macOS and Linux execution remain unverified.
