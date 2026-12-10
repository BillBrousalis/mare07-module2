# Module 2.3 — Basic Static Analysis on Non-Malicious Samples

## The Point of This Lesson

Every indicator you learned to read in 2.1 — packing, odd entropy, a short import table, an
anti-debug check — also shows up constantly in completely legitimate software. Commercial
software uses anti-debug checks to protect licensing. Plugin-based applications resolve functions
dynamically because they genuinely don't know what they'll need to call until runtime. Open-source
tools get packed with UPX purely to ship a smaller download, nothing more.

If your static-analysis workflow treats "this trait is present" as "this file is bad," you will
drown in false positives the first week on the job. This lesson is three files, each built around
exactly one of these legitimate-but-suspicious-looking traits, so you practice the actual skill:
recognizing the trait, and then reasoning about *why it's there* instead of stopping at *that it's
there*.

---

## The Three Traits, One File Each

**Anti-debugging.**
`IsDebuggerPresent()` is a real Windows API, and checking it is a completely standard (if weak)
technique — used by both malware trying to frustrate analysts *and* commercial software trying to
frustrate crackers. Seeing a call to it tells you the program wants to behave differently when
observed. It does not, by itself, tell you *why*. Context matters: a licensing/DRM-style tool
checking this once at startup and printing a message is a different story from a sample that
checks it in a tight loop throughout execution and silently alters behavior everywhere it does.

**Dynamic import resolution.**
`LoadLibraryA` + `GetProcAddress` lets a program resolve a function at runtime instead of
declaring it in the static import table. Malware uses this specifically to hide *which* dangerous
APIs it calls from a quick import-table glance. But so does an enormous amount of ordinary
software: anything that loads optional plugins, anything that needs to call an API that might not
exist on every Windows version it supports (so it checks for it at runtime instead of failing to
load at all on older systems), anything doing delay-loading for startup performance. The import
table being short is a prompt to look closer — *what* gets resolved, and under what condition —
not a verdict on its own.

**Packing.**
UPX is free, open-source, and about as mainstream as compression tools get — plenty of completely
benign software ships UPX-packed just to cut download size. A packed file tells you precisely one
thing for certain: *someone compressed this file*, for a reason you don't yet know. The entropy
and section-name signature from 2.1 get you to "this is packed" quickly; they cannot get you to
"this is malicious" at all. The next step is mechanical and doesn't require running anything:
`upx -d` reverses UPX's own compression, in place, on a copy of the file — it's the packer tool
decompressing its own output, not the sample executing.

---

## Static, Not Dynamic

None of the three files in this lesson need to be run, and you shouldn't run them even though all
three are genuinely harmless (they do nothing beyond printing a line of text if actually
executed). The point is practicing the discipline: unpacking is something you do *to* a file with
another tool, not something you need the file itself to do for you. `upx -d` operates purely on
the file on disk; nothing resembling execution happens.

---

## What You'll Actually Do

1. Extract `samples.7z` (password `infected`) in `Desktop\2.3\` on the Victim VM.
2. For each of the three files, use PEStudio/DIE to identify which of the three traits above it
   exhibits.
3. For the two that aren't packed, find the embedded marker string directly with `strings` or
   FLOSS.
4. For the packed one, unpack it first (`upx -d <file>`), then find its marker the same way.
5. Feed all three markers into `C:\Tools\check_flag_2.3.py` to get your flag.
