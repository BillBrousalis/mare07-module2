# Module 2.3 Lab — Solution Walkthrough

## Step 1 — Extract the archive

`Desktop\2.3\samples.7z` on the Victim VM, password `infected`. Three files come out:
`license_tool.exe`, `module_loader.exe`, `data_sync.exe`.

## Step 2 — Triage each file in PEStudio / DIE

- **`license_tool.exe`** — Imports include `IsDebuggerPresent` from `kernel32.dll`. No packer
  signature, normal entropy, normal section names.
- **`module_loader.exe`** — Import table is short: `LoadLibraryA`, `GetProcAddress`,
  `FreeLibrary`, plus the usual CRT functions — no `MessageBoxA` or `user32.dll` function listed
  directly, even though you'll see it referenced once you look at strings. That's the tell:
  whatever it actually calls isn't in the static import table.
- **`data_sync.exe`** — DIE flags a UPX signature; PEStudio's entropy view shows the `UPX0`/`UPX1`
  sections pinned near maximum entropy. This one's packed.

**F2:** `license_tool.exe` → anti-debugging, `module_loader.exe` → dynamic import resolution,
`data_sync.exe` → packing.

## Step 3 — Pull the markers from the two unpacked files

```
strings license_tool.exe | findstr M2L3
strings module_loader.exe | findstr M2L3
```

```
M2L3-7A91F0
M2L3-4D2E88
```

## Step 4 — Unpack the third file, then pull its marker

```
upx -d data_sync.exe -o data_sync_unpacked.exe
strings data_sync_unpacked.exe | findstr M2L3
```

```
M2L3-C19A7E
```

**F3:** `data_sync.exe`, unpacked with `upx -d`.

## Step 5 — Get the flag

```
python C:\Tools\check_flag_2.3.py M2L3-7A91F0 M2L3-4D2E88 M2L3-C19A7E
```

```
FLAG{7A91F0_4D2E88_C19A7E}
```

**F1:** `FLAG{7A91F0_4D2E88_C19A7E}`

## F4 — Why the anti-debug check doesn't prove anything by itself

`IsDebuggerPresent()` is exactly as legitimate a thing for commercial/licensed software to call as
it is for malware — software vendors use it to make their license checks harder to crack by
stepping through in a debugger. The API call itself carries zero information about intent; it's
a completely neutral primitive. What would actually distinguish the two cases is everything
*around* the call: does the program only check once at a natural point (like startup, as
`license_tool.exe` does) or does it check constantly and alter behavior throughout execution?
Does the "debugger detected" branch do something proportionate (exit, print a message) or
something evasive (silently change behavior while continuing to run)? None of that is visible from
the import table alone — it's why 2.1 kept saying to weigh indicators together rather than react
to any single one.

## F5 — Why unpacking is still "static"

`upx -d` is UPX decompressing data according to its own published, deterministic compression
format — nothing different in kind from unzipping a `.zip` file. The original sample's machine
code never gets loaded into a CPU register and executed; UPX's own code (which you trust, because
it's open-source and doing exactly what its documentation says) is reading bytes and writing out
the decompressed result. The distinction that matters isn't "did a program run" — some program
always runs, even `strings` is a running program — it's "did *the sample itself* ever get handed
control of execution." It didn't.
