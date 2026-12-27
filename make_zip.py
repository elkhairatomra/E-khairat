"""Package the project into umrah_registration.zip (no databases, caches or secrets)."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "umrah_registration.zip"
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", ".venv", "venv", "backups"}


def included(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in SKIP_DIRS for part in relative.parts):
        return False
    name = path.name.lower()
    if ".db" in name or name.startswith(".env"):
        return False
    return path.suffix.lower() not in {".pyc", ".zip"}


def main() -> None:
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and included(p))
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path("umrah_registration") / path.relative_to(ROOT))
    print(f"{OUTPUT} ({len(files)} files)")


if __name__ == "__main__":
    main()
