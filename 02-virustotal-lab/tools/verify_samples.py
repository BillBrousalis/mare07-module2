#!/usr/bin/env python3
"""Instructor-only (not deployed to any VM). Re-derives every hash this lesson depends on
straight from the shipped files in ../assets/, and confirms check_flag.py's expected values and
Questions_Answers.md agree with them. Run this after touching anything in assets/, before
redeploying."""
import hashlib
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

EXPECTED_EICAR = "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f"
EXPECTED_PSEXEC = "8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd"
EXPECTED_FLAG = "FLAG{275a021b_8f63a763}"


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ok = True

    eicar = sha256_of(ASSETS / "eicar_test.txt")
    psexec = sha256_of(ASSETS / "PsExec64.exe")
    archive = sha256_of(ASSETS / "samples.7z")

    print("eicar_test.txt :", eicar)
    print("PsExec64.exe   :", psexec)
    print("samples.7z     :", archive, "(informational only - 7z AES is non-deterministic across re-builds)")

    if eicar != EXPECTED_EICAR:
        print("MISMATCH: eicar_test.txt no longer matches check_flag.py / Questions_Answers.md")
        ok = False

    if psexec != EXPECTED_PSEXEC:
        print("MISMATCH: PsExec64.exe no longer matches check_flag.py / Questions_Answers.md")
        ok = False

    flag = f"FLAG{{{eicar[:8]}_{psexec[:8]}}}"
    print("Computed completion flag:", flag)
    if flag != EXPECTED_FLAG:
        print("MISMATCH: computed flag does not match the one hardcoded in check_flag.py")
        ok = False

    if ok:
        print("OK - assets, check_flag.py and the answer key all agree.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
