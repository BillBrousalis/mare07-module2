# Module 2.1 — Static Analysis Examples

## What Is Static Analysis?

Static analysis is the examination of a file *without executing it*. You are looking at the
binary as data: its structure, its metadata, the strings embedded in it, the functions it imports,
the way it is packaged, and whether its own claims about itself (who signed it, when it was built,
what compiler produced it) hold up under scrutiny. Nothing runs, nothing touches the filesystem or
the network, and nothing can go wrong on your analysis machine as a result of looking at it.

This is deliberately the first discipline you learn, for two reasons:

1. **It's safer.** You can triage a sample before deciding whether it's even worth the risk of
   detonating it in a sandbox.
2. **It's often enough.** A large fraction of real-world triage decisions — "is this worth
   escalating," "what family does this likely belong to," "what should I expect to see if I run
   this" — can be answered from static evidence alone.

### Where static analysis stops working

Its limit is the mirror image of its strength: a static analyst only sees what the file
*contains*, never what it *does*. Three concrete failure modes you should recognize going in,
because you'll hit real examples of each later in this module and the next:

- **Runtime-decrypted content.** If a string, a C2 address, or an entire second-stage payload is
  encrypted/XOR'd and only decoded in memory at runtime, static string-dumping shows you ciphertext,
  not the answer. You can sometimes recover the key and decode it offline (this is exactly what
  2.4 and 2.5 teach) — but sometimes the key itself is derived from something that doesn't exist
  until the program runs (a volume serial number, a timestamp, a prior network response), and no
  amount of staring at the file will produce it.
- **Packers and protectors.** A packed binary's on-disk code is not its real code — it's a
  decompression/decryption stub plus a payload that only exists in cleartext in memory, after
  execution begins. Static analysis of a packed sample tells you about the *packer*, not the
  *payload*, until you unpack it (manually, or by letting it unpack itself under controlled
  dynamic observation).
- **Environment-conditional logic.** Some behavior simply doesn't exist as code you can read —
  it exists as a *decision* the program makes based on what it finds at runtime (is a debugger
  attached, is this a VM, is the system locale one of a target list). Static analysis can show you
  *that* a check exists; it can't show you what both branches actually do without you reasoning
  through the logic yourself or watching it execute.

Static and dynamic analysis are not competing techniques; they are complementary, and recognizing
*when* static analysis has hit its ceiling — rather than forcing a conclusion from insufficient
evidence — is itself a skill you're building this module.

---

## The PE File Format

Every native Windows executable (`.exe`, `.dll`, `.sys`) is a **Portable Executable (PE)** file.
You don't need to memorize the full specification, but an intermediate analyst needs more than the
headline structure — you need to know which fields are *attacker-controlled and therefore
meaningless on their own*, versus which fields are *hard to fake* and therefore worth trusting more.

**DOS Header / MZ stub**
The first bytes of every PE file start with `MZ`. This is a legacy holdover from MS-DOS — modern
Windows ignores almost all of it except `e_lfanew`, a pointer to where the real (PE/COFF) header
starts. Tampering with this stub is cosmetic; it doesn't affect execution, but seeing it modified
or stripped is a weak signal that someone touched the file with a non-standard tool rather than a
stock compiler/linker.

**Rich Header**
Sitting between the DOS stub and the PE header (MSVC-linked binaries only) is an undocumented,
XOR-obfuscated block called the Rich Header. It records the exact versions of every linker and
compiler component (`cl.exe`, `link.exe`, individual object files) that went into the build. It's
not shown by Windows, not validated by anything, and most malware authors don't know it exists —
which makes it valuable specifically *because* it's rarely forged. A binary whose Optional Header
claims one toolchain version while its Rich Header's checksum/component list implies a completely
different build environment is a binary where *something* doesn't add up. Worked Example 2 below
walks through exactly this.

**COFF / Optional Header**
Contains the **compile timestamp**, target architecture, the **entry point** (the address
execution begins at), and the **Subsystem** (GUI vs. console vs. driver). The compile timestamp is
just a field the linker writes — nothing stops a build script from overwriting it with zero, a
random value, or a date far in the past or future. A timestamp alone proves nothing; a timestamp
that's impossible (before the compiler existed, or in the future relative to when you found the
file) is a tell, and one that's suspiciously *round* (exactly midnight UTC, exactly epoch zero) is
a tell that someone scrubbed it deliberately rather than it being an honest build artifact.

**Section Table**
A PE file's content is organized into named sections — conventionally `.text` (code), `.data`
(initialized globals), `.rdata` (read-only data, including the import table), `.rsrc` (icons,
version info, embedded resources), `.reloc` (relocation info). Compilers produce predictable,
boring section names. Hand-crafted or packed binaries often don't: single-letter names, names
copied from a packer's default template, or sections where the on-disk raw size and the in-memory
virtual size are wildly different — a small compressed section that unpacks to something much
larger at runtime is one of the strongest packing indicators available, independent of the name.

**Import Table / IAT**
The list of functions this binary expects to resolve from other DLLs at load time (`kernel32.dll`,
`advapi32.dll`, `ws2_32.dll`, etc.). This is one of the highest-signal things you can read
statically — it tells you what *capabilities* the program has access to, before you know how it
uses them. A program that imports `WinExec`, `CreateRemoteThread`, and `VirtualAllocEx` *can*
inject code into another process. Whether it *does*, and under what conditions, is a different
question — but the capability is now a fact, not a guess. A suspiciously short import table
(just `LoadLibraryA`/`GetProcAddress`) tells you the real imports are being resolved dynamically
at runtime, hidden from this exact table — which is itself informative.

**Export Table**
The inverse of the import table: functions *this* file makes available to others. Normal `.exe`
files rarely export anything. DLLs do, by design — and the export *names* matter. A DLL exporting
a single oddly generic function (`DllEntry`, `Run`, `Start`) with no other exports is a shape
you'll see constantly in loader/injector DLLs, versus a legitimate library DLL that typically
exports dozens of specifically-named API functions.

**Resource Section (`.rsrc`)**
Icons, version info (`CompanyName`, `ProductName`, `FileDescription`, `OriginalFilename`), embedded
manifests, and — relevantly for this module — sometimes entire additional files or payloads stored
as a raw resource (`RT_RCDATA`) rather than code. Version-info fields are free-text and entirely
attacker-controlled: a sample claiming `CompanyName: Microsoft Corporation` with no digital
signature to back that claim up is a mismatch worth noting, not evidence on its own.

**Debug Directory**
Often contains a leftover path to the `.pdb` (debug symbol) file from the original build machine —
something like `C:\Users\<username>\source\repos\Project1\x64\Release\Project1.pdb`. Developers
forget to strip this constantly, in both legitimate and malicious software, and it can leak a
username, a project name, or a build-tooling fingerprint that's useful for clustering samples from
the same author.

**Digital Signature (Authenticode)**
A PE can carry an embedded signature asserting who published it and that the file hasn't been
altered since signing. Three distinct states you need to tell apart, because they mean very
different things:
  - **Validly signed by a reputable, verifiable publisher** — strong (not absolute) trust signal.
  - **Signed, but by a self-issued/untrusted certificate**, or with a chain that doesn't validate —
    the *presence* of a signature means nothing if the signing certificate itself isn't trustworthy;
    this is cosmetic signing, meant to make a file *look* legitimate to a casual glance.
  - **Unsigned entirely.** Common for both plenty of legitimate internal/open-source tooling *and*
    malware — absence of a signature is weak evidence at best, not a verdict.
  A fourth case worth knowing exists even though it's outside what you can detect from the file
  alone: a **stolen but legitimately-issued certificate**, where real malware is signed with a
  genuinely valid certificate exfiltrated from a real company. That one *will* pass chain
  validation, which is exactly why a valid signature raises confidence but never substitutes for
  the rest of this checklist.

**TLS Directory**
Thread Local Storage callbacks — functions that can run *before* the normal entry point, as part
of process/thread initialization. Legitimate use is rare enough that a populated TLS callback
table is worth a second look: it's a known technique for running code early, sometimes specifically
to execute before a debugger would normally expect code to run.

**Overlay**
Data appended after the last section, outside anything the PE header formally describes.
Installers legitimately use this for embedded payloads; so do many packers and droppers, for
exactly the same reason — it's free extra storage that most naive tools don't look at by default.

---

## Hashing and Fingerprinting

A single file has more than one kind of hash, and each answers a different question:

| Hash type | What it actually identifies | Use |
|---|---|---|
| **MD5 / SHA-1 / SHA-256** | This *exact* file, byte-for-byte | Lookup on VirusTotal, exact IOC matching |
| **Imphash** | The *import table*, order-normalized and hashed | Finding other samples built from the same builder/codebase even if the file itself was recompiled and its cryptographic hash changed completely |
| **Rich Header hash / RichPV** | The *build toolchain fingerprint* | Clustering samples compiled by the same author/toolchain across unrelated campaigns |
| **ssdeep (fuzzy hash)** | Approximate byte-level *similarity* between files | Spotting near-duplicate samples (same binary, minor patch/repack) that a cryptographic hash would call completely unrelated |
| **Authentihash** | The signed portion of a file, independent of the signature itself | Verifying a signature actually matches the content it claims to cover |

A single changed byte flips a SHA-256 hash completely — by design, that's what a cryptographic
hash is for. But it does *not* change the imphash if the import table is untouched, and it barely
moves an ssdeep score if the change is small. This is why a VirusTotal hash lookup on a brand-new,
never-before-seen sample can still come back with useful context: the file itself might be new,
but its imphash or ssdeep neighborhood isn't. You'll use exactly this in the 2.2 lab.

---

## String Analysis, Properly

Running `strings` on a binary and reading the output is the obvious move — and intermediate
analysts need to know the three ways it quietly fails:

- **Encoding.** Windows binaries mix ASCII (narrow, 1 byte/char) and UTF-16LE (wide, 2 bytes/char,
  the native Windows string encoding) freely. Classic `strings` with no flags often only catches
  one encoding — always run it with both narrow (`-a`) and wide (`-el`) extraction, or use a tool
  that does both by default (PEStudio does).
- **Stack strings / split construction.** Instead of embedding `"cmd.exe"` as a literal, some
  samples build it at runtime byte-by-byte on the stack (`push 'c'; push 'm'; ...` or local char
  array assignment) specifically so it never appears as a contiguous string in the file. Plain
  `strings` sees nothing. **FLOSS** (FireEye/Mandiant's string-extraction tool) emulates just enough
  of the binary to reconstruct many of these without running the whole program — it's the tool
  you reach for the moment plain `strings` output looks suspiciously thin given the file's size.
- **Simple encoding, not encryption.** A string that's been Base64'd or XOR'd with a single byte
  still *looks* like noise to plain `strings`, but it isn't cryptographically protected — it's
  obfuscated against a lazy glance, not against actual analysis. Recognizing "this looks like
  structured noise, not random data" (repeating patterns, consistent length groupings, a
  character set that's suspiciously narrow) is the bridge straight into 2.4's cryptanalysis
  material.

---

## Entropy, With Actual Numbers

Entropy measures how close a block of data is to uniformly random, on a scale of 0 (completely
uniform/repetitive, like a section of all zero bytes) to 8 (maximal randomness for byte data).
Rough reference ranges you'll actually use when a tool hands you a number instead of a verdict:

| Content | Typical entropy |
|---|---|
| Padding / zero-filled sections | ~0.0 |
| Plain English text | ~4.0–4.5 |
| Compiled x86/x64 code (`.text`) | ~5.5–6.5 |
| Uncompressed resource data (icons, bitmaps) | ~6.0–7.0 |
| Compressed or encrypted data | ~7.5–8.0 |

A whole-file average can hide a lot — a large legitimate `.rsrc` icon section can pull a file's
*overall* entropy up without anything malicious going on. This is why the tools in this module
(PEStudio, DIE) report entropy **per section**, not just once for the whole file: a `.text` section
reading 7.9 is far more specific and far more alarming than a whole-file average of 6.9 that's
secretly being dragged up by a large, boring, embedded icon.

---

## Worked Example 1 — Packing, Built Up From Independent Signals

Consider a sample with the following static profile, built up piece by piece the way you'd
actually encounter it:

**1. Entropy and section sizing (Detect It Easy / PEStudio)**

The `.text` section reports a *raw size* of 9 KB but a *virtual size* of 340 KB, and its measured
entropy is 7.8. On its own: consistent with a packed binary, not consistent with plain compiler
output (compare against the ~5.5–6.5 reference range above).

**2. Section names (CFF Explorer / PEStudio)**

Sections are named `UPX0` and `UPX1`. UPX is an open-source packer, and it leaves its own name in
the section table in its default configuration. This single indicator *confirms* packing; the
entropy reading from step 1 was corroborating evidence pointing at the same conclusion before we
had direct proof.

**3. Import table**

Because the real code is compressed, the import table visible before unpacking is tiny — just
`LoadLibraryA` and `GetProcAddress` from `kernel32.dll`: the signature of a packed binary's stub,
which only needs those two functions to manually resolve everything else at runtime.

**4. Compile timestamp**

The COFF header timestamp reads `1970-01-01 00:00:00 UTC` — the Unix epoch, i.e. zero. A zeroed-out
field like this is a common (and lazy) technique to avoid leaking a real build date.

**5. Imphash**

A VirusTotal lookup on the imphash (not the file's own SHA-256, which is unique to this exact
sample) returns forty unrelated-looking filenames, all sharing this same tiny two-import stub —
confirming this isn't a one-off, it's a common builder output shared across many different
campaigns.

**6. Overlay**

The file on disk is 180 KB, but the last section (per the section table) ends at offset 95 KB —
85 KB of appended data outside anything the PE header describes.

### Putting it together

No individual item above is damning by itself — UPX is legitimately used by plenty of benign
software. But five independent indicators — anomalous entropy, a known-packer section signature,
a stub-sized import table, a scrubbed timestamp, and an imphash shared across many unrelated
filenames — are now all pointing the same direction. This is the point where a static analyst
stops asking "is this suspicious?" (yes, clearly) and starts asking "do I need to unpack this to
go further, or is there enough here to triage without it?"

---

## Worked Example 2 — A Signature That Doesn't Mean What It Looks Like

A second sample arrives already digitally signed, which a quick glance might treat as a green
light. Walking it the same way:

**1. Signature check**

The file *is* signed — chain validation succeeds, and the certificate's subject reads
`Example Shareware Tools LLC`, issued by a real, currently-trusted public CA, not expired, not
revoked. By itself: a mildly reassuring, but not conclusive, signal — plenty of grayware and
adware is validly signed by registered shell companies that exist for exactly this purpose.

**2. Version info vs. signer**

The embedded resource version info reports `CompanyName: Adobe Inc.` and
`ProductName: Adobe Acrobat Update Service`. This directly contradicts the actual signing identity
from step 1 (`Example Shareware Tools LLC`). A real Adobe binary is signed by Adobe's own
certificate — version-info metadata is just a text field the author typed in, and it does not have
to agree with who actually signed the file. This mismatch is a much stronger indicator than either
fact in isolation.

**3. Rich Header vs. Optional Header**

The Optional Header's linker version field reports Visual Studio 2022. The Rich Header — the
undocumented, rarely-forged linker/compiler fingerprint described earlier — decodes to component
versions consistent with Visual Studio 2010. A file legitimately built by VS2022 does not contain
a Rich Header whose every component points at tooling thirteen years older. The most likely
explanation is that this binary's visible header fields were edited or regenerated after the fact,
while the Rich Header — because almost no one knows to forge it — still reflects the real original
build environment.

### Putting it together

A validly-chained signature, on its own, would normally raise confidence. Here it's actively
*part of the deception* — a real certificate was obtained specifically to make an impostor-branded
file look legitimate to anyone who stops at "is it signed?" The version-info-vs-signer mismatch and
the Rich-Header-vs-declared-linker mismatch are both independent tells that someone constructed
this file's metadata rather than it being an honest build artifact — and neither one would be
visible if you only checked the single headline indicator ("yes, it's signed") and stopped there.

---

## Tool Walkthrough

A short transcript of what the *demo* actually does, tool by tool, against Worked Example 1's
sample (`sample1.exe`) — this is what you'll see live, not something you need to reproduce yet:

```text
# 1. Quick triage pass — PEStudio
Open sample1.exe in PEStudio.
  → "indicators" tab: flags entropy (red), imports (yellow — only 2 entries), and 
    the zeroed timestamp (yellow) automatically.
  → "strings" tab: ~30 total strings, overwhelmingly short and non-descriptive — 
    consistent with a packed stub, not a full program.

# 2. Packer identification — Detect It Easy
Open sample1.exe in DIE.
  → Signature match: "UPX 3.96 -> Markus Oberhumer, Laszlo Molnar & John Reiser"
  → Entropy tab: per-section bar graph, .text pinned near the top of the scale.

# 3. Confirming hidden strings exist — FLOSS
> floss sample1.exe --no-static-strings
  → Emulates the unpacking stub just enough to surface strings that only exist
    after the packer's decompression runs — without fully executing the sample.

# 4. Metadata — exiftool
> exiftool sample1.exe
  → File Creation Date, Machine Type, Subsystem, and PE Timestamp side by side —
    a fast way to eyeball the zeroed timestamp without opening a full GUI tool.
```

---

## Check Your Understanding

Not a graded lab — a gut-check before moving on. Answers are inverted below so you can self-check
without immediately seeing them.

1. Why is a compile timestamp of `1970-01-01 00:00:00` more suspicious than, say, a timestamp from
   three years ago?
2. A binary's import table contains only `LoadLibraryA` and `GetProcAddress`. What does that *by
   itself* tell you, and what does it *not* tell you?
3. Why does an imphash stay the same across many different cryptographic (SHA-256) hashes, and why
   is that useful?
4. A sample is validly signed by a real, trusted certificate authority. Is it safe to stop your
   static triage there? Why or why not?
5. Why do analysts check entropy *per section* instead of relying on one whole-file average?

<details>
<summary>Answers</summary>

1. A real build at the literal Unix epoch is essentially impossible — it's not just old, it's a
   value nobody's compiler would organically produce, which points to deliberate scrubbing rather
   than an honest (if old) build artifact.
2. It tells you the binary resolves its *real* imports dynamically at runtime rather than declaring
   them statically — a strong packing/obfuscation indicator. It does **not** tell you what those
   real imports are, or confirm malicious intent on its own.
3. Imphash is derived from the import table's contents and order, not the file's raw bytes — so
   recompiling, repacking, or minor patching changes the SHA-256 completely but often leaves the
   import table (and therefore the imphash) untouched. It's useful for clustering many
   cryptographically-distinct files as coming from the same builder/family.
4. No. A valid chain only proves the certificate itself is legitimate and the file matches what was
   signed — it says nothing about whether the certificate was issued to, or stolen by, someone
   acting in bad faith, or whether the file's *other* metadata (version info, Rich Header) is
   consistent with that identity.
5. A large benign resource (e.g. an icon) can pull a whole-file average entropy up without anything
   suspicious happening in the code itself; per-section reporting isolates exactly which part of
   the file is actually compressed/encrypted/random, which is the part that matters.

</details>

---

## Tools You'll Use This Module

| Tool | What it's for |
|---|---|
| **PEStudio** | All-in-one PE triage: headers, sections, imports, strings, VirusTotal hash lookup from inside the tool, built-in suspicious-indicator flagging |
| **Detect It Easy (DIE)** | Packer/compiler signature detection, per-section entropy view |
| **CFF Explorer** | Manual PE header/section inspection and editing, resource viewer, Rich Header decoding |
| **strings / FLOSS** | Extract printable strings; FLOSS additionally defeats stack-string construction and simple obfuscation that plain `strings` can't see through |
| **exiftool** | Fast metadata extraction (PE version info, embedded authorship fields, timestamps) |
| **sigcheck (Sysinternals)** | Digital signature chain validation from the command line |
| **CyberChef** | Quick manual decoding of anything you find encoded (covered properly in 2.4) |

None of these tools execute the sample. That boundary is the entire point of this lesson —
everything above was determined without the binary ever running, on an analysis VM with no risk
of the sample doing anything at all.

---

## What's Next

This lesson had no lab — it's groundwork, and deliberately the densest reading in the module so the
remaining sections can move at lab pace. Starting with **2.2 (VirusTotal)**, you'll be the one
building this chain of reasoning yourself, from a sample you haven't seen a walkthrough for.
