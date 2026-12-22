# Module 2.2 - VirusTotal

Archive in this folder: `samples.7z`, password `infected`. Contains two files.

## Setup

1. On the **Victim VM**, extract `samples.7z` right here. Two files come out.
2. Compute the SHA-256 of each one (`certutil -hashfile <file> SHA256` or
   `Get-FileHash <file> -Algorithm SHA256`).
3. Switch to the **Analysis VM** and look each hash up on VirusTotal (no upload needed - both
   hashes have been submitted by someone else before).

## Tasks

1. What is the SHA-256 of the first extracted file?
2. What is the SHA-256 of the second extracted file?
3. Look up the first hash. Nearly every engine flags it. What single word, present in almost
   every vendor's assigned name for this file, tells you this isn't a real malware detection?
4. Can the first file cause any damage if opened or executed, regardless of how many vendors
   flag it?
5. Look up the second hash. What category shows up in most vendors' verdicts that did *not* show
   up for the first file?
6. Check the Details tab's signature information for the second file. Who is it attributed to?
7. The second file is flagged by at least as many vendors as some real malware families you'll
   see later in this course. Does that make it more dangerous than the first file?
8. Using the Relations tab (or an imphash search) for the second file, do you find other files
   sharing its import table fingerprint? What does that tell you about imphash as a pivot?

## Get your flag

On the **Analysis VM**:

```
python C:\Tools\check_flag_2.2.py <hash1> <hash2>
```

(either order)
