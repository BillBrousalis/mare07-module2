# Module 2.6 — Capstone Solution Walkthrough

## Step 1 — Extract and triage

`Desktop\2.6\samples.7z`, password `infected`. One file: `incident_sample.exe`. Run it through
DIE/PEStudio first — it flags a UPX signature, same as `data_sync.exe` back in 2.3.

```
strings incident_sample.exe
```

shows nothing useful — no readable marker, no Base64-looking strings. That's expected: it's
still packed.

## Step 2 — Unpack it

```
upx -d incident_sample.exe -o incident_sample_unpacked.exe
strings incident_sample_unpacked.exe | findstr /i "=="
```

```
Q1AyNi1TRUVEMQ==
ABFiZXkcCwBkcA0Rfm9+GhZlB34OAH5zeRY=
```

Two Base64 strings, one short, one long — F4's answer.

**F4:** Both embedded Base64 strings (the key and the ciphertext) were invisible until the file
was unpacked.

## Step 3 — Decode both and combine them

```python
import base64

key = base64.b64decode("Q1AyNi1TRUVEMQ==")
blob = base64.b64decode("ABFiZXkcCwBkcA0Rfm9+GhZlB34OAH5zeRY=")

print(key)    # b'CP26-SEED1'

plaintext = bytes(b ^ key[i % len(key)] for i, b in enumerate(blob))
print(plaintext)    # b'CAPSTONE ANALYSIS COMPLETE'
```

The same decode-then-XOR sequence from 2.4 and 2.5, just with both halves (key and ciphertext)
coming from the same packed file instead of two separate shipped files.

**F2:** `CP26-SEED1`
**F3:** `CAPSTONE ANALYSIS COMPLETE`

## Step 4 — Get the flag

```
python C:\Tools\check_flag_2.6.py "CP26-SEED1" "CAPSTONE ANALYSIS COMPLETE"
```

```
FLAG{229420ec_959b0116}
```

**F1:** `FLAG{229420ec_959b0116}`

## F5 — The VirusTotal step

Hashing `incident_sample.exe` (its packed form, as shipped) and searching VirusTotal will very
likely show a detection ratio of 0, or close to it — a custom binary built for this lesson has
almost certainly never been submitted to VT by anyone before you. That result means exactly one
thing: *no vendor has formed an opinion on this specific file yet*, because none of them have
seen it. It does not mean the file is safe, and you already have independent evidence it isn't
behaving like an ordinary, unremarkable binary — it's packed, and once unpacked it contains data
that's clearly been deliberately encoded rather than just happening to look that way. A clean VT
result doesn't erase that evidence; it just means VT hasn't caught up to this particular file yet.

This is deliberately the mirror image of 2.2's EICAR exercise, where a file that was completely
harmless still got flagged by nearly every vendor. Put the two together and the lesson is
symmetric: detection count, in either direction, is not proof of anything by itself — you have to
look at *why* a result looks the way it does, every time.
