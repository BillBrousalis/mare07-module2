# Module 2.6 — Capstone
## Questions & Answer Key

Archive in `Desktop\2.6\` on the Victim VM: `samples.7z`, password `infected`. Contains
`incident_sample.exe`. **Do not run it.**

---

**F1 — Completion flag**

> Unpack the file, find and decode both embedded Base64 strings, combine them, then run
> `C:\Tools\check_flag_2.6.py "<key>" "<plaintext>"` on the Analysis VM (either order). What
> flag does it print?

- **Expected answer:** `FLAG{229420ec_959b0116}`
- **Format:** Exactly as printed

---

**F2 — The key**

> What is the recovered key?

- **Expected answer:** `CP26-SEED1`
- **Format:** Exact string, case-sensitive

---

**F3 — The recovered plaintext**

> What is the final decoded message?

- **Expected answer:** `CAPSTONE ANALYSIS COMPLETE`
- **Format:** Exact string, case-sensitive

---

**F4 — What unpacking was hiding**

> What, specifically, did plain `strings` on the original (still-packed) file fail to show you
> that `upx -d` revealed?

- **Expected answer:** Both Base64 strings (the key and the ciphertext blob) — neither is visible
  with `strings` until the file is unpacked.
- **Format:** Short answer

---

**F5 — The VirusTotal result (ungraded, discussion)**

> Hash `incident_sample.exe` and look it up on VirusTotal. What detection ratio do you see, and
> does that result tell you this file is safe? Why or why not?

- **Expected answer:** Open / discussion-graded, not required for the flag. Expected shape: the
  hash has likely never been submitted before, so the ratio will be 0 or near-0 — and that means
  "no vendor has an opinion on this specific file yet," not "this file is clean." Everything else
  about the file (packed, containing deliberately encoded data once unpacked) is independent
  evidence that doesn't go away just because no vendor has flagged it. This is the mirror image
  of 2.2's EICAR result, where a *high* detection ratio on a harmless file taught the same lesson
  from the other direction: detection count on its own is not a verdict.
- **Format:** Short written answer, not a single-token flag.
