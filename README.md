# Module 2 — Static Analysis (Windows)

## Structure

```
variables.yml                       required by the platform's Sandbox Definition — {variables: {type: text}}
topology.yml                        analysis (Windows, tools + Defender off) + victim (Windows, sample files only)
provisioning/
  playbook.yml                      one playbook for both hosts; tasks tagged [2.x] belong to that lesson
  requirements.yml                  role: ansible-role-user-access-windows; collections: ansible.windows, community.windows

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

## Changes made after comparing against a confirmed-working repo on this platform

`github.com/Panagiotis-INS/CADMUS-MARE07-PurpleTeam` (Module 4 of this same course, different
author) is known to register and deploy successfully on this platform. Diffing against it
surfaced several real gaps, now fixed:

- **Added `variables.yml`** at the repo root — the working reference repo has one
  (`variables: {type: text}`); ours had none at all. Unconfirmed whether this was the actual
  cause of the "Definition with these parameters already exists" error, but it's a genuine
  structural gap between a working repo and this one, so it's fixed regardless.
- **Fixed `mgmt_user`** in `topology.yml`: was guessed as `Administrator` (flagged at the time as
  an unverified assumption); the reference repo proves the real convention on this platform is
  `mgmt_user: windows`.
- **Account creation now goes through the `ansible-role-user-access-windows` role**
  (github.com/andpara/ansible-role-user-access-windows), the same role the reference repo uses,
  instead of hand-rolled `ansible.windows.win_user` tasks.
- **Dropped Chocolatey entirely.** The reference repo never bootstraps it — every Windows tool is
  installed via `win_get_url` + `win_unzip`/`win_package` directly. We matched that: 7-Zip and
  Python 3 are now installed from their official installers, Notepad++ switched to its portable
  zip, Sysinternals Suite and UPX are now fetched directly from Microsoft/GitHub instead of via
  Chocolatey packages. **HxD was dropped** rather than replaced — nothing in any lesson actually
  references it by name, and Chocolatey was its only source.
- **Added `wait_for_connection` pre_tasks** to both plays (matching the reference exactly:
  `delay: 0, sleep: 10, timeout: 900`) — without this, tasks could start running before the WinRM
  listener on a freshly-created VM is actually up.
- **`gather_facts: false`** set explicitly on both plays, matching the reference's Windows-host
  convention.
- **Defender disabling is now more thorough**, matching the reference's fuller approach:
  `Add-MpPreference` exclusion paths as a backup, registry keys under
  `...\Windows Defender\Real-Time Protection\` (not just the top-level `DisableAntiSpyware` key),
  and a verification task that reports `Get-MpComputerStatus` back so a failed disable is visible
  in the playbook run output instead of silent.
- **Added a `win_path` task** for Sysinternals and UPX — both are called bare (`strings`, `upx`)
  in the lab `Solution.md` files, and Chocolatey had been implicitly putting them on PATH; now
  that installation is direct-unzip, PATH has to be set explicitly or those commands would fail to
  resolve.

None of this is confirmed to fix the exact registration error — that error's wording still points
at a platform-side duplicate-definition conflict, which needs checking in the Sandbox Agenda UI
itself (does a Sandbox Definition for this URL already exist from an earlier attempt?). But all of
the above are real, concrete correctness gaps regardless, found by diffing against a repo that is
known to work on this same platform.

## Re-verifying tool download URLs

The direct-download tool URLs baked into `provisioning/playbook.yml` (PEStudio, Detect It Easy,
FLOSS, exiftool, NTCore Explorer Suite, 7-Zip, Python 3, Notepad++, Sysinternals Suite, UPX,
CyberChef) were each checked live — HTTP status, actual content type, and internal archive paths
— most recently on 2026-12-22. If a deploy fails on a download/extract task later, that tool's
upstream URL or internal archive layout is the first thing to re-check by hand; these are external
sites outside this course's control and can change independently of anything here.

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

- The silent-install switches for the NTCore Explorer Suite, 7-Zip, and Python 3 installers are
  each product's documented convention, not confirmed against these exact files, from a
  non-Windows authoring environment. The Python installer in particular has no `product_id` set
  on its `win_package` task (no stable short registry DisplayName to match against), so a re-run
  of the playbook will invoke it again rather than detecting it's already installed — harmless
  (the installer no-ops/repairs), just not perfectly idempotent.
- Windows Defender Tamper Protection cannot be disabled remotely by this playbook on current
  Windows builds — if Defender is still interfering after provisioning, that has to be baked into
  the base_box image itself, not fixed here.
- The custom `.exe` samples in 2.3/2.5/2.6 were never actually executed on Windows (no Windows
  environment was available while authoring this) — their PE structure, embedded strings, and
  UPX-pack/unpack behavior were all verified directly, and the core encryption logic they share
  was verified by running it natively, but the Windows-specific plumbing around `main()` (argument
  handling, file I/O calls) has not been confirmed by actually running the compiled `.exe` on
  Windows. Worth a quick smoke test on first real deploy.
- `ansible-role-user-access-windows`'s exact variable names (`user_access_username`,
  `user_access_password`, `user_access_rdp`, `user_access_admin`) were copied from how the
  reference repo invokes it, not confirmed by reading that role's own source — if the role's
  actual variable names differ, this will fail loudly (undefined variable / role default used
  instead) rather than silently misconfiguring the account.

## What's verified, not guessed

Every hash, marker string, recovered key, and flag referenced across all six of this module's
`Questions_Answers.md`/`Solution.md`/`check_flag_*.py` files was generated and checked directly
against the actual shipped files — never recalled from memory or typed by hand into two places
and trusted to match. Each lesson's `tools/verify_*.py` re-derives everything from scratch; run
the relevant one after touching anything in that lesson's `assets/`.
