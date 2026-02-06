from __future__ import annotations
import subprocess
from typing import Iterator, List


def follow_journal(journalctl_args: List[str]) -> Iterator[str]:
    """
    Follow systemd journal like `journalctl -f`.
    Yields each new line as it arrives.
    """
    cmd = ["journalctl", *journalctl_args]

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,  # line-buffered
        universal_newlines=True,
    )

    assert proc.stdout is not None
    for line in proc.stdout:
        yield line.rstrip("\n")
