# Module 2.5 — Basic Static Analysis: XOR Ransomware

## What's Different About This Lesson

Everything up to now has been about reading a sample. This one gives you a file that, if it were
actually run, would overwrite the contents of whatever file you pointed it at — a minimal,
functioning ransomware-style file-locker. **You will not run it.** The entire exercise is
recovering what it would do, and what key it would use, from the file sitting on disk, and then
performing the decryption yourself, offline, with a tool you control.

This matters for a reason beyond safety: in practice, you often don't get a choice. The actual
infected machine might already be offline, or isolated, or you may only have the sample and never
the chance to safely detonate it. Being able to say "here's the key, here's how I know, here's
the recovered file" without ever having run the malware is a real, frequently necessary skill —
not just a precaution for this lesson.

---

## Why the Key Is Embedded At All

A ransomware sample needs its encryption key to be *somewhere* it can reach at the moment it
runs. There are, broadly, two approaches:

- **Static key**: the key is baked directly into the binary at build time. Simple to implement,
  completely recoverable by anyone who can statically inspect the file — which is exactly this
  lesson.
- **Derived/machine-bound key**: the key is computed at runtime from something specific to the
  machine it's running on (a volume serial number, a hardware ID, a value fetched from a C2
  server). This is what you'll see in Module 3's version of this same idea — a key that *cannot*
  be recovered by reading the file alone, because the file doesn't contain it; it only contains
  the *method* for deriving it, and the inputs to that method don't exist until the program
  actually runs on a specific machine.

Real-world ransomware families have used both approaches, and some of history's worst-engineered
examples (decryptable ransomware that security researchers cracked within days) used the static
approach you're about to practice defeating. The lesson's title says "basic" for a reason — this
is the easy version precisely so the contrast with Module 3's harder version lands clearly.

---

## Where to Look

The same skills from 2.1 and 2.4 apply directly: this binary's key isn't stored as a plain
ASCII string (that would be too easy to grep for even by accident) — it's Base64-encoded, the
same encoding layer you learned to recognize and strip in 2.4. `strings` or FLOSS on the
un-executed binary will surface it; decoding it is the exact same "From Base64" step from 2.4's
CyberChef recipe or the exact same Python one-liner.

Once you have the raw key bytes, the file it would have encrypted (shipped separately, already
"locked") decrypts with the exact same repeating-key XOR operation from 2.4 — because that's
genuinely what this sample's encryption *is*. Nothing new to learn here beyond recognizing it.

---

## What You'll Actually Do

1. Extract `samples.7z` (password `infected`) in `Desktop\2.5\` on the Victim VM. You get
   `locker_demo.exe` and `locked_report.bin` — do not run the `.exe`.
2. Find the Base64 string embedded in `locker_demo.exe` with `strings` or FLOSS.
3. Decode it to get the raw key.
4. XOR-decrypt `locked_report.bin` with that key.
5. Feed the recovered key and recovered plaintext into `C:\Tools\check_flag_2.5.py` to get your
   flag.
