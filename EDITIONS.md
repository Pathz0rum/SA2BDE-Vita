# Install or update SA2BDE-Vita

[**Download 1.0.1**](https://github.com/Pathz0rum/SA2BDE-Vita/releases/tag/sa2bde-v1.0.1) · [**First install**](#first-install) · [**Update an existing install**](#update-an-existing-install) · [**Troubleshooting**](#troubleshooting)

## 1. Download three files

| Download | File |
| --- | --- |
| **Vita app** | `SA2BDE-Vita-v1.0.1.vpk` |
| **Mod pack** | `SA2DBE-ModPack.zip` |
| **One builder** | `SA2BDE-Vita-1.0.1-Windows.zip`, `SA2BDE-Vita-1.0.1-MacOS.zip`, or `SA2BDE-Vita-1.0.1-Linux.zip` |

## 2. Build the data on your computer

1. Extract the **builder ZIP** into its own folder.
2. Put **`SA2DBE-ModPack.zip`** in that folder. Keep it zipped.
3. Start the builder for your operating system.

| System | Open |
| --- | --- |
| **Windows** | `SA2BDE-Builder.exe` |
| **macOS** | `Build.command` |
| **Linux** | Run `sh Build.sh` from the extracted folder |

macOS and Linux require Python 3.9 or later. The builder creates a new **`sa2v`** folder beside itself.

### First install

1. At the first prompt, choose your **Steam Sonic Adventure 2 game folder**. In Steam, right-click the game and choose **Manage → Browse local files** to find it.
2. At the second prompt, press **Enter** for a fresh install.

### Update an existing install

1. Copy **`ux0:data/sa2v`** from your Vita to your computer. Store the backup outside the builder folder.
2. At the first prompt, choose that **`sa2v` backup**. Select the folder that contains `sonic2app.exe`. The builder asks for Steam files if it cannot reuse the files it needs.
3. Wait for **Done**. The builder copies your saves, preserves your game language, and carries over matching settings.

Use these steps for **SA2BDE 0.9** and **SA2B-Vita 1.0.1**. You can also choose Steam first and give the Vita backup at the second prompt.

## 3. Install on the Vita

1. If updating, rename the old Vita data folder to **`sa2v-backup`**. Keep your computer backup too.
2. Copy the new **`sa2v`** folder into **`ux0:data`**. In VitaShell, check for **`ux0:data/sa2v/sonic2app.exe`**.
3. Open **`SA2BDE-Vita-v1.0.1.vpk`** in VitaShell to install it. It installs over the existing app under title ID **`SAVP00011`**.
4. Launch from LiveArea. **Definitive Edition**, **Battle**, and **Sonic Adventure 2** share the new data folder. If you updated, check that your saves load before removing your backup.

For future updates, install the new VPK over the existing app. Rebuild `sa2v` and carry over your saves and settings when the release notes call for it.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| **The builder cannot find the mod pack** | Put the intact `SA2DBE-ModPack.zip` next to the extracted builder. |
| **The builder cannot find the game** | Choose the actual Steam game folder or the copied Vita `sa2v` folder. Both contain `sonic2app.exe`. Download the current builder if the first prompt mentions only Steam. |
| **The builder already has an output folder** | Move that `sa2v` folder somewhere else before running the builder again. |
| **The game cannot find its data** | Check VitaShell for `ux0:data/sa2v/sonic2app.exe`. The path should contain one `sa2v` folder. |

Fresh installs default to French. The added menus and graphics in this release are French. The Windows builder and all three Vita3K launch paths were tested. Physical Vita gameplay and native macOS and Linux execution remain unverified.
