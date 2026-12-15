#!/usr/bin/env python3
"""Write the make.fun entry text for the spreadsheet-formula competition."""

import os
from pathlib import Path

ENTRY = """THE FORMULA (Excel 365 / Google Sheets)
=FILTER(A2:A100,(A2:A100<>"")*ISNA(MATCH(A2:A100,C2:C100,0)))

Paste it in E2. It spills every ID in column A that is missing from column C — no ticking rows off by hand.

EXAMPLE
A Invoices | C Paid | E Result (spills down)
INV-101    | INV-102 | INV-101
INV-102    | INV-104 | INV-103
INV-103    | INV-105 |
INV-104    |         |
INV-102 and INV-104 are paid, so only INV-101 and INV-103 remain unpaid. INV-105 in C is ignored: it was never invoiced.

WHEN TO USE IT
Any reconciliation: invoices vs payments, orders vs shipments, stock list vs count, sign-ups vs attendees.

ERROR CHECKLIST
- #CALC! / #N/A result: nothing is missing — that is success, not failure.
- Match missed: trailing spaces or text-vs-number IDs ("101" ≠ 101) never match; clean both columns first.
- Duplicates in A appear twice in the result; wrap in UNIQUE(...) if you want each once.
- IDs past row 100 are ignored; extend both ranges together."""


def output_dir() -> Path:
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    fallback = Path("/output")
    if fallback.is_dir() and os.access(fallback, os.W_OK):
        return fallback
    return Path.cwd()


def validate(entry: str) -> None:
    """Enforce the gate and the brief's four required parts."""
    if not (1 <= len(entry) <= 1000) or not entry.strip():
        raise ValueError(f"entry must be 1-1000 non-whitespace chars, got {len(entry)}")
    for marker in ("=FILTER(", "EXAMPLE", "WHEN TO USE IT", "ERROR CHECKLIST"):
        if marker not in entry:
            raise ValueError(f"entry is missing required part: {marker}")
    # Simulate the formula on the example table: IDs in A absent from C.
    invoices = ["INV-101", "INV-102", "INV-103", "INV-104"]
    paid = ["INV-102", "INV-104", "INV-105"]
    result = [inv for inv in invoices if inv and inv not in paid]
    if result != ["INV-101", "INV-103"]:
        raise RuntimeError(f"example mismatch: formula would spill {result}")


def main() -> None:
    validate(ENTRY)
    dest_dir = output_dir()
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.txt"
    # Atomic write (temp file in the same directory, then replace) so a
    # crash mid-write can never leave a truncated entry.txt behind.
    tmp = dest.with_suffix(".txt.tmp")
    tmp.write_bytes(ENTRY.encode("utf-8"))  # exact bytes: no BOM, no newline translation
    tmp.replace(dest)
    read_back = dest.read_bytes().decode("utf-8")
    if read_back != ENTRY:
        raise RuntimeError("read-back verification failed")
    print(ENTRY)
    print(f"\n[{len(ENTRY)} chars written to {dest}]")


if __name__ == "__main__":
    main()
