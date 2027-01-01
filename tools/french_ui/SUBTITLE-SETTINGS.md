# Subtitle language in Settings

Open **Settings** from LiveArea or highlight the **Settings** card in the edition selector. Press **Triangle** to change **Text and subtitles** and **Cross** to open the existing game settings. Voice language is still controlled in the game.

The port stores the engine's shared menu text and subtitle language in the `Language` field of `sa2v/save/Config/UserConfig.cfg`. The selector edits that field only and selects the matching localized data folder.

To build the selector, use VitaSDK from the repository root:

```sh
arm-vita-eabi-gcc -O2 -mthumb -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -Wl,-q \
  tools/french_ui/bilingual_selector.c -lSceDisplay_stub -lSceCtrl_stub \
  -lSceAppMgr_stub -lSceAppUtil_stub -lSceSysmem_stub -lSceIofilemgr_stub -o selector.elf
vita-elf-create -s selector.elf selector.velf
vita-make-fself -s -c selector.velf eboot.bin
```

The card generator uses the existing bilingual data. Compile it with a host C compiler alongside `runtime/native/sa2v_options.c`, `runtime/native/sa2v_optpack.c`, and `runtime/native/sa2v_font_data.c`, using `-O0 -std=gnu99 -Iruntime/native` and linking the host math library where necessary. Run the generator in an empty work directory containing the existing `en` and `fr` asset trees. Use `--settings-only` to generate only the six settings cards. Replace those cards and the selector in a local copy of the bilingual VPK.
