# Module 2.5 Lab — Solution Walkthrough

## Step 1 — Extract the archive (don't run anything)

`Desktop\2.5\samples.7z`, password `infected`. Two files: `locker_demo.exe` and
`locked_report.bin`. Leave the `.exe` alone — everything from here is done without running it.

## Step 2 — Find the embedded key string

```
strings locker_demo.exe | findstr /i "=="
```

(Base64 strings with padding are easy to spot this way — looking for the `=`/`==` padding
characters that often appear at the end of a Base64 blob.)

```
TTJMNS1LM1kyMDI2
```

## Step 3 — Decode it

CyberChef: **From Base64** on `TTJMNS1LM1kyMDI2`.

Or in Python:

```python
import base64
key = base64.b64decode("TTJMNS1LM1kyMDI2")
print(key)   # b'M2L5-K3Y2026'
```

**F2:** `M2L5-K3Y2026`

## Step 4 — Decrypt `locked_report.bin` with the recovered key

`locked_report.bin` is 29 bytes of raw repeating-key-XOR ciphertext (no Base64 layer this time —
this one's the file the locker would have written directly to disk).

```python
key = b"M2L5-K3Y2026"
ciphertext = open("locked_report.bin", "rb").read()
plaintext = bytes(b ^ key[i % len(key)] for i, b in enumerate(ciphertext))
print(plaintext)   # b'STATIC KEY RECOVERY CONFIRMED'
```

**F3:** `STATIC KEY RECOVERY CONFIRMED`

## Step 5 — Get the flag

```
python C:\Tools\check_flag_2.5.py "M2L5-K3Y2026" "STATIC KEY RECOVERY CONFIRMED"
```

```
FLAG{1c3e8993_c684abb1}
```

**F1:** `FLAG{1c3e8993_c684abb1}`

## F4 — If the key were machine-derived instead

A machine-derived key (computed at runtime from, say, the volume serial number) is never written
into the file as a constant — only the *code that computes it* is in the file. Reading the file
statically shows you the formula, not the answer: you'd see something like "take the volume
serial number, combine it with this constant, that's the key" in the disassembly, but you still
need an actual value for "this machine's volume serial number" to get anything useful out of
that formula. Two ways forward from there: run the sample under controlled observation (a
debugger or a monitored sandbox) and capture the key the moment it's computed in memory — which
is dynamic analysis, not static — or reproduce the exact derivation yourself against the real
target machine's actual volume serial number, without ever running the original sample. Module 3
covers exactly this scenario with this same ransomware idea.

## F5 — Why not just run it

This lesson is deliberately practicing the discipline of extracting everything needed without
execution, because that's a real situation you'll be in: sometimes the infected machine is the
only copy, already offline or too important to risk; sometimes you simply don't have a safe
detonation environment available yet. Here, the static method is also fully sufficient — every
answer above came from the file alone — so running it would add real risk (a real file-encryption
routine, deliberately, however small the blast radius) for exactly zero additional information.
The right call is whichever approach gets you the answer with the least risk, and here that's
static, full stop.
