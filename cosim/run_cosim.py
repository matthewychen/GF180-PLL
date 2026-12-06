#!/usr/bin/env python3
"""Run the full-chip co-simulation set and summarize it.

Post-layout pll_analog in ngspice + pll_digital RTL inside it through d_cosim
(make_cosim_tb.py). One directory per run, ngspice in parallel, each wave.txt
post-processed by cosim_post.py, then results.csv + summary.txt.

The set (names for --only, or plan numbers):
  1 smoke            tt, 20 us                          VCO runs, reset code 64, bit-order check
  2 lock_tt          tt, 3.3 V, 27 C, KP 0 KI 1, 130 us lock time, 10.000 MHz, LOCK stays high
  2 lock_tt_noprobe  same with OL_EN low                loop with the pad path cut off
  3 ss_hot           ss, 3.0 V, 85 C
  4 ff_cold          ff, 3.6 V, -40 C
  5 gain_00 / gain_02 / gain_20 / gain_22   tt, (KP, KI) corners of the CI grid
  6 reset            tt, rst_n low 1 us at 100 us       LOCK clears, loop re-locks
  7 supply_step      tt, VDD 3.3 -> 3.1 V at 100 us
  8 spectrum         tt, 200 us, FFT of CLK_OUT
  9 fft_on / fft_off tt, 300 us, OL_EN high / low      VOUT spectrum from 50 us after LOCK (spectrum.txt)

Example (from the repo root):
  python3 cosim/run_cosim.py --pex analog/mag/pll_analog_pex.spice \\
      --digital cosim/out/build/pll_digital.so --only smoke --check -o cosim/out/smoke
"""
import argparse
import csv
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_cosim_tb import DEFAULT_PDK, make_cosim_tb, prepare_analog  # noqa: E402

RUNS = [
    # name,         plan #, options
    ("smoke",       "1", dict(tstop=20e-6)),
    ("lock_tt",     "2", dict()),
    ("lock_tt_noprobe", "2", dict(ol_en=0)),
    ("ss_hot",      "3", dict(corner="ss", vdd=3.0, temp=85)),
    ("ff_cold",     "4", dict(corner="ff", vdd=3.6, temp=-40)),
    ("gain_00",     "5", dict(kp=0, ki=0)),
    ("gain_02",     "5", dict(kp=0, ki=2)),
    ("gain_20",     "5", dict(kp=2, ki=0)),
    ("gain_22",     "5", dict(kp=2, ki=2)),
    ("reset",       "6", dict(tstop=200e-6, rst_pulse=100e-6)),
    ("supply_step", "7", dict(tstop=200e-6, vdd_step=(100e-6, 3.1))),
    ("spectrum",    "8", dict(tstop=200e-6)),
    # not part of "make runs": "make fft" runs plan 9
    ("fft_on",      "9", dict(tstop=300e-6, fft=(50e-6, 10e-6))),
    ("fft_off",     "9", dict(tstop=300e-6, ol_en=0, fft=(50e-6, 10e-6))),
]
NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|nan"
RESULT_RE = re.compile(rf"^\s*MC\s+(\w+)\s*=\s*({NUM})\s*$", re.M | re.I)


def run_one(name, rundir, timeout, post_args):
    rundir = Path(rundir)
    log = rundir / "ngspice.log"
    try:
        with open(log, "w") as fh:
            subprocess.run(["ngspice", "-b", "tb.spice"], cwd=rundir, stdout=fh,
                           stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        with open(log, "a") as fh:
            fh.write("\nTIMEOUT\n")
    text = log.read_text(errors="replace")
    row = {"run": name}
    row.update({k: float(v) for k, v in RESULT_RE.findall(text)})
    if (rundir / "wave.txt").exists():
        p = subprocess.run([sys.executable, str(HERE / "cosim_post.py"), "wave.txt", *post_args],
                           cwd=rundir, capture_output=True, text=True)
        (rundir / "post.log").write_text(p.stdout + p.stderr)
        row.update({f"post_{k}": float(v) for k, v in RESULT_RE.findall(p.stdout)})
    else:
        row["error"] = "no wave.txt (see ngspice.log)"
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pex", help="analog/mag/pll_analog_pex.spice")
    ap.add_argument("--digital", help="compiled pll_digital (.so from vlnggen, or iverilog output)")
    ap.add_argument("--engine", default="verilator", choices=["verilator", "icarus"])
    ap.add_argument("--bit-order", default="msb", choices=["msb", "lsb"])
    ap.add_argument("--pdk", default=DEFAULT_PDK)
    ap.add_argument("-o", "--out", default="full_chip")
    ap.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2),
                    help="parallel ngspice runs (each needs a few GB of RAM)")
    ap.add_argument("--only", help="comma-separated run names or plan numbers, e.g. smoke or 2,3,4")
    ap.add_argument("--timeout", type=int, default=48 * 3600, help="seconds per run")
    ap.add_argument("--check", action="store_true",
                    help="exit non-zero unless CLK_OUT runs (5-15 MHz) and the bit order is right")
    ap.add_argument("--build-only", action="store_true", help="write the testbenches, don't run")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list:
        for name, num, opts in RUNS:
            print(f"{num:>2} {name:<16} {opts}")
        return
    if not a.pex:
        ap.error("--pex is required")

    runs = RUNS
    if a.only:
        want = set(a.only.split(","))
        runs = [r for r in RUNS if r[0] in want or r[1] in want]
        if not runs:
            sys.exit(f"--only {a.only} matches no run; see --list")

    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if not a.digital:
        ap.error("--digital is required")
    netlist, ports = prepare_analog(a.pex)
    digital = Path(a.digital).resolve()

    def build(title, opts):
        return make_cosim_tb(netlist, ports, digital, engine=a.engine, bit_order=a.bit_order,
                             pdk=a.pdk, title=title, **opts)

    jobs = []
    for name, num, opts in runs:
        rd = out / name
        rd.mkdir(exist_ok=True)
        (rd / "tb.spice").write_text(build(f"[{num} {name}]", opts))
        post = []
        if opts.get("rst_pulse"):
            post += ["--event", repr(opts["rst_pulse"])]
        if opts.get("vdd_step"):
            post += ["--event", repr(opts["vdd_step"][0])]
        if name == "spectrum":
            post += ["--window", "100u", "--fft"]
        jobs.append((name, rd, post))
    print(f"wrote {len(jobs)} testbenches under {out}")
    if a.build_only:
        return

    rows = []
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        futs = {ex.submit(run_one, n, rd, a.timeout, post): n for n, rd, post in jobs}
        for f in as_completed(futs):
            r = f.result()
            rows.append(r)
            print(f"done: {r['run']}", flush=True)
    order = [n for n, _, _ in jobs]
    rows.sort(key=lambda r: order.index(r["run"]))

    keys = []
    for r in rows:
        keys += [k for k in r if k != "run" and k not in keys]
    with open(out / "results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["run", *keys], restval="")
        w.writeheader()
        w.writerows(rows)

    cols = [("VCTRL@rst", "vctrl_reset", "{:.3f}"), ("t_lock_us", "post_t_lock_us", "{:.1f}"), ("f_out MHz", "post_f_out_mhz", "{:.4f}"),
            ("VCO@rst MHz", "f_vco_rst_mhz", "{:.1f}"), ("VCO end MHz", "f_vco_end_mhz", "{:.1f}"),
            ("phase ns", "post_phase_mean_ns", "{:+.2f}"), ("jit rms ns", "post_phase_rms_ns", "{:.2f}"),
            ("LOCK high", "post_lock_high_frac", "{:.3f}"), ("VPAD V", "post_vpad_mean", "{:.3f}"),
            ("relock us", "post_relock_us_0", "{:.1f}"), ("spur dBc", "post_spur_dbc", "{:.1f}")]
    lines = [f"{'run':<16}" + "".join(f"{h:>12}" for h, _, _ in cols)]
    for r in rows:
        cells = []
        for _, k, fmt in cols:
            v = r.get(k)
            cells.append(f"{fmt.format(v):>12}" if isinstance(v, float) and v == v else f"{'-':>12}")
        lines.append(f"{r['run']:<16}" + "".join(cells) + (f"   {r['error']}" if "error" in r else ""))
    notes = []
    if True:
        bad = [r["run"] for r in rows if r.get("vctrl_reset", 0.0) > 1.45]
        if bad:
            notes.append("BIT ORDER REVERSED? VCTRL during reset should be ~0.98 V (code 64) but is "
                         "~1.95 V (code 1) in: " + ", ".join(bad) + ". Switch the bit order: make BIT_ORDER=lsb (or msb), --bit-order for the scripts.")
    lines.append("")
    lines.append("VCTRL@rst: VCTRL just before reset release; code 64 -> ~0.98 V. "
                 "VCO MHz: measured on VOUT (typical, code 64: ~66 MHz; locked: 80 MHz). "
                 "relock us: -1 = LOCK never dropped.")
    lines += notes
    summary = "\n".join(lines)
    (out / "summary.txt").write_text(summary + "\n")
    print(summary)
    print(f"\nresults: {out / 'results.csv'}")
    if a.check:
        fails = []
        for r in rows:
            f = r.get("post_f_out_mhz", float("nan"))
            if not (5 < f < 15):
                fv = r.get("f_vco_end_mhz", float("nan"))
                pp = r.get("vout_pp", float("nan"))
                if not (fv == fv) or pp < 1.0:
                    why = (f"VCO not oscillating (VOUT swing {pp:.2f} V at the end): "
                           "check the 'Initial Transient Solution' ring nodes in ngspice.log")
                else:
                    why = (f"VCO runs at {fv:.1f} MHz but CLK_OUT is dead: VOUT is not reaching "
                           "vco_clk inside the digital model (adc_bridge / d_cosim port order)")
                fails.append(f"{r['run']}: CLK_OUT {f} MHz, {why}")
            if not (0.8 < r.get("vctrl_reset", float("nan")) < 1.15):
                fails.append(f"{r['run']}: VCTRL during reset {r.get('vctrl_reset')} V (expect ~0.98)")
        if fails:
            sys.exit("CHECK FAILED: " + "; ".join(fails))
        print("check passed")


if __name__ == "__main__":
    main()
