#!/usr/bin/env python3
"""Instructor-only (not deployed to any VM). Confirms the three shipped binaries still contain
their expected marker strings in the expected visibility state: plainly readable for
license_tool.exe/module_loader.exe, NOT readable until UPX-unpacked for data_sync.exe. Run this
after rebuilding anything in ../assets/."""
import pathlib
import subprocess
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

EXPECTED_VISIBLE = {
    "license_tool.exe": "M2L3-7A91F0",
    "module_loader.exe": "M2L3-4D2E88",
}
EXPECTED_HIDDEN_UNTIL_UNPACKED = {
    "data_sync.exe": "M2L3-C19A7E",
}
EXPECTED_FLAG = "FLAG{7A91F0_4D2E88_C19A7E}"


def strings_contains(path, needle):
    text = path.read_bytes()
    pattern = needle.encode()
    return pattern in text


def main():
    ok = True

    for name, marker in EXPECTED_VISIBLE.items():
        p = ASSETS / name
        found = strings_contains(p, marker)
        print(f"{name}: marker directly present (expected yes): {found}")
        if not found:
            ok = False

    for name, marker in EXPECTED_HIDDEN_UNTIL_UNPACKED.items():
        p = ASSETS / name
        found = strings_contains(p, marker)
        print(f"{name}: marker directly present pre-unpack (expected NO): {found}")
        if found:
            print(f"  MISMATCH: {name} is supposed to hide its marker until `upx -d` - it doesn't.")
            ok = False

        unpacked = ASSETS / f"_unpacked_{name}"
        unpacked.write_bytes(p.read_bytes())
        result = subprocess.run(["upx", "-d", "-f", str(unpacked)], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  MISMATCH: upx -d failed on {name}: {result.stderr.strip()}")
            ok = False
        else:
            found_after = strings_contains(unpacked, marker)
            print(f"{name}: marker present after upx -d (expected yes): {found_after}")
            if not found_after:
                ok = False
        unpacked.unlink(missing_ok=True)

    flag = "FLAG{" + "_".join([
        EXPECTED_VISIBLE["license_tool.exe"].split("-")[1],
        EXPECTED_VISIBLE["module_loader.exe"].split("-")[1],
        EXPECTED_HIDDEN_UNTIL_UNPACKED["data_sync.exe"].split("-")[1],
    ]) + "}"
    print("Expected flag:", flag)
    if flag != EXPECTED_FLAG:
        print("MISMATCH: computed flag does not match the one hardcoded in check_flag.py")
        ok = False

    if ok:
        print("OK - all three samples behave as the lesson expects.")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
