import os
import sys
from pathlib import Path

APP_NAME = "GatherTheWords"
FROZEN = getattr(sys, "frozen", False)

def resource_path(name):
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
    return base / name

def data_dir():
    if not FROZEN:
        return Path(__file__).parent
    if sys.platform.startswith("win"):
        root = Path(os.environ.get("APPDATA", Path.home()))
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        root = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    path = root / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path
