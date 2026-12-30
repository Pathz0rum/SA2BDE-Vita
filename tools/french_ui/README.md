# Optional French graphics tools

These tools run locally. No game data or prebuilt textures are included. They are independent of the native UI build and never run during a normal build.

For the texture pass, use Node 24 or newer. Run npm install in this directory, then run the following command with an unmodified 2026.12.23.1 data folder, the settings image from the corresponding VPK and a new output directory.

    node graphics.js stock_sa2v settings.png output

The tool checks input hashes, uses the original font atlases and French resources, and writes the replacement packs under output/refined. The LiveArea settings button is output/live2.png. Inspect the decoded textures under output/audit and the per-label bounds and hashes in output/review.json. The regular atlas supplies two punctuation marks that the heading atlas lacks.

For Battle, apply only the files present in its manifest with identical stock SHA-256 values. Keep all other assets from the Battle builder. Do not install the v0.9 pack as a replacement for Battle.

For an optional v0.9 Definitive Edition intro, install Pillow, NumPy, opencv-python-headless and Shapely 2.1 or later. Run with Python 3.12 and an unused destination filename.

    python opening.py stock_sa2v e0361.prs

This tool uses two hash-checked local inputs. It builds raised letters from the title artwork, reuses the Battle material and animation, and checks the PRS round trip. The result is only intended for the v0.9 cutscene override at mods/cutscenes/gd_PC/EVENT/e0361.prs. Leave the base event untouched. The tool relies on unused space in this specific event layout.
