"""Build a French three-edition installation entirely from local inputs."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED
import zlib
import sa2v_builder as base

TOOLS = Path(__file__).resolve().parent
UI = TOOLS / "french_ui"
NATIVE = TOOLS.parent / "runtime" / "native"
PACKS = {
    "sa2v": (
        "SA2V-ModPack-2026.12.23.1.zip",
        "8ba9e3d5a9364a1258b3082fb6f5a97bb7e9da17152c7a753149904fb9d34cac",
    ),
    "sa2b": (
        "SA2V-ModPack-0.9.zip",
        "f57c6fa6f05f556b8da828b9ada0d7ea265abd35b3b22c77f7bc5fbc595044bc",
    ),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def profile(mode):
    return json.loads((UI / (mode + ".json")).read_text())


def executable(source, mode):
    """Change only the version-pinned localized spans and validate the full ELF digest."""
    spec = profile(mode)
    require(
        sha256(source).hexdigest() == spec["source"],
        "Unsupported executable for " + mode,
    )
    header = bytearray(source[:4096])
    size = 71345396 if mode == "battle" else 73015818
    struct.pack_into("<Q", header, 24, size)
    elf = bytearray(size)
    elf[:52] = source[160:212]
    elf[52:148] = source[224:320]
    for j, edits in enumerate(spec["segments"]):
        pos = 320 + 32 * j
        start, n = struct.unpack_from("<QQ", source, pos)
        data = bytearray(zlib.decompress(source[start : start + n]))
        for off, value in edits:
            buf = bytes.fromhex(value)
            data[off : off + len(buf)] = buf
        dest = struct.unpack_from("<I", source, 228 + 32 * j)[0]
        elf[dest : dest + len(data)] = data
        packed = zlib.compress(data, 6)
        header.extend(bytes(-len(header) % 16))
        struct.pack_into("<QQ", header, pos, len(header), len(packed))
        header.extend(packed)
    require(
        sha256(elf).hexdigest() == spec["target"],
        "Unexpected target digest for " + mode,
    )
    header[468:500] = sha256(elf).digest()
    struct.pack_into("<Q", header, 32, len(header))
    return header


def generate(old, new, root, tmp, selector):
    v, b = root / "sa2v", root / "sa2b"
    settings = tmp / "settings.png"
    settings.write_bytes(old.read("sce_sys/livearea/contents/settings.png"))
    out = tmp / "textures"
    subprocess.run(["node", UI / "graphics.js", v, settings, out], check=True)
    event = v / "mods/cutscenes/gd_PC/EVENT/e0361.prs"
    subprocess.run([sys.executable, UI / "opening.py", v, event], check=True)
    report = json.loads((out / "review.json").read_text(encoding="utf8"))
    assets = out / "refined"
    counts = []
    for folder in (v, b):
        count = 0
        for item in report["manifest"]:
            dest = folder / item["f"]
            if not dest.exists():
                continue
            require(
                base.sha256_file(dest) == item["original"],
                "Unexpected input " + item["f"],
            )
            shutil.copyfile(assets / item["f"], dest)
            require(
                base.sha256_file(dest) == item["translated"], "Bad texture " + item["f"]
            )
            count += 1
        counts.append(count)
        require(
            b'Language="3"' in (folder / "save/Config/UserConfig.cfg").read_bytes(),
            "Expected French configuration",
        )
    require(counts == [23, 9], "Unexpected UI inventory")
    (v / "set.cfg").write_bytes((v / "run.cfg").read_bytes() + b"\noptions_screen=2\n")
    shutil.copyfile(UI / "opt_mod.cfg", v / "opt_mod.cfg")
    (v / "opt_sa2.cfg").write_bytes(b"version=2\ncfgver=2\nmode=sa2\nno_dlc=1\n")
    cards = tmp / ("cards.exe" if os.name == "nt" else "cards")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ziglang",
            "cc",
            "-DSA2V_UI_FR=1",
            "-std=gnu99",
            "-I" + str(NATIVE),
            UI / "cards.c",
            *[
                NATIVE / f
                for f in ("sa2v_options.c", "sa2v_optpack.c", "sa2v_font_data.c")
            ],
            "-o",
            cards,
        ],
        check=True,
    )
    subprocess.run([cards], cwd=assets, check=True)
    dest = root / "SA2BDE-Vita-1.0.1-FR.vpk"
    with ZipFile(dest, "x", ZIP_DEFLATED) as z:
        z.write(selector, "eboot.bin")
        for i in range(5):
            page = assets / f"{i}.bin"
            require(page.stat().st_size == 960 * 544 * 4, "Invalid selector page")
            z.write(page, page.name)
        for mode in ("de", "sa2", "battle", "settings"):
            z.writestr(
                mode + ".self",
                executable((new if mode == "battle" else old).read("eboot.bin"), mode),
            )
        for name in (
            "sce_sys/param.sfo",
            "sce_sys/trophy/SAVP00011_00/TROPHY.TRP",
            "sce_sys/livearea/contents/template.xml",
            "sce_sys/icon0.png",
            "sce_sys/pic0.png",
            "sce_sys/livearea/contents/bg.png",
            "sce_sys/livearea/contents/startup.png",
            "sce_sys/livearea/contents/settings.png",
        ):
            data = (old if name.endswith(".png") else new).read(name)
            if name.endswith("settings.png"):
                data = (out / "live2.png").read_bytes()
            if name.endswith("template.xml"):
                data = data.replace(b'content-rev="28"', b'content-rev="29"')
            z.writestr(name, data)
    with ZipFile(dest) as z:
        require(z.testzip() is None, "VPK CRC failure")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("steam", type=Path, nargs="?")
    parser.add_argument("--inputs", type=Path, default=TOOLS.parent / "inputs")
    parser.add_argument("--output", type=Path, default=TOOLS.parent / "Output")
    parser.add_argument("--selector", type=Path, default=TOOLS.parent / "selector.bin")
    a = parser.parse_args()
    steam = a.steam or Path(
        input("Dossier Steam de Sonic Adventure 2 > ").strip().strip('"')
    )
    require(
        not a.output.exists(),
        "Choose a new output folder. Existing installations are preserved.",
    )
    require(
        a.selector.is_file(),
        "Missing selector.bin. Use a builder release or compile selector.c.",
    )
    require(
        shutil.which("ffmpeg") and shutil.which("node"),
        "Install FFmpeg and Node.js first",
    )
    require(
        base.sha256_file(steam / "sonic2app.exe")
        == "4b1e09d782a2d919cbed2324ba2c0c78ef5fbe1677d400edab39608191f12c16",
        "Unsupported Steam executable",
    )
    for name, digest in PACKS.values():
        require(base.sha256_file(a.inputs / name) == digest, "Wrong pack " + name)
    with (
        ZipFile(a.inputs / "SA2BDE-v0.9.vpk") as old,
        ZipFile(a.inputs / "SA2B-Vita-v1.0.1.vpk") as new,
    ):
        for archive, key in ((old, "de"), (new, "battle")):
            require(
                sha256(archive.read("eboot.bin")).hexdigest() == profile(key)["source"],
                "Wrong VPK for " + key,
            )
        a.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
            root = Path(tmp) / "Output"
            for key, (name, _) in PACKS.items():
                folder = root / key
                folder.mkdir(parents=True)
                base.convert(
                    str(steam), str(a.inputs / name), str(folder), True, french=True
                )
                for ext in ("idx", "h264"):
                    require(
                        len(list((folder / "mods/movies").glob("*." + ext))) == 13,
                        "Incomplete movies. Check FFmpeg and libx264.",
                    )
            generate(old, new, root, Path(tmp), a.selector)
            root.rename(a.output)
    print("Installation prête", a.output)


if __name__ == "__main__":
    main()
