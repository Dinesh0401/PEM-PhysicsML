"""Rebuild Phase 3 from Nguyen et al., Mendeley Data V2. See docs/03-data-preparation.md."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median
from subprocess import check_output
from zipfile import ZipFile

DOI = "10.17632/93jz2rgy4d.2"
URL = "https://data.mendeley.com/public-api/zip/93jz2rgy4d/download/2"
SOURCE = "PEM_ripple_degradation_data"
DIGEST = "47c908a780fb61636ac87dcb0cc2891edfd2a8f2e4437d7e6169cfece3639eab"
RAW = Path("data/raw/pem.zip")
RIPPLE_HZ = {"PEM1": 300, "PEM2": 0, "PEM3": 600, "PEM4": 1200}
FIELDS = ["cell", "cycle", "step_index", "current_A", "voltage_V", "n_raw"]
PARTS = ("train", "validation", "test")


def checked_zip(path, download=False):
    """Accept only the pinned inner archive or the publisher's Download All ZIP."""
    if download:
        if path.exists():
            raise FileExistsError(f"{path} already exists. Run again without --download.")
        data = check_output(["curl", "-fsSL", "--max-time", "240", URL])
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        with ZipFile(io.BytesIO(data)) as outer:
            matches = [f for f in outer.infolist() if Path(f.filename).name == SOURCE + ".zip"]
            if len(matches) != 1 or matches[0].file_size != 90759411:
                raise ValueError("Unexpected Mendeley archive. Check the version.")
            data = outer.read(matches[0])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("SHA-256 mismatch")
    if download:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            target.write(data)
    return ZipFile(io.BytesIO(data))


def split(cycle):
    if cycle not in range(9):
        raise ValueError("Unknown campaign cycle")
    return "train" if cycle <= 5 else "validation" if cycle == 6 else "test"


def aggregate(stream):
    """Publisher rule. Exclude step zero, then average by step within one file."""
    reader = csv.reader(stream)
    if next(reader, None) != ["current_A", "voltage_V", "step_index"]:
        raise ValueError("Unexpected IV header or units")
    groups = defaultdict(list)
    idle = low = raw = 0
    for raw, row in enumerate(reader, 1):
        try:
            i, v, s = row
            i, v, s = float(i), float(v), int(s)
            if not (math.isfinite(i) and math.isfinite(v)) or min(i, v, s) < 0:
                raise ValueError
            if s == 0:
                idle += 1
                continue
            if i == 0 or v == 0:
                raise ValueError
        except ValueError as error:
            raise ValueError(f"Invalid IV record at line {raw + 1}") from error
        low += i < 0.05
        groups[s].append((i, v))
    points = []
    for s, pairs in sorted(groups.items()):
        if len(pairs) == 1:
            points.append((s, *pairs[0], 1))
            continue
        currents, volts = zip(*pairs)
        points.append((s, mean(currents), mean(volts), len(pairs)))
    if not points or raw != idle + sum(p[3] for p in points):
        raise ValueError("Empty or unreconciled IV curve")
    return points, dict(raw=raw, idle=idle, active=raw-idle, below_0_05_A=low,
                        unique_steps=len(points), repeated_active_rows=raw-idle-len(points))


def common_sweep(points):
    """Exploratory common descending segment. Never select on measured voltage."""
    sweep = [row for row in points if 1 <= row[0] <= 30]
    if [r[0] for r in sweep] != list(range(1, 31)):
        raise ValueError("Missing common sweep steps")
    if any(a[1] <= b[1] for a, b in zip(sweep, sweep[1:])):
        raise ValueError("Expected strictly descending current at steps 1 to 30")
    return sweep


def train_profile(rows):
    currents, volts = zip(*[(r[3], r[4]) for r in rows])
    return {"current_A_min_max": [min(currents), max(currents)],
            "voltage_V_min_median_max": [min(volts), median(volts), max(volts)],
            "median_voltage_by_cell_at_step_21_V": {
                cell: median(r[4] for r in rows if r[0] == cell and r[2] == 21)
                for cell in RIPPLE_HZ}}


def prepare(archive, out):
    out.mkdir(parents=True, exist_ok=True)
    parts = {name: [] for name in PARTS}
    audit = []
    with (out / "all_active_steps.csv").open("w", newline="", encoding="utf8") as table:
        writer = csv.writer(table)
        writer.writerow(FIELDS + ["split"])
        for cell in RIPPLE_HZ:
            for cycle in range(9):
                tag = f"Cycle{cycle}" if cycle else "Initial"
                path = f"{SOURCE}/IV_curves/{cell}/{cell}_{tag}.csv"
                part = split(cycle)
                with archive.open(path) as stream:
                    points, stats = aggregate(io.TextIOWrapper(stream, encoding="utf-8-sig"))
                sweep = common_sweep(points)
                writer.writerows((cell, cycle, *r, part) for r in points)
                parts[part].extend((cell, cycle, *r) for r in sweep)
                audit.append(dict(cell=cell, cycle=cycle, split=part, **stats))
    for part, rows in parts.items():
        with (out / f"{part}.csv").open("w", newline="", encoding="utf8") as f:
            writer = csv.writer(f)
            writer.writerow(FIELDS)
            writer.writerows(rows)
    counts = {k: sum(a[k] for a in audit) for k in list(audit[0])[3:]}
    report = dict(doi=DOI, sha256=DIGEST, source_curves=len(audit),
                  campaign_ripple_Hz=RIPPLE_HZ, totals=counts,
                  common_sweep_rows={p: len(rows) for p, rows in parts.items()},
                  train_only=train_profile(parts["train"]),
                  unverified=["active_area_cm2", "temperature_C", "gas_partial_pressures_bar"])
    with (out / "audit.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(audit[0]))
        writer.writeheader()
        writer.writerows(audit)
    (out / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=RAW)
    parser.add_argument("--download", action="store_true", help="Fetch the pinned dataset once")
    parser.add_argument("--out", type=Path, default=Path("data/processed"))
    args = parser.parse_args()
    with checked_zip(args.archive, args.download) as verified:
        print(json.dumps(prepare(verified, args.out), indent=2))
