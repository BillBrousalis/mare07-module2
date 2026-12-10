#!/usr/bin/env python3
"""Instructor-only (not deployed to any VM). Confirms locker_demo.exe still carries the expected
Base64 key string in plain view (findable without running it), that it decodes to the expected
raw key, and that XOR-decrypting locked_report.bin with that key gives the expected plaintext.
Run this after rebuilding anything in ../assets/."""
import base64
import hashlib
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

KEY_B64 = "TTJMNS1LM1kyMDI2"
EXPECTED_KEY = b"M2L5-K3Y2026"
EXPECTED_PLAINTEXT = b"STATIC KEY RECOVERY CONFIRMED"
EXPECTED_FLAG = "FLAG{1c3e8993_c684abb1}"


def xor_repeat(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def main():
    ok = True

    exe_bytes = (ASSETS / "locker_demo.exe").read_bytes()
    key_b64_present = KEY_B64.encode() in exe_bytes
    print(f"locker_demo.exe: Base64 key string directly present (expected yes): {key_b64_present}")
    if not key_b64_present:
        ok = False

    decoded_key = base64.b64decode(KEY_B64)
    print("decoded key:", decoded_key)
    if decoded_key != EXPECTED_KEY:
        print("MISMATCH: decoded key does not match what check_flag.py expects")
        ok = False

    ciphertext = (ASSETS / "locked_report.bin").read_bytes()
    plaintext = xor_repeat(ciphertext, decoded_key)
    print("decrypted locked_report.bin:", plaintext)
    if plaintext != EXPECTED_PLAINTEXT:
        print("MISMATCH: decrypted plaintext does not match what check_flag.py expects")
        ok = False

    flag = (
        "FLAG{"
        + hashlib.sha256(EXPECTED_KEY).hexdigest()[:8]
        + "_"
        + hashlib.sha256(EXPECTED_PLAINTEXT).hexdigest()[:8]
        + "}"
    )
    print("Expected flag:", flag)
    if flag != EXPECTED_FLAG:
        print("MISMATCH: computed flag does not match the one hardcoded in check_flag.py")
        ok = False

    if ok:
        print("OK - locker_demo.exe, locked_report.bin, and check_flag.py all agree.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
