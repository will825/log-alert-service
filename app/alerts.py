from __future__ import annotations
import json
import time
from pathlib import Path
from typing import Any


def write_alert(path: str, alert: dict[str, Any]) -> None:
    """Append an alert as JSON Lines to the output file."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    alert = dict(alert)
    alert.setdefault("ts", int(time.time()))

    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(alert, ensure_ascii=False) + "\n")
