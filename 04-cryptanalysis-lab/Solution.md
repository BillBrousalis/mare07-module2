# Module 2.4 Lab — Solution Walkthrough

## Step 1 — Look at the file

`Desktop\2.4\transmission.txt`:

```
GGMsdR5kTXMOZyJzHw1NYAd7TXISZDlkBmRNbwR6JG8Kew==
```

One line, Base64 alphabet only, ends in `==` padding — this is Base64-encoded binary data, not
text that happens to look odd.

## Step 2 — Decode the Base64 layer (CyberChef: "From Base64")

Paste the string into CyberChef with a single **From Base64** operation. The output pane shows
raw bytes that don't print as readable text — this is the ciphertext, still XOR'd.

In Python:

```python
import base64
ciphertext = base64.b64decode("GGMsdR5kTXMOZyJzHw1NYAd7TXISZDlkBmRNbwR6JG8Kew==")
print(ciphertext.hex())
# 18632c751e644d730e6722731f0d4d60077b4d721264396406644d6f047a246f0a7b
```

## Step 3 — Crib-drag the first 4 bytes

You're told the plaintext starts with `STAT`. XOR that against the first 4 ciphertext bytes to
recover the key:

```python
crib = b"STAT"
key = bytes(c ^ p for c, p in zip(ciphertext[:4], crib))
print(key)   # b'K7m!'
```

**F2:** `K7m!`

## Step 4 — Decrypt the full message with the recovered key (CyberChef: add an "XOR" operation)

Add a second CyberChef operation after **From Base64**: **XOR**, key `4b376d21` (hex for `K7m!`)
or just `K7m!` set to UTF8 in the key-type dropdown. The output pane now reads:

```
STATUS REPORT: ALL SYSTEMS NOMINAL
```

In Python, the same repeating-key XOR applied to the whole ciphertext:

```python
plaintext = bytes(b ^ key[i % len(key)] for i, b in enumerate(ciphertext))
print(plaintext)   # b'STATUS REPORT: ALL SYSTEMS NOMINAL'
```

**F3:** `STATUS REPORT: ALL SYSTEMS NOMINAL`

## Step 5 — Get the flag

```
python C:\Tools\check_flag_2.4.py "K7m!" "STATUS REPORT: ALL SYSTEMS NOMINAL"
```

```
FLAG{e13b8879_c68ebe97}
```

**F1:** `FLAG{e13b8879_c68ebe97}`

## F4 — Why a 4-byte crib mattered here

Crib-dragging recovers exactly as many key bytes as the length of the crib you XOR against the
ciphertext — one byte of key per byte of overlap. A 3-character crib (`STA`) would only have
handed you 3 of the key's 4 bytes directly from this one step; you'd still be missing the 4th
key byte and would need another way to pin it down (a longer crib, a second guessed word
elsewhere in the message, or noticing where decrypted output with 3 correct bytes still looks
wrong in a predictable, cyclical way). A crib at least as long as the key is what lets one
XOR operation recover the *entire* key in a single step, which is why this lesson's crib (`STAT`,
4 characters) was deliberately sized to exactly match the key length.

## F5 — Brute force vs. crib-dragging

For single-byte XOR, brute force is completely reasonable — 256 possible keys is nothing, you
(or CyberChef's "XOR Brute Force" operation) just try all of them and pick the one that produces
readable output. For this lesson's actual 4-byte key, brute force means roughly 256⁴ ≈ 4.3
billion combinations — still technically feasible for a computer, but wildly impractical compared
to crib-dragging, which recovered the exact key in one arithmetic step the moment a 4-character
guess about the plaintext was available. This is the generalizable lesson: the size of the
keyspace is what decides whether brute force is a reasonable tool or not, and real repeating-key
ciphers are usually sized specifically to make naive brute force impractical — which is exactly
why crib-dragging and Kasiski-style analysis exist as separate techniques.
