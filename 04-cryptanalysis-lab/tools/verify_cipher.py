#!/usr/bin/env python3
"""Instructor-only (not deployed to any VM). Re-derives the lesson's ciphertext from first
principles and confirms ../assets/transmission.txt, the crib-dragging recovery, and check_flag.py
all agree. Run this after touching anything in assets/ or check_flag.py."""
import base64
import hashlib
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

KEY = b"K7m!"
PLAINTEXT = b"STATUS REPORT: ALL SYSTEMS NOMINAL"
CRIB = b"STAT"  # first 4 bytes of the plaintext, same length as the key
EXPECTED_FLAG = "FLAG{e13b8879_c68ebe97}"


def xor_repeat(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def main():
    ok = True

    cipher = xor_repeat(PLAINTEXT, KEY)
    cipher_b64 = base64.b64encode(cipher).decode()

    shipped = ASSETS.joinpath("transmission.txt").read_text().strip()
    print("shipped transmission.txt:", shipped)
    print("recomputed from scratch :", cipher_b64)
    if shipped != cipher_b64:
        print("MISMATCH: transmission.txt does not match the key/plaintext hardcoded here")
        ok = False

    # Confirm the crib-dragging recovery actually works on the shipped ciphertext.
    cipher_from_file = base64.b64decode(shipped)
    recovered_key = xor_repeat(cipher_from_file[: len(CRIB)], CRIB)
    print("key recovered via crib-drag:", recovered_key)
    if recovered_key != KEY:
        print("MISMATCH: crib-dragging the shipped file does not recover the expected key")
        ok = False

    recovered_plaintext = xor_repeat(cipher_from_file, recovered_key)
    print("plaintext recovered:", recovered_plaintext)
    if recovered_plaintext != PLAINTEXT:
        print("MISMATCH: decrypting with the recovered key does not give the expected plaintext")
        ok = False

    flag = (
        "FLAG{"
        + hashlib.sha256(KEY).hexdigest()[:8]
        + "_"
        + hashlib.sha256(PLAINTEXT).hexdigest()[:8]
        + "}"
    )
    print("Expected flag:", flag)
    if flag != EXPECTED_FLAG:
        print("MISMATCH: computed flag does not match the one hardcoded in check_flag.py")
        ok = False

    if ok:
        print("OK - transmission.txt, the crib-drag recovery, and check_flag.py all agree.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
