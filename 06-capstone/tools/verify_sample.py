#!/usr/bin/env python3
"""Instructor-only (not deployed to any VM). Confirms incident_sample.exe hides both Base64
strings until unpacked (upx -d), that they decode/combine to the expected plaintext, and that
check_flag.py's hardcoded flag matches. Run this after rebuilding anything in ../assets/."""
import base64
import hashlib
import pathlib
import subprocess
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

KEY_B64 = "Q1AyNi1TRUVEMQ=="
BLOB_B64 = "ABFiZXkcCwBkcA0Rfm9+GhZlB34OAH5zeRY="
EXPECTED_KEY = b"CP26-SEED1"
EXPECTED_PLAINTEXT = b"CAPSTONE ANALYSIS COMPLETE"
EXPECTED_FLAG = "FLAG{229420ec_959b0116}"


def xor_repeat(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def main():
    ok = True

    packed = ASSETS / "incident_sample.exe"
    packed_bytes = packed.read_bytes()
    hidden = KEY_B64.encode() not in packed_bytes and BLOB_B64.encode() not in packed_bytes
    print(f"incident_sample.exe: both strings hidden pre-unpack (expected yes): {hidden}")
    if not hidden:
        ok = False

    unpacked = ASSETS / "_unpacked_incident_sample.exe"
    unpacked.write_bytes(packed_bytes)
    result = subprocess.run(["upx", "-d", "-f", str(unpacked)], capture_output=True, text=True)
    if result.returncode != 0:
        print("MISMATCH: upx -d failed:", result.stderr.strip())
        ok = False
    else:
        unpacked_bytes = unpacked.read_bytes()
        both_present = KEY_B64.encode() in unpacked_bytes and BLOB_B64.encode() in unpacked_bytes
        print(f"both strings present after upx -d (expected yes): {both_present}")
        if not both_present:
            ok = False
    unpacked.unlink(missing_ok=True)

    key = base64.b64decode(KEY_B64)
    blob = base64.b64decode(BLOB_B64)
    print("decoded key  :", key)
    if key != EXPECTED_KEY:
        print("MISMATCH: decoded key does not match what check_flag.py expects")
        ok = False

    plaintext = xor_repeat(blob, key)
    print("decoded plaintext:", plaintext)
    if plaintext != EXPECTED_PLAINTEXT:
        print("MISMATCH: decoded plaintext does not match what check_flag.py expects")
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
        print("OK - incident_sample.exe and check_flag.py all agree.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
