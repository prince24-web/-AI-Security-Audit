import json
from pathlib import Path


def read_json(path: str | Path) -> dict:
    p = Path(path)
    if not p.exists():
        return {}
    text = p.read_text().strip()
    if not text:
        return {}
    return json.loads(text)


def write_json(path: str | Path, data: dict) -> None:
    Path(path).write_text(json.dumps(data, indent=2))


def ensure_dir(path: str | Path) -> None:
    Path(path).mkdir(parents=True, exist_ok=True)


def file_exists(target_dir: str | Path, filename: str) -> bool:
    return (Path(target_dir) / filename).exists()
