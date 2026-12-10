# Module 2.5 Lab — XOR Ransomware (Static Only)
## Questions & Answer Key

Archive in `Desktop\2.5\` on the Victim VM: `samples.7z`, password `infected`. Contains
`locker_demo.exe` and `locked_report.bin`. **Do not run `locker_demo.exe`.**

---

**F1 — Completion flag**

> Recover the key and decrypt `locked_report.bin`, then run
> `C:\Tools\check_flag_2.5.py "<key>" "<plaintext>"` on the Analysis VM (either order). What
> flag does it print?

- **Expected answer:** `FLAG{1c3e8993_c684abb1}`
- **Format:** Exactly as printed

---

**F2 — The key**

> What is the recovered key?

- **Expected answer:** `M2L5-K3Y2026`
- **Format:** Exact string, case-sensitive

---

**F3 — The recovered file content**

> What is the decrypted content of `locked_report.bin`?

- **Expected answer:** `STATIC KEY RECOVERY CONFIRMED`
- **Format:** Exact string, case-sensitive

---

**F4 — Static key vs. machine-derived key**

> This sample's key is embedded directly in the file. What would change about this lesson's
> approach if the key were instead computed at runtime from something machine-specific (a volume
> serial number, for example)?

- **Expected answer:** Open / discussion-graded. Expected shape: a machine-derived key can't be
  recovered by reading the file's static contents, because the key itself isn't stored anywhere
  in the file — only the formula for computing it is. Recovering it would require either running
  the sample under controlled observation (dynamic analysis) to capture the key at the moment
  it's computed, or independently reproducing the exact derivation formula and feeding it the
  same machine-specific input. This is exactly what Module 3 covers.
- **Format:** Short written answer, not a single-token flag.

---

**F5 — Why not just run it in a disposable VM to see the key?**

> You could, in principle, run `locker_demo.exe` and observe its behavior directly. Why does this
> lesson deliberately avoid that, even on a disposable VM?

- **Expected answer:** Open / discussion-graded. Expected shape: this lesson is specifically
  practicing the case where you *can't* safely run the sample (already-isolated machine, no safe
  detonation environment available, or the whole point of the exercise is building the static-only
  skill) — and because the static method here is actually fully sufficient on its own, running it
  adds risk for zero additional information gained.
- **Format:** Short written answer, not a single-token flag.
