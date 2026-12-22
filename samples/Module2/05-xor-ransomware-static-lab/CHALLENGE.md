# Module 2.5 - XOR Ransomware (Static Only)

Archive in this folder: `samples.7z`, password `infected`. Contains `locker_demo.exe` and
`locked_report.bin`.

## Rules of engagement

- **Do not run `locker_demo.exe`.** Everything below is recoverable from the file alone.

## Tasks

1. Find the Base64 string embedded in `locker_demo.exe` (strings/FLOSS) and decode it. What is
   the recovered key?
2. Decrypt `locked_report.bin` with that key (repeating-key XOR). What is the recovered content?
3. This sample's key is embedded directly in the file. What would change about this approach if
   the key were instead computed at runtime from something machine-specific (a volume serial
   number, for example)?
4. You could, in principle, run `locker_demo.exe` and observe its behavior directly. Why does
   this lesson deliberately avoid that, even on a disposable VM?

## Get your flag

On the **Analysis VM**:

```
python C:\Tools\check_flag_2.5.py "<key>" "<plaintext>"
```

(either order)
