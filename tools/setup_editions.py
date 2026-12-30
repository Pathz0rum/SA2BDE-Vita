from pathlib import Path
import sys, subprocess, shutil, os

root = Path(__file__).resolve().parent.parent
if sys.version_info[:2] != (3, 12):
    sys.exit("Install Python 3.12 first.")
for tool in ("node", "npm", "ffmpeg"):
    if not shutil.which(tool):
        sys.exit("Missing " + tool)
env = root / ".builder-env"
py = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(*args):
    subprocess.run(args, cwd=root, check=True)


if not py.exists():
    run(sys.executable, "-m", "venv", env)
run(py, "-m", "pip", "install", "-r", "tools/requirements-editions.txt")
run(shutil.which("npm"), "ci", "--prefix", "tools/french_ui", "--no-fund", "--no-audit")
run(py, "tools/editions.py", *sys.argv[1:])
