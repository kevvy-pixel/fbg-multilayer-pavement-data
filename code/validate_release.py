from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

from enlight_txt import iter_enlight_records

ROOT = Path(__file__).resolve().parents[1]


def read_csv(relative: str) -> list[dict[str, str]]:
    with (ROOT / relative).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def require(condition: bool, message: str, failures: list[str]) -> None:
    if not condition:
        failures.append(message)


def main() -> int:
    failures = []
    manifest = json.loads((ROOT / "release_manifest.json").read_text(encoding="utf-8"))
    inventory = read_csv("file_inventory.csv")
    require(sha256(ROOT / "file_inventory.csv") == manifest["file_inventory_sha256"], "file_inventory hash mismatch", failures)
    for row in inventory:
        path = ROOT / row["relative_path"]
        require(path.is_file(), f"missing file: {row['relative_path']}", failures)
        if path.is_file():
            require(path.stat().st_size == int(row["bytes"]), f"size mismatch: {row['relative_path']}", failures)
            require(sha256(path) == row["sha256"], f"SHA-256 mismatch: {row['relative_path']}", failures)

    expected_raw = {row["relative_path"]: row for row in read_csv("quality/raw_txt_file_audit.csv")}
    raw_paths = sorted((ROOT / "raw_data").rglob("*.txt"))
    require(len(raw_paths) == 50, f"expected 50 raw TXT files, found {len(raw_paths)}", failures)
    require(set(expected_raw) == {path.relative_to(ROOT).as_posix() for path in raw_paths}, "raw file list differs from audit", failures)
    total_rows = 0
    count_distributions = Counter()
    for path in raw_paths:
        relative = path.relative_to(ROOT).as_posix()
        require(sha256(path) == expected_raw[relative]["sha256"], f"raw SHA-256 mismatch: {relative}", failures)
        previous = None
        duplicate_or_nonmonotonic = 0
        rows = 0
        for timestamp, channels in iter_enlight_records(path):
            if previous is not None and timestamp <= previous:
                duplicate_or_nonmonotonic += 1
            previous = timestamp
            rows += 1
            if path.parent.name in {"Demod2", "demo2无工况结果"}:
                count_distributions[len(channels[0])] += 1
        require(rows == int(expected_raw[relative]["n_valid_data_rows"]), f"row-count mismatch: {relative}", failures)
        require(duplicate_or_nonmonotonic == 0, f"nonmonotonic timestamps: {relative}", failures)
        total_rows += rows
    require(total_rows == manifest["valid_raw_data_rows"], f"total raw rows {total_rows} != {manifest['valid_raw_data_rows']}", failures)

    mapping = read_csv("mapping/sensor_mapping_accepted.csv")
    require(len(mapping) == 51, f"expected 51 mapping rows, found {len(mapping)}", failures)
    require(len({row["sensor_id"] for row in mapping}) == 51, "duplicate sensor_id", failures)
    require(sum(row["layer"] != "Temperature" for row in mapping) == 50, "expected 50 structural mapping points", failures)
    expected_channels = {
        "D1_CH1": "SAL1", "D1_CH2": "SAT1", "D1_CH3": "SSL1", "D1_CH4": "SST",
        "D2_CH1": "SAL2", "D2_CH2": "SAT2", "D2_CH3": "SSL2", "D2_CH4": "Temperature",
    }
    for row in mapping:
        require(row["sensor_string"] == expected_channels[row["channel"]], f"mapping A mismatch: {row['sensor_id']}", failures)
    points = read_csv("mapping/sensor_point_coordinates_accepted.csv")
    require(len(points) == 50, f"expected 50 structural coordinates, found {len(points)}", failures)
    require(all(row["fig2_ocr_coordinate_match"] == "True" for row in points), "unverified fig2 coordinate", failures)

    loads = read_csv("load_cases/load_cases_accepted.csv")
    require(len(loads) == 22, f"expected 22 load cases, found {len(loads)}", failures)
    require(len({row["case_id"] for row in loads}) == 22, "duplicate case_id", failures)
    for row in loads:
        require(bool(row["accepted_p1_x_cm"]) and bool(row["accepted_p1_y_cm"]), f"missing P1: {row['case_id']}", failures)
        dual = row["load_type"] in {"DualSymmetric", "DualAsymmetric"}
        if dual:
            require(bool(row["accepted_p2_x_cm"]) and bool(row["accepted_p2_y_cm"]), f"missing dual P2: {row['case_id']}", failures)
            require(row["mass_label_semantics"] == "PER_POINT_MASS_LABEL", f"dual mass semantics: {row['case_id']}", failures)
        expected_total = float(row["mass_label_kg"]) * float(row["force_conversion_g_m_s2"]) * int(row["n_load_points"])
        require(math.isclose(float(row["total_load_force_N"]), expected_total, rel_tol=0, abs_tol=1e-8), f"force mismatch: {row['case_id']}", failures)
        if row["case_id"] == "40kg单点偏心加载":
            require((float(row["accepted_p1_x_cm"]), float(row["accepted_p1_y_cm"])) == (60.0, 15.0), "single-eccentric coordinate mismatch", failures)

    require(not (ROOT / "reorganized_dataset").exists(), "legacy reorganized_dataset must not be in this release", failures)
    require(manifest["response_matrix_status"] == "NOT_GENERATED__S2_NOT_EXECUTED", "unexpected response-matrix claim", failures)
    warning_rows = read_csv("quality/collection_warnings.csv")
    if failures:
        print(f"FAIL: {len(failures)} validation error(s)")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print("PASS: rebuilt-data-v1 release validation")
    print(f"- {len(raw_paths)} raw TXT files; {total_rows:,} valid rows")
    print(f"- {len(mapping)} channel-point mappings; {len(points)} structural coordinates; {len(loads)} load cases")
    print(f"- {len(inventory)} inventoried files verified by SHA-256")
    print(f"- D2_CH1 observed count distribution: {dict(sorted(count_distributions.items()))}")
    print(f"- {len(warning_rows)} retained collection warnings; see quality/collection_warnings.csv")
    print("- S0 definitions accepted; S1-S7 results are not included")
    return 0


if __name__ == "__main__":
    sys.exit(main())
