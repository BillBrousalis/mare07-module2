# Module 2.4 - Cryptanalysis

File in this folder: `transmission.txt` - one line, Base64-encoded.

You are told the plaintext is English and starts with `STAT` (the first four letters of its
first word).

## Tasks

1. Recover the key. What is it?
2. Recover the full plaintext. What is it?
3. The key turned out to be 4 bytes long. Would a 3-character crib (e.g. just `STA`) have been
   enough to fully recover the key on the first attempt? Why or why not?
4. If this had been single-byte XOR instead of a 4-byte repeating key, would brute force (trying
   all 256 possible keys) have been reasonable? Would it still be reasonable for the actual
   4-byte key used here?

## Tools

CyberChef is staged locally on the Analysis VM: `C:\Tools\CyberChef\CyberChef_v11.6.0.html`.
Python 3 is also installed there.

## Get your flag

On the **Analysis VM**:

```
python C:\Tools\check_flag_2.4.py "<key>" "<plaintext>"
```

(either order)
