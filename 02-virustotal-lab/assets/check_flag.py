#!/usr/bin/env python3
"""Module 2.2 - VirusTotal lab flag checker.

Run this on the Analysis VM after extracting samples.7z on the Victim VM and computing the
SHA-256 of both files it contains. Enter both hashes (either order) to get your flag.

    python check_flag.py <hash1> <hash2>
or just
    python check_flag.py          (then paste each hash when prompted)
"""
import sys

EXPECTED = {
    "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f": "the test file",
    "8f63a763f6d71fa88bf0cceefe647ab5724836db9b9402f8ecdb0d21741a5bfd": "the admin tool",
}


def normalize(h):
    return h.strip().lower()


def main():
    if len(sys.argv) == 3:
        hashes = [normalize(sys.argv[1]), normalize(sys.argv[2])]
    else:
        hashes = [normalize(input(f"Hash #{i + 1}: ")) for i in range(2)]

    found = {EXPECTED[h] for h in hashes if h in EXPECTED}

    if found == set(EXPECTED.values()):
        print("FLAG{275a021b_8f63a763}")
        return 0

    missing = set(EXPECTED.values()) - found
    print(f"Not quite - still need a correct hash for: {', '.join(sorted(missing))}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
