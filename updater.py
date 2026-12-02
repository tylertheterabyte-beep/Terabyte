"""Safe startup updater for Terabyte. Preserves .env and the virtual environment."""
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

OWNER = "tylertheterabyte-beep"
REPO = "Terabyte"
BRANCH = "main"
ROOT = Path(__file__).resolve().parent
MARKER = ROOT / ".terabyte_commit"
SKIP_DIRS = {".git", ".venv", "__pycache__"}
SKIP_FILES = {".env", MARKER.name}

def request(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Terabyte-Updater",
        "Accept": accept,
    })
    with urllib.request.urlopen(req, timeout=20) as response:
        return response.read()

def main():
    print("Checking GitHub for Terabyte updates...")
    try:
        commit = json.loads(request(
            f"https://api.github.com/repos/{OWNER}/{REPO}/commits/{BRANCH}"
        ).decode("utf-8"))["sha"]
        if MARKER.exists() and MARKER.read_text(encoding="utf-8").strip() == commit:
            print("Terabyte is already up to date.")
            return

        print("A Terabyte update is available. Installing it...")
        with tempfile.TemporaryDirectory(prefix="terabyte_update_") as temp:
            archive = Path(temp) / "source.zip"
            archive.write_bytes(request(
                f"https://api.github.com/repos/{OWNER}/{REPO}/zipball/{BRANCH}",
                "application/vnd.github+json"
            ))
            extract = Path(temp) / "source"
            extract.mkdir()
            with zipfile.ZipFile(archive) as zf:
                for member in zf.infolist():
                    target = (extract / member.filename).resolve()
                    if extract.resolve() not in target.parents and target != extract.resolve():
                        raise RuntimeError("Unsafe path found in update archive.")
                zf.extractall(extract)

            roots = [p for p in extract.iterdir() if p.is_dir()]
            if len(roots) != 1:
                raise RuntimeError("Unexpected GitHub archive layout.")
            source = roots[0]
            for current, dirs, files in os.walk(source):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
                relative = Path(current).relative_to(source)
                destination = ROOT / relative
                destination.mkdir(parents=True, exist_ok=True)
                for filename in files:
                    if filename in SKIP_FILES or filename.endswith(".pyc"):
                        continue
                    src = Path(current) / filename
                    dst = destination / filename
                    shutil.copy2(src, dst)

        MARKER.write_text(commit, encoding="utf-8")
        print("Terabyte update installed. Your .env key and .venv were preserved.")
    except Exception as exc:
        print(f"Update check skipped: {exc}")
        print("Starting the installed version instead.")

if __name__ == "__main__":
    main()
