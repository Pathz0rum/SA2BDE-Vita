# SA2BDE-Vita 1.0.1-1 builder

This builder prepares one bilingual `sa2v` folder on your computer. The builder ZIP contains no game files, mod assets, or Vita executables. Use your own game files and your existing **SA2DBE-ModPack.zip** from SA2BDE-Vita **1.0.1**.

1. Extract this builder ZIP and place your existing **SA2DBE-ModPack.zip** beside the builder. Leave the mod pack zipped.
2. On Windows, open **SA2BDE-Builder.exe**. On macOS, open **Build.command**. On Linux, run **sh Build.sh** from the extracted folder. macOS and Linux need Python 3.9 or later.
3. For an upgrade, select the copied **Vita sa2v backup** at the first prompt, keeping the backup outside the builder folder. The builder asks for your Steam game folder if it needs original files. For a fresh install, select the Steam game folder and leave the backup prompt blank.
4. Copy the generated **sa2v** folder to **ux0:data**. Keep the previous folder as a backup. This data is intended for the matching **1.0.1-1 bilingual VPK**.

**A one-time rebuild is required** for SA2BDE 0.9, SA2B-Vita, and earlier SA2BDE 1.x releases. The builder creates both menu language sets locally and copies saves and matching settings from the backup.
