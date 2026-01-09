import json
from pathlib import Path
from typing import Dict


def read_state(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def write_state(path: Path, manifest: Dict[str, str]) -> None:
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
