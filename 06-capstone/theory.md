# Module 2.6 — Capstone

No new theory in this lesson. One file, `incident_sample.exe`, built to require every static
technique from this module in sequence:

1. **Recognize and reverse packing** (2.1 / 2.3) — the file is UPX-packed; nothing useful is
   visible until you unpack it.
2. **Find and decode embedded Base64 data** (2.4) — once unpacked, there are two Base64 strings
   in it: a short one and a longer one.
3. **Recover a key and decrypt a payload with it** (2.5) — the short string is a key; the long
   one is repeating-key-XOR ciphertext, Base64'd on top. Decode both, then XOR them together.

There's also one deliberate step that *isn't* graded by the flag checker, tying back to 2.2: hash
this file and look it up on VirusTotal. Nobody has ever submitted this exact binary before, so
expect a detection ratio of 0 (or close to it). That result is worth sitting with for a moment —
every other signal from this file (it's packed, and once unpacked it contains encoded data it's
clearly trying to keep out of casual view) says "deliberately obfuscating something," and a VT
report of "nothing flagged" doesn't override any of that. Zero detections on a file nobody has
ever seen before means exactly "zero vendors have formed an opinion yet" — not "this file is
safe." That's the inverse of 2.2's EICAR lesson (where *every* vendor flagging something harmless
didn't mean "dangerous"), and it's worth having both directions of that mistake in hand before you
move on to Module 3.

Do not run `incident_sample.exe`.
