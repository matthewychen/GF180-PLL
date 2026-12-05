#!/usr/bin/env python3
"""Parallel ngspice Monte Carlo runner.

Fills the placeholders in a testbench template, runs one ngspice batch job per
seed (in parallel), and collects every line the netlist prints as
    MC <name> = <value>
into <out>/results.csv. Each run gets its own directory with the netlist, the
log and a .spiceinit (a copy of ~/.spiceinit plus "set rndseed=<seed>").

Placeholders: @@SEED@@, @@GLOBAL@@, @@MISMATCH@@, @@ARES@@

--post runs a command in each run directory after ngspice (e.g. tile_post.py on the
full-chip waveform); its "MC name = value" lines are collected too.

Examples:
  python3 mc_run.py tbs/tb_vco_mc.spice.tmpl -n 200 -o mc_vco
  python3 mc_run.py tbs/tb_vco_mc.spice.tmpl -n 3 --global 0 --mismatch 0 -o nominal
  python3 mc_run.py tile_mc.spice.tmpl -n 16 -j 8 --timeout 172800 \
      --post "python3 /path/to/tile_post.py wave.txt" -o mc_tile
"""
import argparse
import csv
import math
import os
import re
import statistics
import subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
RESULT_RE = re.compile(rf"^\s*MC\s+(\w+)\s*=\s*({NUM}|nan)\s*$", re.M | re.I)


def run_one(seed, netlist, rundir, spiceinit, timeout, post=None):
    rundir = Path(rundir)
    rundir.mkdir(parents=True, exist_ok=True)
    (rundir / ".spiceinit").write_text(spiceinit + f"\nset rndseed={seed}\n")
    (rundir / "tb.spice").write_text(netlist)
    try:
        p = subprocess.run(["ngspice", "-b", "tb.spice"], cwd=rundir,
                           capture_output=True, text=True, timeout=timeout)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        out = "TIMEOUT"
    if post:
        q = subprocess.run(post, shell=True, cwd=rundir, capture_output=True, text=True)
        out += "\n--- post ---\n" + q.stdout + q.stderr
    (rundir / "tb.log").write_text(out)
    row = {"seed": seed}
    row.update({k: float(v) for k, v in RESULT_RE.findall(out)})
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template")
    ap.add_argument("-n", "--runs", type=int, default=100)
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count())
    ap.add_argument("-o", "--out", default="mc_out")
    ap.add_argument("--seed0", type=int, default=1)
    ap.add_argument("--global", dest="glob", type=int, default=1, help="sw_stat_global (0/1)")
    ap.add_argument("--mismatch", type=int, default=1, help="sw_stat_mismatch (0/1)")
    ap.add_argument("--ares", type=float, default=1.0,
                    help="poly resistor mismatch coefficient in %%*um (only used with *_mm wrappers)")
    ap.add_argument("--timeout", type=int, default=3600,
                    help="seconds per run (full-chip runs need hours: e.g. 172800)")
    ap.add_argument("--post", help="shell command run in each run directory after ngspice")
    a = ap.parse_args()

    tmpl = Path(a.template).read_text()
    if "@@SEED@@" not in tmpl:
        raise SystemExit("template has no @@SEED@@ placeholder")
    tmpl = (tmpl.replace("@@GLOBAL@@", str(a.glob))
                .replace("@@MISMATCH@@", str(a.mismatch))
                .replace("@@ARES@@", repr(a.ares)))
    home_init = Path.home() / ".spiceinit"
    spiceinit = home_init.read_text() if home_init.exists() else ""

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = list(range(a.seed0, a.seed0 + a.runs))
    rows = []
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        futs = [ex.submit(run_one, s, tmpl.replace("@@SEED@@", str(s)),
                          str(out / "runs" / f"seed{s}"), spiceinit, a.timeout, a.post) for s in seeds]
        for i, f in enumerate(as_completed(futs), 1):
            rows.append(f.result())
            if i % 10 == 0 or i == len(seeds):
                print(f"{i}/{len(seeds)} runs done", flush=True)
    print()
    rows.sort(key=lambda r: r["seed"])

    keys = []
    for r in rows:
        keys += [k for k in r if k != "seed" and k not in keys]
    if not keys:
        raise SystemExit(f"no 'MC name = value' lines found; check {out}/runs/seed{seeds[0]}/tb.log")

    def sortkey(k):
        m = re.match(r"(\D+)(\d+)$", k)
        return (m.group(1), int(m.group(2))) if m else (k, -1)
    keys.sort(key=sortkey)

    with open(out / "results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["seed", *keys], restval="nan")
        w.writeheader()
        w.writerows(rows)

    lines = [f"{'name':<12}{'mean':>13}{'std':>13}{'min':>13}{'max':>13}{'failed':>8}"]
    spread = False
    for k in keys:
        vals = [r[k] for r in rows if k in r and not math.isnan(r[k])]
        failed = len(rows) - len(vals)
        if len(vals) >= 2:
            sd = statistics.stdev(vals)
            spread |= sd > 1e-9 * max(1.0, abs(statistics.mean(vals)))
            lines.append(f"{k:<12}{statistics.mean(vals):>13.5g}{sd:>13.5g}"
                         f"{min(vals):>13.5g}{max(vals):>13.5g}{failed:>8}")
        else:
            lines.append(f"{k:<12}{'(too few valid runs)':>52}{failed:>8}")
    summary = "\n".join(lines)
    (out / "summary.txt").write_text(summary + "\n")
    print(summary)
    if len(rows) >= 3 and not spread and (a.glob or a.mismatch):
        print("\nWARNING: every run gave identical results, so the random seed is not taking effect.")
    print(f"\nresults: {out / 'results.csv'}   logs: {out / 'runs'}")


if __name__ == "__main__":
    main()
