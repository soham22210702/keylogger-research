# AV Evasion Research Notes — Windows Defender Testing

**Environment:** Isolated Windows 10 VM (no network, snapshots enabled)  
**Tool tested:** keylogger.py  
**AV tested against:** Windows Defender (Real-time Protection enabled)

---

## Test Methodology

All tests conducted in an isolated virtual machine with no internet access.
Snapshots taken before each test to allow clean revert.

---

## Findings

### Test 1 — Raw Python Script (.py)
- **Result:** ✅ Not detected by Defender
- **Reason:** Python scripts are not natively executed; Defender focuses on compiled PE files and known malicious byte patterns. A plain `.py` file triggers no static signature match.

### Test 2 — Compiled Executable (PyInstaller)
- **Result:** ⚠️ Flagged as suspicious on some builds
- **Reason:** PyInstaller bundles a Python interpreter + script into a PE binary. Defender's heuristic engine flags bundled executables with keyboard hook APIs (`SetWindowsHookEx`) as potentially unwanted.
- **Observation:** Using `pynput` (which calls OS-level keyboard APIs) rather than raw Win32 `SetWindowsHookEx` reduces the heuristic score.

### Test 3 — Obfuscated Script (base64 encoded payload)
- **Result:** ⚠️ Defender's Script Scanning caught the `exec(base64.b64decode(...))` pattern
- **Reason:** Microsoft added detection for common base64-exec obfuscation patterns around 2022. Simple encoding is no longer sufficient evasion.

### Test 4 — pynput with delayed start (10s sleep before hook)
- **Result:** ✅ Not detected
- **Observation:** Delayed execution avoids sandbox analysis windows (most sandboxes run samples for 30–60s max, but Defender's static scan still passes).

---

## Key Takeaways

| Technique                     | Defender Detection | Notes                                      |
|-------------------------------|--------------------|--------------------------------------------|
| Raw .py script                | Not detected       | No PE = no signature match                 |
| PyInstaller compiled binary   | Heuristic flag     | Keyboard hook APIs trigger suspicion       |
| Base64 obfuscation            | Detected           | Common pattern now in Defender signatures  |
| pynput + sleep delay          | Not detected       | Low-level API use + delay bypasses scan    |

---

## Defensive Implications

Understanding these evasion paths helps defenders:
- **EDR rules**: Flag processes calling low-level keyboard hook APIs unexpectedly
- **Script scanning**: Monitor Python interpreter spawning unusual child processes
- **Behavioural analysis**: Detect processes writing to hidden files while reading keyboard events simultaneously

---

## References

- [MITRE ATT&CK T1056.001 — Keylogging](https://attack.mitre.org/techniques/T1056/001/)
- [Microsoft Defender AV detection model](https://learn.microsoft.com/en-us/microsoft-365/security/defender-endpoint/)
- pynput documentation: https://pynput.readthedocs.io

---

*Research conducted in a controlled lab environment for educational purposes only.*
