# Module 2.6 - Capstone

Archive in this folder: `samples.7z`, password `infected`. Contains `incident_sample.exe`.

## Rules of engagement

- **Do not run `incident_sample.exe`.**

## Tasks

1. Unpack the file (`upx -d`). What, specifically, did plain `strings` fail to show you before
   unpacking that `upx -d` revealed?
2. Find and decode both embedded Base64 strings. What is the recovered key?
3. Combine the key with the decoded ciphertext (repeating-key XOR). What is the final decoded
   message?
4. (Ungraded, discussion) Hash `incident_sample.exe` and look it up on VirusTotal. What detection
   ratio do you see, and does that result tell you this file is safe? Why or why not?

## Get your flag

On the **Analysis VM**:

```
python C:\Tools\check_flag_2.6.py "<key>" "<plaintext>"
```

(either order)
