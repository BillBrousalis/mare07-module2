#!/usr/bin/env python3
"""Module 2.5 - XOR ransomware static lab flag checker.

locker_demo.exe has a Base64-encoded key embedded in it (findable with strings - no need to run
the program). Decode it, then use it to decrypt locked_report.bin (repeating-key XOR). Enter the
recovered key and the recovered plaintext (either order) to get your flag.

    python check_flag.py "<key>" "<plaintext>"
or just
    python check_flag.py          (then paste each when prompted)
"""
import hashlib
import sys

EXPECTED_KEY_HASH = hashlib.sha256(b"M2L5-K3Y2026").hexdigest()
EXPECTED_PLAINTEXT_HASH = hashlib.sha256(b"STATIC KEY RECOVERY CONFIRMED").hexdigest()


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
        print("FLAG{1c3e8993_c684abb1}")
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
