#!/usr/bin/env python3
"""Compare numeric CSV samples in one column; standard library only."""
import argparse, csv, math, statistics, sys

def percentile(values, p):
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    x = (len(s) - 1) * p
    lo, hi = math.floor(x), math.ceil(x)
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (x - lo)

def read_values(path, column):
    out = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or column not in reader.fieldnames:
            raise ValueError("{} missing column {}".format(path, column))
        for line, row in enumerate(reader, 2):
            raw = (row.get(column) or "").strip()
            if not raw:
                continue
            v = float(raw)
            if not math.isfinite(v):
                raise ValueError("{}:{} non-finite value".format(path, line))
            out.append(v)
    if not out:
        raise ValueError("{} contains no samples".format(path))
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("baseline")
    ap.add_argument("candidate")
    ap.add_argument("--column", default="value")
    ap.add_argument("--lower-is-better", action="store_true")
    a = ap.parse_args()
    try:
        sets = [read_values(a.baseline, a.column), read_values(a.candidate, a.column)]
    except (OSError, ValueError) as e:
        print("ERROR:", e, file=sys.stderr)
        return 2
    print("dataset,samples,mean,median,p95,max_observed")
    for name, v in zip(("baseline", "candidate"), sets):
        print("{},{},{:.6g},{:.6g},{:.6g},{:.6g}".format(
            name, len(v), statistics.fmean(v), statistics.median(v),
            percentile(v, .95), max(v)))
    b, c = statistics.fmean(sets[0]), statistics.fmean(sets[1])
    if b == 0:
        print("mean_change_percent=undefined (baseline mean is zero)")
    else:
        change = (c - b) / abs(b) * 100
        print("candidate_mean_change_percent={:+.3f}".format(change))
        if a.lower_is_better:
            print("direction=" + ("improved" if change < 0 else "regressed" if change > 0 else "unchanged"))
    print("Caution: same target/build/workload/conditions required; max observed is not proven WCET.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
