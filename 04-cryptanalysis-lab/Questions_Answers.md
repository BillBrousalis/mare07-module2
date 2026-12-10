# Module 2.4 Lab — Cryptanalysis
## Questions & Answer Key

File in `Desktop\2.4\` on the Victim VM: `transmission.txt` — one line, Base64-encoded.
You are told the plaintext is English and starts with `STAT` (the first four letters of its
first word).

---

**F1 — Completion flag**

> Recover the key and the plaintext, then run
> `C:\Tools\check_flag_2.4.py "<key>" "<plaintext>"` on the Analysis VM (either order). What
> flag does it print?

- **Expected answer:** `FLAG{e13b8879_c68ebe97}`
- **Format:** Exactly as printed

---

**F2 — The key**

> What is the recovered key?

- **Expected answer:** `K7m!`
- **Format:** Exact string, case-sensitive

---

**F3 — The plaintext**

> What is the full recovered plaintext?

- **Expected answer:** `STATUS REPORT: ALL SYSTEMS NOMINAL`
- **Format:** Exact string, case-sensitive

---

**F4 — Why the crib had to be exactly 4 characters (or more)**

> The key turned out to be 4 bytes long. Would a 3-character crib (e.g. just `STA`) have been
> enough to fully recover the key on the first attempt? Why or why not?

- **Expected answer:** Open / discussion-graded. Expected shape: no — crib-dragging recovers one
  key byte per byte of crib you XOR against the ciphertext; a 3-byte crib only recovers the first
  3 of the 4 key bytes directly. (The 4th byte could then be found other ways — e.g. once you
  have 3 bytes of a 4-byte repeating key, the cipher starts leaking structure — but a crib at
  least as long as the key is what recovers the *whole* key in one direct step, which is the
  point being tested.)
- **Format:** Short written answer, not a single-token flag.

---

**F5 — Single-byte vs. repeating-key**

> If this had been single-byte XOR instead of a 4-byte repeating key, would brute force (trying
> all 256 possible keys) have been a reasonable approach? Would it still be reasonable for the
> actual 4-byte key used here?

- **Expected answer:** Open / discussion-graded. Expected shape: yes for single-byte (256
  possibilities is nothing to brute force); no for a 4-byte key (256^4 ≈ 4.3 billion
  combinations) — which is exactly why this lesson taught crib-dragging instead of brute force.
- **Format:** Short written answer, not a single-token flag.
