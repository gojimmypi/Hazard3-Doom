#!/usr/bin/env python3
"""Reserve ULX5M V005 POR_EN (IO_WA_A3 / ball U1) during FPGA builds."""
import argparse
from pathlib import Path
import re
import sys

# Reject all fabric use, not merely an observed zero: an output currently
# tied high could become low after a subsequent logic change.
PAD = re.compile(r"(?<![A-Za-z0-9_])(?:IO_WA_A3|U1|POR_EN)(?![A-Za-z0-9_])", re.I)
# nextpnr GateMate pack_io.cc reports the resolved assignment, including
# automatically assigned pads and package-ball aliases.
ASSIGNMENT = re.compile(r"Constraining\s+'([^']+)'\s+to\s+pad\s+'([^']+)'", re.I)


def check_ccf(path):
    errors = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        # CCF comments start with '#'. Also reject active nonstandard syntax
        # mentioning the reserved pad, rather than interpreting its direction.
        active = line.split("#", 1)[0]
        if PAD.search(active):
            errors.append(f"{path}:{number}: reserved POR_EN pad: {active.strip()}")
    return errors


def check_log(path):
    errors = []
    count = 0
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = ASSIGNMENT.search(line)
        if match:
            count += 1
            if PAD.fullmatch(match[2]):
                errors.append(f"{path}:{number}: {match[1]} uses reserved POR_EN pad {match[2]}")
    if not count:
        errors.append(f"{path}: no recognized nextpnr GateMate pad assignments; cannot establish POR pin safety")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ccf", type=Path, action="append", default=[])
    parser.add_argument("--pnr-log", type=Path, action="append", default=[])
    args = parser.parse_args()
    if not (args.ccf or args.pnr_log):
        parser.error("provide at least one --ccf or --pnr-log")
    errors = []
    for paths, check in ((args.ccf, check_ccf), (args.pnr_log, check_log)):
        for path in paths:
            try:
                errors.extend(check(path))
            except (OSError, UnicodeError) as exc:
                errors.append(f"{path}: cannot audit: {exc}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: IO_WA_A3 (POR_EN / U1) reserved; checked {len(args.ccf)} CCF(s) and {len(args.pnr_log)} nextpnr log(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
