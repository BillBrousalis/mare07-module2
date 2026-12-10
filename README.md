# Module 2 — Static Analysis (Windows)

## Structure

```
topology.yml                        analysis (Windows, tools + Defender off) + victim (Windows, sample files only)
provisioning/
  playbook.yml                      one playbook for both hosts; tasks tagged [2.x] belong to that lesson
  requirements.yml                  collections: ansible.windows, community.windows, chocolatey.chocolatey

01-static-analysis-examples/
  theory.md                         PE format, hashing/fingerprinting, strings, entropy — no lab

02-virustotal-lab/                  how to read a VT report (detection ratio, categories, pivoting)
03-non-malicious-static-analysis-lab/   anti-debug / dynamic imports / packing on benign files
04-cryptanalysis-lab/               XOR, repeating-key XOR, crib-dragging, CyberChef + Python
05-xor-ransomware-static-lab/       recover a key + decrypt a file without ever running the sample
06-capstone/                        unpack -> decode -> decrypt, chaining 2.1/2.3-2.5 together

  (each of the five lesson folders above follows the same shape:)
  theory.md
  Questions_Answers.md              F1 is always the completion flag; F2+ are supporting questions
  Solution.md
  assets/
    samples.7z (or a plain file for 2.4)   password: infected where applicable
    check_flag.py                   deployed to the Analysis VM as C:\Tools\check_flag_2.N.py
  tools/
    verify_*.py                     instructor-only, NOT deployed — re-derives everything in
                                     assets/ from scratch, confirms it still matches check_flag.py
```

On the Victim VM, every lesson's sample(s) land in their own `Desktop\2.N\` subfolder (not all
loose on the Desktop) so five lessons' worth of files don't collide. On the Analysis VM, every
lesson's flag checker lands in `C:\Tools\` as `check_flag_2.N.py` — one script per lesson, each
self-contained.

## Re-verifying tool download URLs

The direct-download tool URLs baked into `provisioning/playbook.yml` (PEStudio, Detect It Easy,
FLOSS, exiftool, NTCore Explorer Suite, 7-Zip, Sysinternals Suite, CyberChef) were each checked
live — HTTP status, actual content type, and internal archive paths — on 2026-11-26/27, not taken
from memory. If a deploy fails on a download/extract task later, that tool's upstream URL or
internal archive layout is the first thing to re-check by hand; these are external sites outside
this course's control and can change independently of anything here. `upx` and the rest of the
Chocolatey-packaged tools were confirmed to exist as real Chocolatey package IDs the same way.

## How the lesson samples were actually built (2.3, 2.5, 2.6)

Unlike 2.2 (which uses a real EICAR test file and a real Microsoft binary), lessons 2.3, 2.5, and
2.6 needed custom Windows binaries that don't exist anywhere else. These were not hand-assembled
or guessed at the byte level — they're real C programs, cross-compiled for real with
`x86_64-w64-mingw32-gcc` (mingw-w64) into genuine PE32+ executables, UPX-packed where the lesson
needs packing, and verified with `strings`/`upx -d`/`file` exactly the way a student would. The
XOR/Base64 core logic reused by the 2.5 and 2.6 binaries was separately unit-tested natively
(compiled and run directly on the authoring machine, not just cross-compiled) against known
values before being embedded in the Windows binaries, and every shipped hash/flag in those
lessons' `Questions_Answers.md` was generated from the actual final files, not computed by hand.
Each lesson's `tools/verify_*.py` reproduces this from scratch and will catch a mismatch if any
asset is ever rebuilt.

## Known unverified items (flagged deliberately, not silently assumed)

- `topology.yml`'s `base_box.image` (`windows-11-x86_64`) is a real entry from the platform's
  actual catalog, confirmed 2026-11-26 — not a guess. `mgmt_user: Administrator` and
  `mgmt_protocol: winrm` are still an assumption, since that catalog listing only gave image name/
  build date/GUI flag/size, not credentials or transport — check both before deploying.
- The silent-install switches for the NTCore Explorer Suite and 7-Zip installers are each
  product's documented convention, not confirmed against the exact files, from a non-Windows
  authoring environment.
- Windows Defender Tamper Protection cannot be disabled remotely by this playbook on current
  Windows builds — if Defender is still interfering after provisioning, that has to be baked into
  the base_box image itself, not fixed here.
- The custom `.exe` samples in 2.3/2.5/2.6 were never actually executed on Windows (no Windows
  environment was available while authoring this) — their PE structure, embedded strings, and
  UPX-pack/unpack behavior were all verified directly, and the core encryption logic they share
  was verified by running it natively, but the Windows-specific plumbing around `main()` (argument
  handling, file I/O calls) has not been confirmed by actually running the compiled `.exe` on
  Windows. Worth a quick smoke test on first real deploy.

## What's verified, not guessed

Every hash, marker string, recovered key, and flag referenced across all six of this module's
`Questions_Answers.md`/`Solution.md`/`check_flag_*.py` files was generated and checked directly
against the actual shipped files — never recalled from memory or typed by hand into two places
and trusted to match. Each lesson's `tools/verify_*.py` re-derives everything from scratch; run
the relevant one after touching anything in that lesson's `assets/`.
