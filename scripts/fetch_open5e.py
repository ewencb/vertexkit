import json
import shutil
import urllib.request
from pathlib import Path

REPO = "open5e/open5e-api"
COMMIT = "50dbe59810ddfeed79b74ee8b434f57202f09ef5"
FOLDER = "data/v2/wizards-of-the-coast/srd-2024/"

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "open5e"
DEST = DATA / "srd-2024"
STAGING = DATA / ".srd-2024.partial"
COMMIT_FILE = DATA / "COMMIT"

HEADERS = {"User-Agent": "vertexkit-open5e-fetch"}


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def list_files() -> list[str]:
    url = f"https://api.github.com/repos/{REPO}/git/trees/{COMMIT}?recursive=1"
    tree = json.loads(get(url))
    if tree["truncated"]:
        raise SystemExit(
            "GitHub truncated the file list; the repository is too big to list at once"
        )
    return [
        entry["path"]
        for entry in tree["tree"]
        if entry["type"] == "blob" and entry["path"].startswith(FOLDER)
    ]


def current_commit() -> str | None:
    if DEST.is_dir() and COMMIT_FILE.is_file():
        return COMMIT_FILE.read_text(encoding="utf-8").strip()
    return None


def fetch() -> None:
    if current_commit() == COMMIT:
        print(f"{DEST.relative_to(ROOT)} is already at {COMMIT}")
        return

    paths = list_files()
    if not paths:
        raise SystemExit(f"No files under {FOLDER} at commit {COMMIT}")

    if STAGING.exists():
        shutil.rmtree(STAGING)
    for path in paths:
        target = STAGING / path.removeprefix(FOLDER)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(
            get(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{path}")
        )
        print(f"fetched {path}")

    if DEST.exists():
        shutil.rmtree(DEST)
    STAGING.rename(DEST)
    COMMIT_FILE.write_text(COMMIT + "\n", encoding="utf-8")
    print(f"Updated {DEST.relative_to(ROOT)} to {COMMIT} ({len(paths)} files)")


if __name__ == "__main__":
    fetch()
