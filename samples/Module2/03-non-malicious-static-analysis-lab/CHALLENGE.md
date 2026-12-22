# Module 2.3 - Non-Malicious Static Analysis

Archive in this folder: `samples.7z`, password `infected`. Contains three files:
`license_tool.exe`, `module_loader.exe`, `data_sync.exe`.

## Rules of engagement

- Static analysis only: PEStudio, DIE, `strings`, FLOSS, `upx -d`.
- Do not run any of these three files.

## Tasks

1. Match each file to the trait it exhibits: anti-debugging, dynamic import resolution, or
   packing.
2. Which file's marker string was not visible with plain `strings` until you did something to
   the file first? What did you do?
3. `license_tool.exe` calls `IsDebuggerPresent()`. Name one legitimate reason software would do
   this, and explain why the API call alone can't tell you whether it's legitimate or not.
4. You can unpack `data_sync.exe` with `upx -d` without ever executing it. Why does this not
   break the "don't execute untrusted files" rule?

## Get your flag

Find the marker string embedded in each of the three files (unpack one of them first), then on
the **Analysis VM**:

```
python C:\Tools\check_flag_2.3.py <marker1> <marker2> <marker3>
```

(any order)
