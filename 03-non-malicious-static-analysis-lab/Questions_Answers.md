# Module 2.3 Lab — Non-Malicious Static Analysis
## Questions & Answer Key

Archive in `Desktop\2.3\` on the Victim VM: `samples.7z`, password `infected`. Contains three
files: `license_tool.exe`, `module_loader.exe`, `data_sync.exe`.

---

**F1 — Completion flag**

> Find the marker string embedded in each of the three files (unpack one of them first), then
> run `C:\Tools\check_flag_2.3.py <marker1> <marker2> <marker3>` on the Analysis VM (any order).
> What flag does it print?

- **Expected answer:** `FLAG{7A91F0_4D2E88_C19A7E}`
- **Format:** Exactly as printed

---

**F2 — Which file, which trait**

> Match each file to the trait it exhibits: anti-debugging, dynamic import resolution, or
> packing.

- **Expected answer:** `license_tool.exe` = anti-debugging, `module_loader.exe` = dynamic import
  resolution, `data_sync.exe` = packing
- **Format:** Three pairs, any order

---

**F3 — Which one needed unpacking first**

> Which file's marker string was not visible with plain `strings` until you did something to the
> file first? What did you do?

- **Expected answer:** `data_sync.exe`, unpacked with `upx -d`
- **Format:** Filename + the one command/action

---

**F4 — Why none of this proves malice**

> `license_tool.exe` calls `IsDebuggerPresent()`. Name one legitimate reason software would do
> this, and explain why the API call alone can't tell you whether it's legitimate or not.

- **Expected answer:** Open / discussion-graded. Expected shape: legitimate reason — licensing/
  anti-tampering/DRM protection (or similar); why it's inconclusive — the same API call is used by
  malware for anti-analysis, so the call itself is neutral and the surrounding context (what
  happens in each branch, how often it's checked, what else the program does) is what actually
  distinguishes the two cases.
- **Format:** Short written answer, not a single-token flag.

---

**F5 — Why unpacking isn't "running" the sample**

> You used `upx -d` on `data_sync.exe` without ever executing it. Why does this not break the
> "don't execute untrusted files" rule this module has been building?

- **Expected answer:** Open / discussion-graded. Expected shape: `upx -d` runs the UPX *tool*,
  which reverses its own, publicly documented compression algorithm on the file's bytes — it is
  decompressing data, not interpreting or executing the sample's own code. Nothing in the
  original sample ever gets control of execution during this step.
- **Format:** Short written answer, not a single-token flag.
