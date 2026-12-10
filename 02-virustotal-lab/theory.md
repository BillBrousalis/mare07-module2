# Module 2.2 — VirusTotal

## What VirusTotal Actually Does

VirusTotal (VT) runs a submitted file (or a hash you already have) against ~60-70 separate
antivirus/EDR engines and threat-intel feeds, and aggregates the result into one report: a
detection ratio, each vendor's verdict and assigned name for the file, and — if the file has been
seen before — behavioral data from prior automated detonation, related files, and contacted
infrastructure.

**You do not need to upload a file to query it.** If you already have the file, you can compute
its hash locally and search VT for that hash. VT only needs the actual file uploaded if nobody has
ever submitted it before. This distinction matters operationally: uploading a file makes it
public — any other VT user (including sample-hunting threat actors) can now search for and
download it. For this lab, you will never upload a file. Both files in this lesson are either a
public-domain test string or legitimate Microsoft tooling already in VT's corpus, so a hash lookup
is enough to get a full report either way — and it establishes the right habit before you reach a
lesson with a sample you shouldn't ever upload.

---

## Reading the Report: Three Things That Actually Matter

**1. The detection ratio is not a percentage of "how bad."**
`4/71` does not mean "4% malicious." It means 4 vendors out of 71 flagged the file, using
whatever model each vendor uses — signature match, heuristic, ML classifier, or cloud reputation
lookup. Vendors disagree constantly, for reasons that have nothing to do with the sample's actual
danger: one vendor's heuristic engine is more aggressive, another hasn't updated signatures
recently, another specifically tracks dual-use tools as a policy choice regardless of intent. A
low ratio on a brand-new, legitimately dangerous sample is completely normal (most vendors haven't
seen it yet); a non-zero ratio on completely benign software is also completely normal. Read the
ratio as "how many independent opinions agree," not as a severity score.

**2. Vendor-assigned names are not standardized, and that's informative on its own.**
Fifteen different vendors can call the same file fifteen different things:
`Trojan.GenericKD.12345`, `Win32/Agent.ABC`, `HackTool:Win32/Foo`, `not-a-virus:RiskTool.Bar`. Two
patterns worth specifically recognizing:
  - **Family-name agreement across vendors** (several independently arrive at a similar family
    token, e.g. several variants of "Emotet" or "Lumma") is a much stronger signal than any single
    vendor's verdict, because it means independent detection engines converged on the same
    classification through different methods.
  - **"PUA" / "RiskTool" / "not-a-virus" categories** are a vendor telling you explicitly: *this
    isn't malware by our own definition, but it's dual-use enough that we flag it anyway* (remote
    execution tools, password recovery utilities, cracking tools). Seeing this category is a
    completely different finding than seeing `Trojan`/`Ransom`/`Backdoor` — don't collapse the two
    into "VT said it's bad."

**3. The other tabs carry real information the ratio alone doesn't.**
  - **Details** — the same static facts you learned to read in 2.1 (imports, sections, signature
    status, compile timestamp), already extracted for you.
  - **Community** — human analyst comments, sometimes including the actual family/campaign
    attribution, YARA rule matches, or a note that a detection is a known false positive.
  - **Relations** — other files sharing this file's imphash, other files that dropped or were
    dropped by it, contacted domains/IPs if it's been detonated before. This is where you pivot
    from "one file" to "this file's neighborhood" — exactly the imphash-clustering idea from 2.1,
    now as a clickable graph instead of a manual hash comparison.
  - **Behavior** — if VT has detonated the file in its own sandboxes, a dynamic-analysis summary is
    sitting right there for free. (You haven't covered dynamic analysis yet — Module 3 — but it's
    worth knowing this tab exists and why it's there.)

---

## This Lesson's Two Files

You will compute two hashes yourself from files already on the Victim VM, then look each one up.
Deliberately, neither requires you to trust a hash I hand you — you generate both from the actual
files, which is also just the correct real-world habit (never trust a hash from a report over one
you compute yourself from the file in front of you).

- **A test file.** Every antivirus vendor supports a standardized, publicly documented string
  specifically designed to trigger every engine's detection logic without containing any real
  malicious code. It exists so vendors, integrators, and trainees have something safe to test
  detection pipelines against. You'll see it get flagged by essentially every engine — and the
  lab's point is explaining *why* that's correct behavior, not a false positive, despite the file
  doing nothing harmful at all.
- **A legitimate Microsoft admin tool.** Widely used by real system administrators for exactly the
  purpose it was built for, and also widely abused by attackers for lateral movement — which is
  precisely why security vendors treat tools in this category as worth flagging even when nothing
  is wrong. You'll see a very different VT report shape than the test file: a mixed bag of
  vendors, a PUA/RiskTool-style category rather than a malware family name, and a legitimate
  publisher signature in the Details tab. The lesson here is the opposite lesson from the test
  file: a non-trivial detection ratio that still doesn't mean "this is malware."

---

## What You'll Actually Do

1. On the **Victim VM**, extract the password-protected archive in `Desktop\2.2\` (password:
   `infected` — this convention comes directly from how public malware-sample repositories package
   real samples; it's not meant to stop a determined attacker, it's meant to stop the file from
   being silently auto-scanned/touched by something before a human decides to look at it).
2. Compute the SHA-256 of each extracted file (`certutil -hashfile <file> SHA256` or PowerShell's
   `Get-FileHash`, both built in — no new tool needed for this step).
3. From the **Analysis VM** (the one with internet access), paste each hash into VirusTotal's
   search and read the report.
4. Answer the questions in `Questions_Answers.md`.
