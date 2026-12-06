"""Audit two independent properties of the organizer's published structural outputs.

Reads the public Pi output ZIP from stdin or a local path. Only aggregate counts
are printed. The script runs outside the harness and never opens graders or task
inputs. The injected fault is applied in memory to the audit data.
"""

import argparse
import io
import json
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook


def as_number(value):
    return Decimal(str(value))


def audit(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        record = json.loads(archive.read("design_record.json"), parse_float=Decimal)
        book = load_workbook(io.BytesIO(archive.read("seismic_calculations.xlsx")),
                             read_only=True, data_only=True)
    try:
        sheet = book["WALL_FORCES"].values
        header = next(sheet)
        walls = ("S", "N", "W", "E")
        positions = {wall: header.index(wall) for wall in walls}
        written = {}
        for row in sheet:
            case = row[header.index("CASE")]
            if case is None:
                break  # The blank row closes the load-case table before the segment table.
            if case in written:
                raise ValueError("Duplicate load case in the workbook")
            written[case] = {wall: as_number(row[col]) for wall, col in positions.items()}
        recorded = record["reported"]["wall_force_kips"]
        if set(written) != set(recorded) or any(set(recorded[c]) != set(walls) for c in written):
            raise ValueError("Case or direction coverage differs between deliverables")
        compared = sum(len(items) for items in written.values())
        matches = sum(written[c][wall] == recorded[c][wall] for c in written for wall in walls)
        values = {row[0]: row[1] for row in book["BASE_SHEAR"].values}
    finally:
        book.close()

    def equation_matches(coefficient, weight, shear):
        return abs(coefficient * weight - shear) <= Decimal("0.05")

    coefficient = as_number(values["Cs used"])
    cases = [(as_number(values["W base (kips)"]), as_number(values["V = Cs W base (kips)"])),
             (as_number(values["W future (kips)"]), as_number(values["V future (kips)"]))]
    valid = sum(equation_matches(coefficient, weight, shear) for weight, shear in cases)

    # The original inputs stay fixed. Only the reported result is corrupted.
    kilo = Decimal(1000)
    corrupted_failures = sum(not equation_matches(coefficient, weight, shear * kilo)
                             for weight, shear in cases)
    case = next(iter(sorted(written)))
    before = written[case]["S"] == recorded[case]["S"]
    unchanged_comparison = written[case]["S"] * kilo == recorded[case]["S"] * kilo
    return {
        "case_count": len(written), "force_pairs": compared, "equal_force_pairs": matches,
        "equations_checked": len(cases), "equations_within_display_tolerance": valid,
        "injected_equation_faults_detected": corrupted_failures,
        "paired_export_check_misses_shared_fault": before and unchanged_comparison and written[case]["S"] != 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", nargs="?", type=Path, help="Public organizer output ZIP; defaults to stdin")
    args = parser.parse_args()
    payload = args.zip.read_bytes() if args.zip else sys.stdin.buffer.read()
    print(json.dumps(audit(payload), indent=2))
