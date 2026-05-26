# Keylogger — Malware Behaviour & AV Evasion Research

An educational keylogger built in Python to study malware behaviour, keystroke capture mechanisms, and AV evasion techniques. Developed and tested exclusively in an **isolated lab environment** (no network connectivity, VM snapshots enabled).

> ⚠️ **Legal Disclaimer:** This tool is strictly for cybersecurity education and research. Unauthorised use against systems you do not own is illegal under the IT Act 2000 (India), CFAA (USA), and equivalent laws worldwide. The author accepts no responsibility for misuse.

---

## Research Objectives

- Understand how keyloggers hook into OS-level input APIs
- Study malware persistence and logging mechanisms
- Test and document AV evasion behaviour against Windows Defender
- Map findings to MITRE ATT&CK T1056.001 (Input Capture: Keylogging)

---

## Features

- Captures keystrokes including special keys (Enter, Backspace, Tab, etc.)
- Buffers and flushes logs to file to reduce I/O frequency
- Writes session metadata (timestamp, platform info) to log
- Auto-stops after configurable session timeout (lab safety)
- ESC key exits cleanly

---

## Project Structure

```
keylogger/
├── keylogger.py       # Main keylogger script
├── evasion_notes.md   # AV evasion test results (Windows Defender)
├── requirements.txt
└── logs/
    └── keylog.txt     # Generated at runtime
```

---

## Setup & Usage

> **Only run inside an isolated VM. Disconnect network before testing.**

```bash
# Install dependency
pip install -r requirements.txt

# Run
python keylogger.py

# Press ESC or wait for session timeout to stop
```

Log output saved to `logs/keylog.txt`.

---

## AV Evasion Testing Summary

Tested against Windows Defender in an isolated Windows 10 VM:

| Technique                   | Detection Result  |
|-----------------------------|-------------------|
| Raw .py script              | ✅ Not detected   |
| PyInstaller compiled binary | ⚠️ Heuristic flag |
| Base64 obfuscation          | ❌ Detected       |
| pynput + delayed start      | ✅ Not detected   |

Full findings in [`evasion_notes.md`](evasion_notes.md).

---

## MITRE ATT&CK Mapping

| Tactic       | Technique                             | ID           |
|--------------|---------------------------------------|--------------|
| Collection   | Input Capture: Keylogging             | T1056.001    |
| Defense Evasion | Obfuscated Files or Information    | T1027        |
| Persistence  | Boot or Logon Autostart Execution     | T1547        |

---

## Defensive Takeaways

- EDR solutions should flag processes invoking low-level keyboard hook APIs unexpectedly
- Monitor Python interpreter spawning processes that write to hidden files
- Behavioural correlation: keyboard read + file write + no UI = high suspicion signal

---

## Tech Stack

- **Python 3** + pynput
- **Test Environment:** Windows 10 VM (VirtualBox, no network)
- **AV Tested:** Windows Defender with Real-Time Protection enabled

---

## Author

**Soham Kadam** — [LinkedIn](https://www.linkedin.com/in/soham-kadam-8536a1261) | [GitHub](https://github.com/soham22210702)
