"""Package only builder sources, license files and the compiled selector."""

from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

root = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
files = [
    root / f
    for f in (
        "README.md",
        "EDITIONS.md",
        "LICENSE",
        "NOTICE",
        "tools/editions.py",
        "tools/test_editions_pause.py",
        "tools/sa2v_builder.py",
        "tools/setup_editions.py",
        "tools/requirements-editions.txt",
    )
]
files += sorted(
    p
    for p in (root / "tools/french_ui").iterdir()
    if p.is_file() and p.suffix in (".md", ".json", ".c", ".js", ".py", ".cfg", ".S")
)
for stem in (
    "options.c",
    "options.h",
    "optpack.c",
    "optpack.h",
    "optscreen.c",
    "optscreen.h",
    "optscreen_gs.h",
    "osmem.h",
    "optaudio.h",
    "ui_text.h",
    "font.h",
    "font_data.c",
):
    files.append(root / ("runtime/native/sa2v_" + stem))
for platform, ext in [("Windows", "cmd"), ("Mac", "command"), ("Linux", "sh")]:
    with ZipFile(
        out / ("SA2BDE-Vita-1.0.1-" + platform + ".zip"), "w", ZIP_DEFLATED
    ) as z:
        for p in files:
            z.write(p, p.relative_to(root).as_posix())
        z.write(sys.argv[2], "selector.bin")
        name = ZipInfo("Build." + ext)
        name.external_attr = 0o100755 << 16
        cmd = (
            '@echo off\r\ncd /d "%~dp0"\r\npy -3.12 tools\\setup_editions.py %*\r\nif errorlevel 1 pause\r\n'
            if ext == "cmd"
            else '#!/bin/sh\nset -eu\ncd "$(dirname "$0")"\nexec python3.12 tools/setup_editions.py "$@"\n'
        )
        z.writestr(name, cmd)
