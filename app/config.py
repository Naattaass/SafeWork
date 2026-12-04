import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = Path(os.environ.get("SAFWORK_DB", BASE_DIR / "safework.db"))
UPLOAD_DIR = Path(os.environ.get("SAFWORK_UPLOADS", BASE_DIR / "uploads"))

