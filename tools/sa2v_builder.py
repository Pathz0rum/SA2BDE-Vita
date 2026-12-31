#!/usr/bin/env python3
"""SA2V Builder (Python edition): makes the PS Vita data folder from YOUR Steam copy of Sonic Adventure 2.

Re-implementation of the Go "SA2V Builder 1.0.0" (tester mode), written from its observed behaviour and
disassembly because the Go source was lost. Same inputs give the same output folder (byte for byte; only the
"built" time stamp in pack_version.txt differs). Python 3.6+ standard library only; ffmpeg is optional.

How it works (the whole algorithm):
  1. Find the mod pack SA2V-ModPack-<ver>.zip beside this program and the Steam "Sonic Adventure 2" folder
     (argument, Steam library folders, or typed/dragged by you).
  2. Read manifest.json from the pack. Every entry says which output file to make, its size and sha256:
       raw    = file stored in the pack (files/NNNNN.bin), written as is
       steam  = copied from your Steam folder (path matched case-insensitively), sha256 checked
       delta  = rebuilt from one or more Steam files plus a small patch in the pack (copy/literal/xor ops)
       movie  = cutscene converted from your Steam .sfd by ffmpeg (libx264) into mods/movies/*.h264 + .idx
     first_install entries (default config) are only written when you answer Y.
  3. Files that already exist with the right size and sha256 are left alone (re-runs are quick).
  4. Writes pack_version.txt. Your Steam folder is only read; nothing is uploaded.

Usage:  python3 sa2v_builder.py [path/to/Sonic Adventure 2] [options]     (see --help)
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import zipfile

VERSION = "1.0.0"
OUT_NAME = "OUTPUT - copy this sa2v folder to ux0-data"
VERBOSE = False


def vlog(msg):
    if VERBOSE:
        sys.stdout.write("\n  [v] " + msg + "\n")
        sys.stdout.flush()


class Stop(Exception):
    pass


# ---------------------------------------------------------------- terminal helpers
def ask(prompt):
    """Print prompt, read a line. Strips spaces, quotes and the backslash-escaped spaces a drag-and-drop adds."""
    sys.stdout.write(prompt)
    sys.stdout.flush()
    line = sys.stdin.readline()
    if line == "":
        raise EOFError
    s = line.strip().strip("\"'")
    return s.replace("\\ ", " ")


def pause():
    sys.stdout.write("\nPress Enter to close this window.")
    sys.stdout.flush()
    try:
        sys.stdin.readline()
    except Exception:
        pass


def here():
    """Folder of this program (symlinks resolved), like the Go exeDir(); macOS App Translocation -> cwd."""
    d = os.path.dirname(os.path.realpath(os.path.abspath(sys.argv[0] if getattr(sys, "frozen", False) else __file__)))
    if "AppTranslocation" in d:
        return os.getcwd()
    return d


# ---------------------------------------------------------------- finding things
def is_sa2(d):
    if not d:
        return False
    exe = os.path.join(d, "sonic2app.exe")
    if not (os.path.exists(exe) and not os.path.isdir(exe)):
        return False
    if os.path.isdir(os.path.join(d, "resource", "gd_PC")):
        return True
    # case-insensitive filesystems are not guaranteed on Linux: accept any case of resource/gd_pc
    try:
        for a in os.listdir(d):
            if a.lower() == "resource" and os.path.isdir(os.path.join(d, a)):
                for b in os.listdir(os.path.join(d, a)):
                    if b.lower() == "gd_pc" and os.path.isdir(os.path.join(d, a, b)):
                        return True
    except OSError:
        pass
    return False


def steam_roots():
    h = os.path.expanduser("~")
    roots = []
    if sys.platform.startswith("linux") or sys.platform.startswith("freebsd"):
        roots += [os.path.join(h, ".local/share/Steam"), os.path.join(h, ".steam/steam"), os.path.join(h, ".steam/root"),
                  os.path.join(h, ".steam/debian-installation"),
                  os.path.join(h, ".var/app/com.valvesoftware.Steam/.local/share/Steam"),
                  os.path.join(h, ".var/app/com.valvesoftware.Steam/data/Steam"),
                  os.path.join(h, "snap/steam/common/.local/share/Steam"), os.path.join(h, "Steam"),
                  os.path.join(h, "steamcmd")]
    elif sys.platform == "darwin":
        roots += [os.path.join(h, "Library/Application Support/Steam"), os.path.join(h, "Steam"), os.path.join(h, "steamcmd")]
        import glob
        roots += sorted(glob.glob(os.path.join(h, "Library/Application Support/CrossOver/Bottles/*/drive_c/Program Files (x86)/Steam")))
    elif os.name == "nt":
        for env in ("ProgramFiles(x86)", "ProgramFiles"):
            if os.environ.get(env):
                roots.append(os.path.join(os.environ[env], "Steam"))
        roots.append(r"C:\Program Files (x86)\Steam")
    return roots


def steam_libraries():
    """Candidate 'Sonic Adventure 2' folders: ~/SA2-Steam, then each Steam root and its libraryfolders.vdf entries."""
    out, seen = [], set()

    def add(p):
        k = os.path.normcase(os.path.normpath(p))
        if k not in seen:
            seen.add(k)
            out.append(p)

    add(os.path.join(os.path.expanduser("~"), "SA2-Steam"))
    for r in steam_roots():
        if not os.path.isdir(r):
            continue
        libs = [r]
        for vdf in (os.path.join(r, "steamapps", "libraryfolders.vdf"), os.path.join(r, "config", "libraryfolders.vdf")):
            try:
                txt = open(vdf, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for m in re.finditer(r'"path"\s+"([^"]*)"', txt):
                libs.append(m.group(1).replace("\\\\", "\\"))
            for m in re.finditer(r'"\d+"\s+"([^"]*)"', txt):   # old vdf format: "1" "/path"
                if os.sep in m.group(1) or "/" in m.group(1):
                    libs.append(m.group(1).replace("\\\\", "\\"))
        for lib in libs:
            add(os.path.join(lib, "steamapps", "common", "Sonic Adventure 2"))
    return out


def find_sa2():
    for c in steam_libraries():
        if is_sa2(c):
            return c
    return ""


def find_pack(d):
    import glob
    for pat in (os.path.join(d, "SA2V-ModPack*.zip"), os.path.join(d, "..", "SA2V-ModPack*.zip")):
        m = sorted(glob.glob(pat))
        if m:
            return m[-1]
    return ""


def find_ffmpeg(d, override=None):
    if override:
        return override if os.path.isfile(override) else ""
    m = os.uname().machine if hasattr(os, "uname") else ""
    names = []
    if os.name == "nt":
        names = [os.path.join(d, "ffmpeg", "ffmpeg.exe"), os.path.join(d, "ffmpeg.exe")]
    elif sys.platform == "darwin":
        names = [os.path.join(d, "ffmpeg", "ffmpeg-apple-silicon" if m == "arm64" else "ffmpeg-intel")]
    else:
        names = [os.path.join(d, "ffmpeg", "ffmpeg-linux")]
    names += [os.path.join(d, "ffmpeg", "ffmpeg"), os.path.join(d, "ffmpeg", "bin", "ffmpeg"), os.path.join(d, "ffmpeg-bin")]
    for n in names:
        if os.path.isfile(n):
            try:
                if os.name != "nt" and not os.access(n, os.X_OK):
                    os.chmod(n, 0o755)
            except OSError:
                pass
            return n
    return shutil.which("ffmpeg") or ""


# ---------------------------------------------------------------- hashing / progress
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


class Progress:
    def __init__(self, total):
        self.total, self.done, self.last = total, 0, 0.0

    def add(self, n):
        self.done += n
        now = time.time()
        if now - self.last <= 0.5 and self.total != self.done:
            return
        self.last = now
        pct = self.done * 100.0 / self.total if self.total > 0 else 100.0
        sys.stdout.write("\r  %5.1f%%  (%d of %d MB)   " % (pct, self.done >> 20, self.total >> 20))
        sys.stdout.flush()


# ---------------------------------------------------------------- Steam index
def index_steam(root):
    """lower-case relative path ('resource/gd_pc/...') -> real path; skips sub-folders named steamapps or mods
    (Go filepath.WalkDir order: lexical, depth first; symlinked folders are not followed)."""
    idx = {}

    def walk(d, rel):
        try:
            ents = sorted(os.scandir(d), key=lambda e: e.name)
        except OSError:
            return
        for e in ents:
            r = rel + "/" + e.name if rel else e.name
            try:
                isdir = e.is_dir(follow_symlinks=False)
            except OSError:
                isdir = False
            if isdir:
                if e.name.lower() in ("steamapps", "mods"):
                    continue
                walk(e.path, r)
            else:
                idx[r.lower()] = e.path

    walk(root, "")
    return idx


# ---------------------------------------------------------------- delta format
def _uv(buf, pos):
    x = s = 0
    while True:
        if pos >= len(buf):
            raise Stop("corrupt delta")
        b = buf[pos]
        pos += 1
        if b < 0x80:
            return x | (b << s), pos
        x |= (b & 0x7F) << s
        s += 7
        if s > 63:
            raise Stop("corrupt delta")


def apply_delta(srcs, d, size_hint=0):
    """Ops (uvarints): 0 end | 1 idx off n: copy srcs[idx][off:off+n] | 2 n <n bytes>: literal |
    3 idx off n <n bytes>: srcs[idx][off:off+n] XOR bytes."""
    out = bytearray()
    pos = 0
    while True:
        op, pos = _uv(d, pos)
        if op == 0:
            return bytes(out)
        if op in (1, 3):
            i, pos = _uv(d, pos)
            off, pos = _uv(d, pos)
            n, pos = _uv(d, pos)
            if i >= len(srcs) or off + n > len(srcs[i]):
                raise Stop("delta reads outside its source file")
            src = srcs[i][off:off + n]
            if op == 1:
                out += src
            else:
                if n > len(d) - pos:
                    raise Stop("corrupt delta")
                x = d[pos:pos + n]
                pos += n
                out += (int.from_bytes(src, "little") ^ int.from_bytes(x, "little")).to_bytes(n, "little")
        elif op == 2:
            n, pos = _uv(d, pos)
            if n > len(d) - pos:
                raise Stop("corrupt delta")
            out += d[pos:pos + n]
            pos += n
        else:
            raise Stop("unknown delta op")


# ---------------------------------------------------------------- writing
def write_atomic(p, data):
    os.makedirs(os.path.dirname(p), mode=0o755, exist_ok=True)
    with open(p + ".part", "wb") as f:
        f.write(data)
    os.replace(p + ".part", p)


def copy_verified(src, dst, want, prog):
    os.makedirs(os.path.dirname(dst), mode=0o755, exist_ok=True)
    h = hashlib.sha256()
    with open(src, "rb") as fi, open(dst + ".part", "wb") as fo:
        while True:
            c = fi.read(1 << 20)
            if not c:
                break
            h.update(c)
            fo.write(c)
            prog.add(len(c))
    if h.hexdigest() != want:
        os.remove(dst + ".part")
        raise Stop(MSG_DIFFERENT % src)
    os.replace(dst + ".part", dst)


MSG_DIFFERENT = ("this Steam file is different from the official version:\n  %s\nFix: in Steam, right-click Sonic Adventure 2 > "
                 "Properties > Installed Files > Verify integrity, and make sure no PC mods are installed into the game folder. "
                 "Then run this again")
MSG_MISSING = "missing from your Steam folder: %s (verify the game files in Steam)"


# ---------------------------------------------------------------- movies
FFMPEG_ARGS = ["-hide_banner", "-v", "error", "-y", "-i", None, "-map", "0:v:0", "-c:v", "libx264", "-profile:v", "main",
               "-level", "3.1", "-preset", "slow", "-crf", "19", "-bf", "0", "-g", "60", "-refs", "1",
               "-x264-params", "aud=1:repeat-headers=1", "-pix_fmt", "yuv420p", "-r", None, "-f", "h264", None]


def make_movies(steam, movies, outdir, ffmpeg_override=None, skip=False):
    ff = "" if skip else find_ffmpeg(here(), ffmpeg_override)
    if not ff:
        print("Optional step skipped: no ffmpeg found, so cutscene movies will use the game's slower software player.")
        print("  For smoother cutscenes: put ffmpeg (with libx264) next to this program and run it again.")
        return
    sys.stdout.write("Converting %d cutscene movies with ffmpeg (a few minutes)...\n" % len(movies))
    sys.stdout.flush()
    for i, e in enumerate(movies):
        out = os.path.join(outdir, e["out"])
        base = out[:-5] if out.endswith(".h264") else out
        idxp = base + ".idx"
        if os.path.exists(idxp):
            vlog("movie already converted: " + e["out"])
            continue
        src = steam.get(e["src"][0].lower())
        if src is None:
            print("  missing from your Steam folder:", e["src"][0])
            continue
        mv = e["movie"]
        sys.stdout.write("  %d/%d %s\n" % (i + 1, len(movies), os.path.basename(out)))
        sys.stdout.flush()
        os.makedirs(os.path.dirname(out), mode=0o755, exist_ok=True)
        part = out + ".part"
        args = list(FFMPEG_ARGS)
        args[5], args[29], args[32] = src, "%d/%d" % (mv[2], mv[3]), part
        vlog(" ".join([ff] + args))
        try:
            r = subprocess.run([ff] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            err = None if r.returncode == 0 else "exit status %d" % r.returncode
            outtxt = r.stdout.decode("utf-8", "replace").strip()
        except OSError as ex:
            err, outtxt = str(ex), ""
        if err:
            sys.stdout.write("  ffmpeg failed (%s): %s\n  (this ffmpeg may lack libx264; the game will use its software player)\n"
                             % (err, outtxt))
            try:
                os.remove(part)
            except OSError:
                pass
            return
        try:
            data = open(part, "rb").read()
        except OSError as ex:
            print("  ", ex)
            return
        offs, start = [], 0
        while True:
            k = data.find(b"\x00\x00\x00\x01\x09", start)   # one access unit delimiter per frame
            if k < 0:
                break
            offs.append(k)
            start = k + 5
        offs.append(len(data))
        hdr = struct.pack("<4sIIIII", b"SMV1", mv[0], mv[1], mv[2], mv[3], len(offs) - 1)
        try:
            os.replace(part, out)
        except OSError as ex:
            print("  ", ex)
            return
        with open(idxp, "wb") as f:
            f.write(hdr + struct.pack("<%dI" % len(offs), *offs))


# ---------------------------------------------------------------- the build
def go_time():
    t = datetime.datetime.now().astimezone()
    s = t.strftime("%Y-%m-%dT%H:%M:%S")
    off = t.utcoffset()
    if not off:
        return s + "Z"
    m = int(off.total_seconds()) // 60
    sign = "+" if m >= 0 else "-"
    return "%s%s%02d:%02d" % (s, sign, abs(m) // 60, abs(m) % 60)


def convert(sa2, pack, outdir, first, ffmpeg_override=None, no_movies=False, french=False,
            vita_source=None, overlay_paths=()):
    try:
        z = zipfile.ZipFile(pack)
    except (OSError, zipfile.BadZipFile) as ex:
        raise Stop("cannot open the mod pack %s: %s" % (pack, ex))
    with z:
        def member(name):
            try:
                return z.read(name)
            except KeyError:
                raise Stop("mod pack is missing %s (download it again)" % name)

        man = json.loads(member("manifest.json"))
        ents = man["entries"]
        sys.stdout.write("Mod pack %s (%d files)\n" % (man["version"], len(ents)))
        print("Reading your game data...")
        steam = index_steam(sa2) if sa2 else {}
        previous = index_steam(vita_source) if vita_source else {}
        if vita_source:
            # The mods directory is intentionally excluded from the input
            # index. Exact rebuilt outputs can still be reused from there.
            for e in ents:
                path = os.path.join(vita_source, *e["out"].split("/"))
                if os.path.isfile(path):
                    previous[e["out"].lower()] = path
            if not sa2:
                steam = {key[5:]: value for key, value in previous.items()
                         if key.startswith("game/resource/")}
        if not vita_source and "sonic2app.exe" not in steam:
            raise Stop("%s does not contain sonic2app.exe; pick the Sonic Adventure 2 folder itself" % sa2)
        total = sum(e["size"] for e in ents if not (e.get("first_install") and not first))
        prog = Progress(total)
        print("Building the Vita files:")
        movies, kept = [], 0
        for e in ents:
            if e.get("first_install") and not first:
                kept += 1
                continue
            out = os.path.join(outdir, e["out"])
            # The pack includes a first-install config, so the VPK fallback
            # alone cannot select French. Leave existing configurations alone.
            init_fr = french and first and e.get("first_install") and e["out"] == "save/Config/UserConfig.cfg"
            if init_fr and os.path.exists(out):
                kept += 1
                continue
            kind = e["kind"]
            if e["out"] in overlay_paths:
                prog.add(e["size"])
                continue
            if kind == "movie":
                movies.append(e)
                prog.add(e["size"])
                continue
            if os.path.isfile(out) and os.path.getsize(out) == e["size"] and sha256_file(out) == e["sha256"]:
                vlog("up to date: " + e["out"])
                prog.add(e["size"])
                continue
            if kind in ("steam", "delta") and previous:
                old = previous.get(e["out"].lower())
                if old and os.path.getsize(old) == e["size"] and sha256_file(old) == e["sha256"]:
                    copy_verified(old, out, e["sha256"], prog)
                    continue
            if kind == "raw":
                data = member(e["blob"])
                if sha256_bytes(data) != e["sha256"]:
                    raise Stop("mod pack file damaged: %s (download the pack again)" % e["out"])
                if init_fr:
                    if data.count(b'Language="0"') != 1:
                        raise Stop("Unexpected language field in the default UserConfig.cfg")
                    data = data.replace(b'Language="0"', b'Language="3"')
                vlog("raw   %s <- %s" % (e["out"], e["blob"]))
                write_atomic(out, data)
            elif kind == "delta":
                srcs = []
                for s, want in zip(e["src"], e["src_sha256"]):
                    p = steam.get(s.lower())
                    if p is None:
                        raise Stop(MSG_MISSING % s)
                    b = open(p, "rb").read()
                    if sha256_bytes(b) != want:
                        raise Stop(MSG_DIFFERENT % p)
                    srcs.append(b)
                d = member(e["blob"])
                vlog("delta %s <- %s + %s" % (e["out"], ", ".join(e["src"]), e["blob"]))
                data = apply_delta(srcs, d, e["size"])
                if sha256_bytes(data) != e["sha256"]:
                    raise Stop("could not rebuild %s (download the pack again)" % e["out"])
                write_atomic(out, data)
            elif kind == "steam":
                if not e.get("src"):
                    raise Stop(MSG_MISSING % e["out"])
                p = steam.get(e["src"][0].lower())
                if p is None:
                    raise Stop(MSG_MISSING % e["src"][0])
                vlog("steam %s <- %s" % (e["out"], p))
                copy_verified(p, out, e["sha256"], prog)
                continue
            else:
                raise Stop('this mod pack needs a newer builder (kind "%s")' % kind)
            prog.add(e["size"])
        print()
        if movies:
            make_movies(steam, movies, outdir, ffmpeg_override, no_movies)
        txt = ("SA2 Vita data folder built by SA2V Builder\nmod pack %s\nbuilt %s\nfirst install: %s\n"
               % (man["version"], go_time(), "true" if first else "false"))
        with open(os.path.join(outdir, "pack_version.txt"), "w", newline="\n") as f:
            f.write(txt)
        if kept > 0:
            sys.stdout.write("Kept your own save: %d save files were not written (update mode).\n" % kept)


def main():
    global VERBOSE
    ap = argparse.ArgumentParser(description="SA2V Builder: makes the PS Vita data folder (sa2v) from your own Steam copy "
                                             "of Sonic Adventure 2 and the SA2V mod pack zip.")
    ap.add_argument("steam_folder", nargs="?", help='your "Sonic Adventure 2" Steam game folder (asked for if not found)')
    ap.add_argument("--pack", help="mod pack zip (default: newest SA2V-ModPack*.zip beside this program)")
    ap.add_argument("--out", help='folder to create the sa2v folder in (default: "%s" beside this program)' % OUT_NAME)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--first-install", action="store_true", help="answer Y to the 100%% save question (no prompt)")
    g.add_argument("--update", action="store_true", help="answer N to the save question: keep your save (no prompt)")
    ap.add_argument("--yes", action="store_true", help="use the Steam folder that was found without asking")
    ap.add_argument("--ffmpeg", help="ffmpeg program to use for the cutscene movies")
    ap.add_argument("--french", action="store_true", help="use French text when creating a new UserConfig.cfg")
    ap.add_argument("--no-movies", action="store_true", help="skip the optional ffmpeg movie conversion")
    ap.add_argument("--no-pause", action="store_true", help="do not wait for Enter at the end")
    ap.add_argument("-v", "--verbose", action="store_true", help="print every file as it is made")
    ap.add_argument("--version", action="version", version="SA2V Builder %s (Python)" % VERSION)
    o = ap.parse_args()
    VERBOSE = o.verbose or bool(os.environ.get("SA2V_VERBOSE"))
    end = (lambda: None) if o.no_pause else pause
    print("SA2V Builder %s: makes the PS Vita data folder from YOUR Steam copy of Sonic Adventure 2." % VERSION)
    print("Nothing is uploaded and your Steam folder is only read, never changed.")
    print()
    hd = here()
    try:
        sa2 = o.steam_folder if o.steam_folder and is_sa2(o.steam_folder) else ""
        if not sa2:
            sa2 = find_sa2()
            if sa2:
                print("Found your game at:\n  " + sa2)
                if not o.yes and ask("Use this folder? [Y/n] ").lower().startswith("n"):
                    sa2 = ""
        while not sa2:
            p = ask('Drag your "Sonic Adventure 2" game folder into this window (or paste its path), then press Enter:\n> ')
            if not p:
                continue
            p = os.path.expanduser(p)
            if is_sa2(p):
                sa2 = p
            else:
                print("That folder has no sonic2app.exe and resource/gd_PC. In Steam: right-click the game > Manage > "
                      "Browse local files to find it.")
        pack = o.pack or find_pack(hd)
        if not pack:
            print("\nThe mod pack (SA2V-ModPack-....zip) must sit in the same folder as this program:\n  " + hd)
            end()
            return 1
        outdir = os.path.join(o.out or os.path.join(hd, OUT_NAME), "sa2v")
        fresh = not os.path.exists(os.path.join(outdir, "pack_version.txt"))
        if o.first_install or o.update:
            first = o.first_install
        else:
            a = ask("\nFirst install on this Vita? Y writes the default UserConfig.cfg. "
                    "N = update, your save is kept. " + ("[Y/n] " if fresh else "[y/N] ")).lower()
            first = True if a.startswith("y") else (fresh and not a.startswith("n"))
        print()
        convert(sa2, pack, outdir, first, o.ffmpeg, o.no_movies, french=o.french)
    except EOFError:
        print("\nSTOPPED: no answer (input closed).")
        return 1
    except KeyboardInterrupt:
        print("\nSTOPPED: interrupted. Run it again to continue (finished files are kept).")
        return 1
    except (Stop, OSError) as ex:
        print("\nSTOPPED: %s" % ex)
        end()
        return 1
    print("\nDONE. Your Vita files are in:\n  " + outdir)
    print('Next: copy that "sa2v" folder to ux0:data/ on your Vita (VitaShell USB or FTP), so you get ux0:data/sa2v/.')
    print("Then install the VPK with VitaShell. Full steps are in the Discord #setup post.")
    end()
    return 0


if __name__ == "__main__":
    sys.exit(main())
