# Module 2 — Static Analysis (Windows)

## Structure

```
topology.yml                        analysis (Windows, tools + Defender off) + victim (Windows, sample archive only)
provisioning/
  playbook.yml                      one playbook for both hosts; tasks tagged [2.x] belong to that lesson
  requirements.yml                  collections: ansible.windows, community.windows, chocolatey.chocolatey
01-static-analysis-examples/
  theory.md                         PE format, hashing/fingerprinting, strings, entropy — no lab
02-virustotal-lab/
  theory.md                         how to read a VT report (detection ratio, categories, pivoting)
  Questions_Answers.md              F1 is the completion flag; F2+ are supporting questions
  Solution.md
  assets/
    samples.7z                      password: infected — eicar_test.txt + PsExec64.exe
    check_flag.py                   deployed to the Analysis VM (C:\Tools\check_flag.py)
  tools/
    verify_samples.py               instructor-only, NOT deployed — re-hashes assets/, confirms
                                     they still match check_flag.py and the answer key
```

Lessons 2.3–2.6 (non-malicious static analysis, cryptanalysis, XOR ransomware, capstone) get their
own `0N-.../` folders the same way, adding their own `[2.x]`-tagged tasks to the same two plays
in `provisioning/playbook.yml` rather than standing up new hosts.

## Re-verifying tool download URLs

The direct-download tool URLs baked into `provisioning/playbook.yml` (PEStudio, Detect It Easy,
FLOSS, exiftool, NTCore Explorer Suite, 7-Zip, Sysinternals Suite) were each checked live — HTTP
status, actual content type, and internal archive paths — on 2026-11-26, not taken from memory.
If a deploy fails on a download/extract task later, that tool's upstream URL or internal archive
layout is the first thing to re-check by hand; these are external sites outside this course's
control and can change independently of anything here.

## Known unverified items (flagged deliberately, not silently assumed)

- `topology.yml`'s `base_box.image` value for both Windows hosts is a naming-convention guess
  extrapolated from the Linux examples elsewhere in this course — there is no confirmed Windows
  example to copy. Check it against the platform's actual base box catalog before deploying.
- The silent-install switches for the NTCore Explorer Suite and 7-Zip installers are each
  product's documented convention, not confirmed against the exact files, from a non-Windows
  authoring environment.
- Windows Defender Tamper Protection cannot be disabled remotely by this playbook on current
  Windows builds — if Defender is still interfering after provisioning, that has to be baked into
  the base_box image itself, not fixed here.

## What's verified, not guessed

Both files in `02-virustotal-lab/assets/` and every hash referenced in that lesson's
`Questions_Answers.md`/`Solution.md`/`check_flag.py` were generated and hashed directly
(`tools/verify_samples.py` re-checks this) rather than recalled from memory — run it after
touching anything in `assets/`.
