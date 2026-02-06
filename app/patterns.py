from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Pattern:
    name: str
    level: str
    regex: re.Pattern


def compile_patterns(items: list[dict]) -> list[Pattern]:
    compiled: list[Pattern] = []
    for it in items:
        compiled.append(
            Pattern(
                name=str(it["name"]),
                level=str(it.get("level", "info")),
                regex=re.compile(str(it["regex"])),
            )
        )
    return compiled

