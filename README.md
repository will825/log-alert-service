# Log Alert Service (Raspberry Pi)

A lightweight log monitoring + alerting service for Linux systems.

It follows the **systemd journal** in real time (`journalctl -f`), matches events using **config-driven regex patterns**, and writes **structured alerts** to a JSON Lines file for easy downstream processing.

## Features
- Real-time journald monitoring (`journalctl -f`)
- Config-driven regex rules (`config.yaml`)
- Structured JSONL alerts (`logs/alerts.jsonl`)
- Rate limiting (`cooldown_sec`) to prevent alert spam
- Runs as a persistent `systemd` service with auto-restart

## Tech
- Python
- systemd / journald (journalctl)
- YAML config
- JSON Lines output

## Quick Start (dev)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip pyyaml

python -m app.main --config config.yaml
```
## Run as a service(systemd)
- Service file: /etc/systemd/system/log-alert.service

- sudo systemctl daemon-reload
- sudo systemctl start log-alert
- sudo systemctl enable log-alert

- sudo systemctl status log-alert --no-pager
- journalctl -u log-alert -n 50 --no-pager#

## Testing
- Write a test log line:
`logger -t logalert "TEST: pipeline working"`

- Trigger an auth failure (enter wrong password):
`su -c "ls /root"`

## Output Format
- Alerts are appended to: logs/alerts.jsonl (JSON Lines)
- Example fields:
- ts (epoch seconds)
- iso_ts (journal timestamp)
- host, proc, pid
- pattern, level
- msg (message)
## example alert

{
  "ts": 1770404805,
  "pattern": "su_auth_failure",
  "level": "warning",
  "source": "journal",
  "iso_ts": "2026-02-06T14:06:45-05:00",
  "host": "bread",
  "proc": "su",
  "pid": 5595,
  "msg": "pam_unix(su:auth): authentication failure; ..."
}

