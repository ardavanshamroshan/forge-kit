from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULES_DIR = ROOT / "modules"
REGISTRY_PATH = MODULES_DIR / "_registry.json"
STUBS_DIR = Path(__file__).resolve().parent / "stubs"
DATABASE_DIR = ROOT / "database"
