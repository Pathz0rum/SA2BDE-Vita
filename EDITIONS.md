# Installation

Download SA2BDE-Vita-v1.0.1.vpk, SA2DBE-ModPack.zip and the builder ZIP for your operating system from the release. Extract the builder ZIP and put SA2DBE-ModPack.zip in the extracted folder.

Run SA2BDE-Builder.exe on Windows, Build.command on macOS, or sh Build.sh on Linux. At the first prompt, choose your Steam Sonic Adventure 2 game directory or a backup of your Vita's `ux0:data/sa2v` folder. Choose the folder that contains `sonic2app.exe`. If you start with a Vita backup, the builder reuses files that match the expected hashes and carries over your saves and settings automatically. It asks for the Steam folder if the backup lacks the required files. If you start with Steam, supply the Vita backup at the second prompt or leave it empty for a fresh install.

macOS and Linux require Python 3.9 or later. The builder writes a new `sa2v` folder beside itself. Keep your backup in a separate directory so the builder can create its output without overwriting it.

Copy sa2v to ux0:data on the Vita. Install the VPK with VitaShell. This replaces the existing SAVP00011 application. Back up your saves before copying files over an existing installation.

The launcher offers Definitive Edition, Battle, Sonic Adventure 2 and Settings. These choices use one sa2v data folder. The VPK and the mod pack must come from the same release.

Windows building and the three launch paths were exercised locally. Physical Vita gameplay and native macOS and Linux execution remain unverified.

## Upgrading from SA2B-Vita 1.0.1 or SA2BDE-Vita 0.9

Both releases use the title ID SAVP00011. Back up the entire existing ux0:data/sa2v folder to your computer before installing. Give the backup to the builder at the first prompt, or choose Steam first and give the backup at the second prompt. The builder copies the save folder, retains options.cfg for Battle and copies matching numeric options into the Definitive Edition and Sonic Adventure 2 settings. Options without a match retain their edition defaults. It preserves the language selection in your existing game configuration. New installations default to French. The added menus and graphics currently remain French when another language is selected. Review the settings after installing, since version-specific and per-edition options may not have an equivalent.

Install the new VPK over the existing application. Copy the newly built sa2v to ux0:data, preserving the backup separately. Both 1.0.1 and 0.9 users need the new folder for the updated French assets, opening and shared configuration. To avoid stale files, rename the old Vita sa2v folder before copying the new one, then retain the backup until you have confirmed your saves.
