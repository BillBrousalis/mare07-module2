# Module 2.4 — Introduction to Cryptanalysis

## Why This Comes Before the Ransomware Lesson

2.1 and 2.3 taught you to recognize when something in a sample is encoded rather than plain —
structured-looking "noise," a narrow character set, a string that's clearly not random garbage
but also isn't readable. This lesson is where you learn to actually break that encoding instead of
just recognizing that it's there. 2.5 and the capstone both assume you can do this.

---

## XOR, the Simplest Real Cipher

XOR (`^`) has one property that makes it both trivially easy to implement and trivially easy to
reason about: `A ^ B ^ B = A`. XOR a value with a key, then XOR the result with the same key
again, and you get the original value back. That's the entire mechanism behind every XOR-based
obfuscation you'll ever encounter — encryption and decryption are *the same operation*.

**Single-byte XOR.** Every byte of the plaintext is XOR'd with the same one byte. Breaking this
needs no cleverness: there are only 256 possible keys, so you try all of them and look for which
one produces readable output. This is "brute force," not cryptanalysis, but it's worth knowing
it's often all you need — CyberChef has a built-in "XOR Brute Force" operation that does exactly
this and shows you every candidate plaintext at once.

**Repeating-key XOR.** The key is longer than one byte and cycles: byte 0 of the plaintext is
XOR'd with key byte 0, byte 1 with key byte 1, ..., byte N with key byte `N mod keylength`. Brute
force no longer works directly (a 4-byte key is 4 billion combinations) — you need either:
  - **Kasiski-style key-length recovery**: if the plaintext has any repeated substrings, they'll
    produce repeated byte patterns in the ciphertext at distances that are multiples of the key
    length — find repeated patterns, look at the distances between them, and the key length is
    almost always a common factor of those distances.
  - **Known/probable-plaintext (crib-dragging)**: if you can guess any contiguous chunk of the
    plaintext — a known header, a common word, a file-format magic number — XOR that guess
    against the ciphertext at the same position. Where your guess is right, this recovers the
    real key bytes directly: `ciphertext ^ known_plaintext = key`. If your guessed plaintext is at
    least as long as the key, you recover every key byte in one step, with no brute force needed
    at all.

This lesson's lab uses crib-dragging, because it's the technique you'll actually use most often in
practice — you don't usually need the *general* case (no information at all about the plaintext),
you usually have at least some idea what the output should look like (English text, a known file
header, a familiar log format), and that's enough.

---

## Doing This in CyberChef

CyberChef lets you build a chain of operations ("a recipe") and see the output update live as you
edit it. The two operations you'll use this lesson:
- **From Base64** — most things you'll find encoded in a sample are Base64'd on top of whatever
  else is happening to them, purely because Base64 keeps binary data from breaking string-handling
  tooling that expects text.
- **XOR** — takes a key (which you can enter as UTF8, hex, or several other formats) and XORs
  every input byte against it, cycling if the key is shorter than the input. This is the same
  repeating-key behavior described above, just with CyberChef doing the cycling for you.

Chain them: *From Base64* → *XOR* (with your recovered key) and the output pane shows you the
plaintext directly, no scripting required.

## Doing This in Python

The same operation, if you'd rather script it:

```python
import base64

ciphertext = base64.b64decode("<the base64 string>")
key = b"<your recovered key>"
plaintext = bytes(b ^ key[i % len(key)] for i, b in enumerate(ciphertext))
print(plaintext)
```

Recovering the key from a known crib is just the same XOR applied the other direction:

```python
known_start = b"<text you're confident the plaintext starts with>"
recovered_key = bytes(c ^ p for c, p in zip(ciphertext[:len(known_start)], known_start))
```

---

## What You'll Actually Do

1. On the Victim VM, open `Desktop\2.4\transmission.txt`. It's one line: a Base64 string.
2. You're told the plaintext is English and starts with the word `STATUS` (its first four
   letters: `STAT`). That's your crib.
3. Base64-decode the file, then XOR the first four bytes of the result against `STAT` to recover
   the key.
4. Use that key to XOR-decrypt the entire message.
5. Feed the recovered key and recovered plaintext into `C:\Tools\check_flag_2.4.py` to get your
   flag.
