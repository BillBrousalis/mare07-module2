# Module 2.2 Lab — Solution Walkthrough

## Step 1 — Extract the archive

On the Victim VM, double-click `samples.7z` in the `Desktop\2.2\` folder. Enter the password `infected`. Two
files come out:

- `eicar_test.txt` — a 68-byte text file
- `PsExec64.exe` — a legitimate Microsoft Sysinternals binary

## Step 2 — Hash both files

```powershell
Get-FileHash eicar_test.txt -Algorithm SHA256
Get-FileHash PsExec64.exe -Algorithm SHA256
```

or with `certutil`:

```cmd
certutil -hashfile eicar_test.txt SHA256
certutil -hashfile PsExec64.exe SHA256
```

Results:

| File | SHA-256 |
|---|---|
| `eicar_test.txt` | `275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f` |
| `PsExec64.exe` | `8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd` |

## Step 3 — Get the flag

On the **Analysis VM**:

```
python C:\Tools\check_flag_2.2.py 275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f 8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd
```

```
FLAG{275a021b_8f63a763}
```

**F1:** `FLAG{275a021b_8f63a763}`
**F2:** `275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f`
**F3:** `8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd`

## Step 4 — Look up the test file on VirusTotal

Paste F2's hash into VirusTotal's search bar (no upload needed — this hash has been submitted to
VT millions of times already). The report shows a detection ratio close to the engine count —
nearly every vendor flags it.

Open a few of the individual vendor verdicts in the Details/Detection view. They read things like
`EICAR-Test-File (not a virus)`, `Eicar-Test-Signature`, `Test.File.EICAR`. Every single one
references **EICAR** by name.

This file is the official **EICAR Standard Anti-Virus Test File** — a string every AV vendor's
engine is deliberately built to recognize, specifically so vendors, integrators, and trainees have
something safe to validate a detection pipeline against. It contains no executable logic capable
of doing anything at all; it is 68 bytes of plain text that happens to match a signature every
engine was told to watch for on purpose.

**F4:** `eicar`
**F5:** `no` — nothing in this file can execute or cause harm; the detections are intentional,
not a sign of real malicious capability.

## Step 5 — Look up the admin tool on VirusTotal

Paste F3's hash. The shape of this report is different from F2's in a way worth noticing
carefully:

- The detection count is non-trivial — but open a handful of the flagging vendors' verdicts and
  you'll see categories like `PUA`, `RiskTool`, `HackTool`, or `not-a-virus:RiskTool` rather than
  a `Trojan`/`Ransom`/`Backdoor`-style malware family name. That category is the vendor explicitly
  saying "dual-use, not malware" — this is PsExec, Microsoft's own remote-execution admin tool,
  flagged because the exact same capability (running something on a remote machine) is also
  exactly what lateral movement looks like.
- Open the **Details** tab and check the digital signature section: it's signed, and the signer
  is **Microsoft Corporation** — Sysinternals tools ship code-signed by Microsoft.
- Open the **Relations** tab (or search the file's imphash directly). You'll find other files
  sharing this import-table fingerprint — this is the imphash-clustering idea from 2.1 in
  practice: files that share a build toolchain cluster together by imphash regardless of their
  individual cryptographic hash.

**F6:** `pua` (or `risktool`/`hacktool`/`not-a-virus` — any correctly-identified dual-use category)
**F7:** `Microsoft Corporation`
**F8:** `no` — a non-trivial detection count here reflects a dual-use flagging *policy*, not an
actual payload. This file has a real, legitimate capability it was built for; F2 has none at all
and still gets flagged by nearly every vendor. Detection count alone never tells you which
situation you're in — you have to read *why* each vendor flagged it, not just *how many* did.
**F9:** Open / discussion — the expected point: imphash pivoting surfaces a cluster of files built
from the same toolchain regardless of which specific file you started from. That's useful whether
or not anything in the cluster turns out to be malicious — it's a way of finding "what else is
like this," not a verdict by itself.

## Why this lab was built this way

Both files were chosen specifically so nothing in this lab depends on a hash the student has to
trust from an instructor — every expected value above is something you generate yourself,
directly from the files in front of you, which is also the correct real-world habit. Neither file
required uploading anything new to VirusTotal: a test file that's been submitted by millions of
people before you, and a legitimate, widely-distributed Microsoft tool. The lesson generalizes
past this one lab — a detection ratio is a count of opinions, not a severity score, and the
*reason* behind a flag matters more than whether one exists at all.
