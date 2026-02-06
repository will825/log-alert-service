from __future__ import annotations

import argparse
import time
from typing import Any

import yaml

from .alerts import write_alert
from .monitor import follow_journal
from .patterns import compile_patterns

import re

JOURNAL_RE = re.compile(
    r"^(?P<iso_ts>\S+)\s+(?P<host>\S+)\s+(?P<proc>[A-Za-z0-9_.-]+)\[(?P<pid>\d+)\]:\s+(?P<msg>.*)$"
)

def parse_short_iso_line(line: str) -> dict[str, Any]:
    m = JOURNAL_RE.match(line)
    if not m:
        return {"raw": line}
    d = m.groupdict()
    d["pid"] = int(d["pid"])
    return d


def load_config(path: str) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def run(config_path: str) -> None:
    cfg = load_config(config_path)

    # Journal-only MVP
    source = cfg.get("source", "journal")
    if source != "journal":
        raise SystemExit("This MVP supports source: journal only")

    journal_args = cfg.get("journalctl_args", ["-f", "-o", "short-iso", "--no-pager"])
    out_path: str = cfg.get("alerts_output", "logs/alerts.jsonl")
    patterns = compile_patterns(cfg.get("patterns", []))

    cooldown_sec = int(cfg.get("cooldown_sec", 10))
    last_sent: dict[str, int] = {}  # key -> last sent epoch seconds

    print("[log-alert] starting")
    print(f"[log-alert] source: journalctl {' '.join(journal_args)}")
    print(f"[log-alert] alerts -> {out_path}")
    print(f"[log-alert] patterns -> {len(patterns)}")
    print(f"[log-alert] cooldown_sec -> {cooldown_sec}")

    for line in follow_journal(journal_args):
        # Defensive: avoid matching any lines that mention our own service/tag
        low = line.lower()
        if "log-alert" in low or "logalert" in low:
            continue

        for p in patterns:
            if not p.regex.search(line):
                continue

            now = int(time.time())

            # Rate-limit per pattern (prevents spam during bursts)
            key = p.name
            if now - last_sent.get(key, 0) < cooldown_sec:
                continue
            last_sent[key] = now

            parsed = parse_short_iso_line(line)

            alert = {
                "ts": now,
                "pattern": p.name,
                "level": p.level,
                "source": "journal",
                **parsed,
            }

            write_alert(out_path, alert)
            print(f"[{p.level}] {p.name}: {line}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Log Alert Service (journald monitor)")
    ap.add_argument("--config", default="config.yaml", help="Path to config.yaml")
    args = ap.parse_args()
    run(args.config)


if __name__ == "__main__":
    main()

