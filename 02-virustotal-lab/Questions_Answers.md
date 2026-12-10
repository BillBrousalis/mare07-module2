# Module 2.2 Lab — VirusTotal
## Questions & Answer Key

Archive in `Desktop\2.2\` on the Victim VM: `samples.7z`, password `infected`. Contains two files.

A note on how this answer key is built: F1 and F2/F3 have a fixed, verifiable expected value
(the flag, and a hash you can recompute yourself). F4–F8 depend on VirusTotal's live report,
which changes over time (vendors update detections, add/drop engines) — those are graded on
whether the student's *reasoning* matches the expected shape of the finding, not on an exact
string match against a report snapshot.

---

**F1 — Completion flag**

> Extract the archive, compute the SHA-256 of both files, then run
> `C:\Tools\check_flag_2.2.py <hash1> <hash2>` on the Analysis VM (either order). What flag does it
> print?

- **Expected answer:** `FLAG{275a021b_8f63a763}`
- **Format:** Exactly as printed

---

**F2 — Hash of the test file**

> What is the SHA-256 of the first extracted file?

- **Expected answer:** `275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f`
- **Format:** Lowercase hex, exact match
- **Hint:** `certutil -hashfile <file> SHA256` or `Get-FileHash <file> -Algorithm SHA256`

---

**F3 — Hash of the admin tool**

> What is the SHA-256 of the second extracted file?

- **Expected answer:** `8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd`
- **Format:** Lowercase hex, exact match

---

**F4 — What VirusTotal actually detects in the test file**

> Look up F2's hash on VirusTotal. Nearly every engine flags it. What single word, present in
> almost every vendor's assigned name for this file, tells you this isn't a real malware
> detection?

- **Expected answer:** `eicar` (case-insensitive)
- **Format:** One word
- **Grading note:** Accept any answer correctly identifying that vendor names reference "EICAR" —
  exact vendor-name strings will vary and are not the point.

---

**F5 — Is the test file actually dangerous?**

> Can F2's file cause any damage if it is opened or executed, regardless of how many vendors flag
> it?

- **Expected answer:** `no`
- **Format:** `yes` or `no`, lowercase

---

**F6 — What category most vendors use for the admin tool**

> Look up F3's hash. Compare the category/verdict most flagging vendors assign to it against what
> you saw for F2. What kind of category shows up here that did *not* show up for the test file?

- **Expected answer:** A dual-use/non-malware category label — accept any of: `pua`, `riskware`,
  `risktool`, `hacktool`, `not-a-virus`, or an equivalent description in the student's own words
  (e.g. "flagged as a potentially unwanted/dual-use tool, not as a malware family").
- **Format:** Open — graded on recognizing the *category type*, not an exact vendor string.

---

**F7 — Who actually signed the admin tool**

> Check the Details tab's signature information for F3. Who is the file attributed to?

- **Expected answer:** `Microsoft Corporation`
- **Format:** Exact company name as shown in the signer field

---

**F8 — Detection count vs. actual danger**

> F3 is flagged by at least as many vendors as some real malware families you'll see later in
> this course. Does that make it more dangerous than F2's test file?

- **Expected answer:** `no`
- **Format:** `yes` or `no`, lowercase
- **Grading note:** The reasoning matters more than the one-word answer — the student should be
  able to explain *why* (detection count reflects dual-use flagging policy, not actual payload
  capability; F2 has zero capability and still gets flagged by nearly everyone).

---

**F9 — Pivoting past the single file**

> Using VirusTotal's Relations tab (or an imphash search) for F3, do you find other files sharing
> this file's import table fingerprint? What does that tell you about using imphash as a pivot,
> independent of whether anything related turns out to be malicious?

- **Expected answer:** Open / discussion-graded. The point being assessed is whether the student
  understands *why* imphash pivoting is useful (finding a build/toolchain cluster) — not a
  specific count of related files, which will vary by the time this is run.
- **Format:** Short written answer, not a single-token flag.
