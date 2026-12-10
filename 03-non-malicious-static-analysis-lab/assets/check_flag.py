#!/usr/bin/env python3
"""Module 2.3 - Non-malicious static analysis lab flag checker.

Each of the three files in samples.7z has a short marker string embedded in it, findable with
strings/FLOSS (one of them only after you unpack it - see the lesson). Enter all three (any
order) to get your flag.

    python check_flag.py <marker1> <marker2> <marker3>
or just
    python check_flag.py          (then paste each marker when prompted)
"""
import sys

EXPECTED = {
    "m2l3-7a91f0": "license_tool.exe",
    "m2l3-4d2e88": "module_loader.exe",
    "m2l3-c19a7e": "data_sync.exe",
}


def normalize(s):
    return s.strip().lower()


def main():
    if len(sys.argv) == 4:
        markers = [normalize(a) for a in sys.argv[1:4]]
    else:
        markers = [normalize(input(f"Marker #{i + 1}: ")) for i in range(3)]

    found = {EXPECTED[m] for m in markers if m in EXPECTED}

    if found == set(EXPECTED.values()):
        print("FLAG{7A91F0_4D2E88_C19A7E}")
        return 0

    missing = set(EXPECTED.values()) - found
    print(f"Not quite - still need a correct marker for: {', '.join(sorted(missing))}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
