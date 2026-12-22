# Module 2 — Static Analysis (Windows)

## Structure

```
variables.yml                       required by the platform's Sandbox Definition — {variables: {type: text}}
topology.yml                        analysis (Windows, tools + Defender off) + victim (Windows, sample files only)
provisioning/
  playbook.yml                      one playbook for both hosts; tasks tagged [2.x] belong to that lesson
  requirements.yml                  role: ansible-role-user-access-windows; collections: ansible.windows, community.windows
  group_vars/all.yml                lab_name: mare07-module2

samples/Module2/                    what actually gets deployed to the Victim VM's Desktop
  02-virustotal-lab/                CHALLENGE.md + samples.7z + check_flag.py
  03-non-malicious-static-analysis-lab/   CHALLENGE.md + samples.7z + check_flag.py
  04-cryptanalysis-lab/             CHALLENGE.md + transmission.txt + check_flag.py
  05-xor-ransomware-static-lab/     CHALLENGE.md + samples.7z + check_flag.py
  06-capstone/                      CHALLENGE.md + samples.7z + check_flag.py

01-static-analysis-examples/
  theory.md                         PE format, hashing/fingerprinting, strings, entropy — no lab

02-virustotal-lab/                  how to read a VT report (detection ratio, categories, pivoting)
03-non-malicious-static-analysis-lab/   anti-debug / dynamic imports / packing on benign files
04-cryptanalysis-lab/               XOR, repeating-key XOR, crib-dragging, CyberChef + Python
05-xor-ransomware-static-lab/       recover a key + decrypt a file without ever running the sample
06-capstone/                        unpack -> decode -> decrypt, chaining 2.1/2.3-2.5 together

  (each of the five lesson folders above follows the same shape:)
  theory.md
  Questions_Answers.md              full answer key — instructor-only, NOT deployed to any VM
  Solution.md                       instructor-only, NOT deployed to any VM
  assets/                           authoring source — raw files + the built samples.7z/check_flag.py.
                                     NOT what gets deployed; samples/Module2/ (above) is a copy of
                                     just the deployable pieces, kept in sync by hand. tools/verify_*.py
                                     reads from here, not from samples/Module2/.
  tools/
    verify_*.py                     instructor-only, NOT deployed — re-derives everything in
                                     assets/ from scratch, confirms it still matches check_flag.py
```

On the Victim VM, every lesson's `CHALLENGE.md` + sample(s) land in their own `Desktop\2.N\`
subfolder (not all loose on the Desktop) so five lessons' worth of files don't collide. On the
Analysis VM, every lesson's flag checker lands in `C:\Tools\` as `check_flag_2.N.py` — one script
per lesson, each self-contained.

**`assets/` vs `samples/Module2/`, and why both exist:** mirrors the split seen in
`github.com/Panagiotis-INS/CADMUS-MARE07-PurpleTeam` between their `private/` (authoring/
instructor material) and `samples/` (what provisioning actually copies to the VM). `assets/` is
where samples were built and where `tools/verify_*.py` checks them; `samples/Module2/` is a
plain copy of only the files a student should actually receive (plus a new `CHALLENGE.md`, which
is this repo's one genuinely new piece — the lab questions themselves were never being deployed
anywhere a student would see them before this; they only existed in this repo's own
`Questions_Answers.md`, off the VM). If you edit anything in a lesson's `assets/`, re-copy the
matching file into `samples/Module2/<lesson>/` by hand — there's no build step that does this
automatically yet.

## Third pass: registration succeeded, then the Windows hosts timed out

After the second round of fixes (pure-ASCII YAML, `group_vars/all.yml`, the `samples/Module2/`
restructure — see below), the Sandbox Definition registration error stopped happening entirely —
the platform's own provisioning actually ran, successfully brought up `router`/`man`/`proxy-jump`
(all Linux), and then failed waiting ~1600s for **both** Windows hosts (`analysis`, `victim`) to
answer on WinRM (port 5986) at all — a connection timeout, not an authentication or content
error. Neither Windows VM ever became reachable within that window.

Fixed: `topology.yml`'s `base_box.image` was `windows-11-x86_64` on both hosts (chosen earlier on
"desktop role fits better than server" reasoning); switched to `windows-server-2019-x86_64` on
both, matching the confirmed-working reference repo exactly. This platform's Windows automation
has evidently been validated against the Server image specifically — the desktop one may simply
never have been exercised this way. Also bumped `victim`'s flavor from `c2_r4_d60` to `c4_r8_d60`
(matching `analysis` and the reference repo's own sizing for its one Windows host), since an
underpowered VM taking too long to finish booting/enabling WinRM is a plausible contributor to
the same class of timeout.

Not yet confirmed whether this fully resolves the timeout — it's the most concrete, evidence-backed
fix available (a working repo uses this exact image+sizing; ours didn't), but if it still times
out, the next thing to check is whether WinRM needs to be explicitly enabled by a first-boot
script baked into the base_box image itself, which would be a platform-side fix, not something
`topology.yml`/`playbook.yml` can reach.

## Second pass: more differences found against the working reference repo

After the first round of fixes (role-based account creation, dropping Chocolatey,
`wait_for_connection`, fuller Defender handling — see git history), the registration error was
still occurring. Diffing further against
`github.com/Panagiotis-INS/CADMUS-MARE07-PurpleTeam` turned up two more concrete gaps, now fixed:

- **Our YAML files were not pure ASCII; theirs are.** `file topology.yml` reported "Unicode
  text, UTF-8" on ours vs. plain "ASCII text" on the reference repo's. The cause: typographic
  em-dashes (`—`), box-drawing characters (`─`) used in comment banners, and similar Unicode
  punctuation scattered through `topology.yml`, `playbook.yml`, and `requirements.yml`. All four
  of this module's top-level YAML files (`topology.yml`, `variables.yml`,
  `provisioning/playbook.yml`, `provisioning/requirements.yml`) are now verified pure ASCII
  (`file` confirms it, and each still parses as valid YAML). Whether this specific encoding
  mismatch is what the platform's registration step actually chokes on is unconfirmed — but it's
  a real, measurable difference between a working repo and ours, so it's fixed regardless of
  whether it's the root cause.
- **Added `provisioning/group_vars/all.yml`** with `lab_name: mare07-module2`, matching the
  reference repo's own `group_vars/all.yml` (`lab_name: cadmus-mare07-purpleteam`). Their own
  `playbook.yml` never actually references `lab_name` in any task — so if this matters, it's
  being read by the *platform itself* (not Ansible) as part of registering/naming the Sandbox
  Definition, which is exactly the kind of thing that could produce a "Definition with these
  parameters already exists" collision if it's missing and the platform falls back to deriving a
  name some other way that collides with an existing registration. This is speculative — I don't
  have access to the platform to confirm it — but it's cheap to add and matches a real,
  structural difference between the two repos.
- **Restructured to add a top-level `samples/Module2/` tree**, matching the reference repo's own
  top-level `samples/` directory (which their `playbook.yml` copies wholesale to each VM's
  Desktop). This is now what `playbook.yml` actually deploys from, instead of reaching into each
  lesson's own `assets/` folder directly.

None of this is guaranteed to resolve "Definition with these parameters already exists" — that
wording still reads like a platform-side duplicate-registration conflict (same URL, or the same
derived name, already registered from an earlier attempt), which can only really be confirmed by
checking the Sandbox Agenda UI itself for an existing definition pointing at this repo. Everything
above is real, verified-correct infrastructure work either way.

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
- Whether `lab_name` in `group_vars/all.yml` or the `samples/` top-level directory actually
  matter to the platform's registration process is unconfirmed — both were added because a
  known-working repo has them and ours didn't, not because either has been proven necessary.

## What's verified, not guessed

Every hash, marker string, recovered key, and flag referenced across all six of this module's
`Questions_Answers.md`/`Solution.md`/`check_flag_*.py` files was generated and checked directly
against the actual shipped files — never recalled from memory or typed by hand into two places
and trusted to match. Each lesson's `tools/verify_*.py` re-derives everything from scratch; run
the relevant one after touching anything in that lesson's `assets/` — and remember to re-copy the
matching file into `samples/Module2/<lesson>/` afterward, since that copy isn't automatic.
