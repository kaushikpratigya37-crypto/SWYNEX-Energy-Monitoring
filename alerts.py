"""Rolling-average energy alerts. Standard library only.

Usage: python alerts.py [input.csv] [--out DIR] [--rules alert_rules.json]
"""
import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
HERE = Path(__file__).resolve().parent


class InputError(Exception):
    """The file as a whole cannot be processed."""


def check_row(row, limits):
    """Return (clean_row, None) or (None, reason). Nothing is filled in."""
    for field in FIELDS:
        if not (row.get(field) or "").strip():
            return None, f"missing {field}"
    clean = {f: row[f].strip() for f in FIELDS}
    try:
        clean["time"] = datetime.strptime(clean["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None, "timestamp is not YYYY-MM-DDTHH:MM:SSZ"
    for field in ("watts", "voltage"):
        try:
            value = float(clean[field])
        except ValueError:
            return None, f"{field} is not a number"
        low, high = limits[field]["min"], limits[field]["max"]
        if not math.isfinite(value) or not low <= value <= high:
            return None, f"{field} outside {low}-{high}"
        clean[field] = value
    if clean["status"] not in limits["status"]:
        return None, "unknown status"
    return clean, None


def load(path, limits):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise InputError("input file is empty")
        missing = [c for c in FIELDS if c not in reader.fieldnames]
        if missing:
            raise InputError("missing column(s): " + ", ".join(missing))
        rows = list(reader)
    if not rows:
        raise InputError("input has a header but no data rows")

    good, rejected, seen = [], [], set()
    for line, row in enumerate(rows, start=2):
        clean, reason = check_row(row, limits)
        if clean and (clean["sensor_id"], clean["time"]) in seen:
            clean, reason = None, "duplicate sensor_id and timestamp"
        if clean:
            seen.add((clean["sensor_id"], clean["time"]))
            good.append(clean)
        else:
            rejected.append({"line": line, **{f: row.get(f) for f in FIELDS}, "reason": reason})
    return good, rejected


def evaluate(rows, config):
    """Add rolling_avg_watts to every row and return (rows, alerts)."""
    size = config["rolling_window_readings"]
    span = timedelta(hours=config["expected_interval_hours"] * (size - 1))
    history = defaultdict(list)
    results, alerts = [], []
    for row in sorted(rows, key=lambda r: (r["time"], r["sensor_id"])):
        window = history[row["sensor_id"]]
        window.append(row)
        del window[:-size]
        average = None
        # No average until the window is full, or if a reading is missing inside it.
        if len(window) == size and window[-1]["time"] - window[0]["time"] == span:
            average = sum(r["watts"] for r in window) / size
        result = {**{f: row[f] for f in FIELDS},
                  "rolling_avg_watts": "" if average is None else round(average, 2)}
        values = {"watts": row["watts"], "rolling_avg_watts": average}
        fired, average_done = [], False
        for rule in config["rules"]:  # listed from most to least severe
            value = values[rule["metric"]]
            if value is None or value <= rule["greater_than"]:
                continue
            if rule["metric"] == "rolling_avg_watts":
                if average_done:
                    continue  # CRITICAL replaces WARNING
                average_done = True
            fired.append(rule["severity"])
            alerts.append({"timestamp": row["timestamp"], "sensor_id": row["sensor_id"],
                           "rule_id": rule["id"], "severity": rule["severity"],
                           "metric": rule["metric"], "value": round(value, 2),
                           "threshold": rule["greater_than"]})
        result["alerts"] = ";".join(fired)
        results.append(result)
    return results, alerts


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Rolling-average energy alerts")
    parser.add_argument("input", nargs="?", default=HERE / "input" / "practice-data.csv")
    parser.add_argument("--out", default=HERE / "output", type=Path)
    parser.add_argument("--rules", default=HERE / "alert_rules.json")
    args = parser.parse_args()

    try:
        config = json.loads(Path(args.rules).read_text(encoding="utf-8"))
        rows, rejected = load(args.input, config["constraints"])
    except (InputError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    results, alerts = evaluate(rows, config)
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "rolling_averages.csv", FIELDS + ["rolling_avg_watts", "alerts"], results)
    write_csv(args.out / "alerts.csv",
              ["timestamp", "sensor_id", "rule_id", "severity", "metric", "value", "threshold"], alerts)
    write_csv(args.out / "rejected_rows.csv", ["line"] + FIELDS + ["reason"], rejected)

    averaged = sum(r["rolling_avg_watts"] != "" for r in results)
    counts = {rule["severity"]: sum(a["rule_id"] == rule["id"] for a in alerts) for rule in config["rules"]}
    print(f"accepted={len(rows)} rejected={len(rejected)} averages={averaged} alerts={len(alerts)} {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
