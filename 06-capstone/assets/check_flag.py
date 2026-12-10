#!/usr/bin/env python3
"""Module 2.6 - Capstone flag checker.

incident_sample.exe is UPX-packed. Unpack it (upx -d), then find two Base64 strings in it with
strings/FLOSS: a short one (the key) and a longer one (repeating-key-XOR ciphertext, Base64'd).
Decode both, XOR them together, and you get the plaintext. Enter the recovered key and the
recovered plaintext (either order) to get your flag.

    python check_flag.py "<key>" "<plaintext>"
or just
    python check_flag.py          (then paste each when prompted)
"""
import hashlib
import sys

EXPECTED_KEY_HASH = hashlib.sha256(b"CP26-SEED1").hexdigest()
EXPECTED_PLAINTEXT_HASH = hashlib.sha256(b"CAPSTONE ANALYSIS COMPLETE").hexdigest()


def sha256(s):
    return hashlib.sha256(s.encode()).hexdigest()


def main():
    if len(sys.argv) == 3:
        inputs = [sys.argv[1], sys.argv[2]]
    else:
        inputs = [input(f"Value #{i + 1}: ") for i in range(2)]

    hashes = {sha256(v) for v in inputs}

    key_ok = EXPECTED_KEY_HASH in hashes
    plaintext_ok = EXPECTED_PLAINTEXT_HASH in hashes

    if key_ok and plaintext_ok:
        print("FLAG{229420ec_959b0116}")
        return 0

    missing = []
    if not key_ok:
        missing.append("the recovered key")
    if not plaintext_ok:
        missing.append("the recovered plaintext")
    print(f"Not quite - still need: {', '.join(missing)}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
