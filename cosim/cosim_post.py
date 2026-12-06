#!/usr/bin/env python3
"""Post-process a co-simulation run (wave.txt written by the make_cosim_tb.py testbench).

Prints "MC <name> = <value>" lines (mc_run.py and run_cosim.py collect them):
  t_lock_us        first LOCK rise after reset release, from release
  f_out_mhz        CLK_OUT frequency over the last window (should be 10.000)
  phase_mean_ns    static phase offset: CLK_OUT rise minus nearest clk rise, mean
  phase_rms_ns     phase jitter (std of that offset)
  phase_pp_ns      phase wander, peak to peak
  per_jit_rms_ps   CLK_OUT period jitter (std of periods)
  lock_high_frac   fraction of the window with LOCK high (1.0 = never dropped)
  vpad_mean, vpad_pp   ua[0] average and ripple in the window
  for each --event T: drop_us_<i> (LOCK fall after T, from T; -1 = never fell)
                      relock_us_<i> (LOCK rise after that, from T)
  with --fft: spur_dbc (largest CLK_OUT spur within +/-2 MHz of 10 MHz, 50 kHz guard)

Usage: python3 cosim_post.py wave.txt [--window 10u] [--event 100u] [--fft]
"""
import argparse
import math
import sys

import numpy as np

# np.trapezoid is numpy >= 2.0; older numpy only has np.trapz
_trapz = getattr(np, "trapezoid", None) or np.trapz


def si(s):
    s = str(s).strip()
    mult = {"m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12}
    return float(s[:-1]) * mult[s[-1]] if s[-1] in mult else float(s)


def load(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            t = line.split()
            if not t:
                continue
            try:
                rows.append([float(x) for x in t])
            except ValueError:
                continue          # header line(s)
    a = np.array(rows)
    if a.ndim != 2 or a.shape[1] < 7:
        sys.exit(f"{path}: expected columns time clk clk_out lock vpad rst_n vdd, got shape {a.shape}")
    return a


def crossings(t, v, thr, rising=True):
    """Times where v crosses thr (thr may be an array), linear interpolation."""
    d = v - thr
    if rising:
        idx = np.nonzero((d[:-1] < 0) & (d[1:] >= 0))[0]
    else:
        idx = np.nonzero((d[:-1] > 0) & (d[1:] <= 0))[0]
    frac = d[idx] / (d[idx] - d[idx + 1])
    return t[idx] + frac * (t[idx + 1] - t[idx])


def first_after(times, t0):
    sel = times[times > t0]
    return sel[0] if len(sel) else None


def emit(name, value):
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        print(f"MC {name} = nan")
    else:
        print(f"MC {name} = {value:.6g}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wave")
    ap.add_argument("--window", type=si, default=10e-6, help="steady-state window at the end")
    ap.add_argument("--event", type=si, action="append", default=[],
                    help="time of a disturbance (reset pulse, supply step); repeatable")
    ap.add_argument("--fft", action="store_true")
    a = ap.parse_args()

    d = load(a.wave)
    t, clk, out, lock, vpad, rst, vdd = (d[:, i] for i in range(7))
    thr = vdd / 2
    tstop = t[-1]
    win0 = tstop - min(a.window, tstop / 2)

    rst_rise = crossings(t, rst, thr, True)
    release = first_after(rst_rise, 0.0)
    lock_r = crossings(t, lock, thr, True)
    lock_f = crossings(t, lock, thr, False)
    if release is not None:
        tl = first_after(lock_r, release)
        emit("t_lock_us", (tl - release) * 1e6 if tl is not None else -1.0)
    else:
        emit("t_lock_us", None)

    ref = crossings(t, clk, thr, True)
    edges = crossings(t, out, thr, True)
    ref_w = ref[ref >= win0 - 100e-9]
    out_w = edges[edges >= win0]
    if len(out_w) >= 3 and len(ref_w) >= 2:
        emit("f_out_mhz", (len(out_w) - 1) / (out_w[-1] - out_w[0]) / 1e6)
        j = np.clip(np.searchsorted(ref_w, out_w), 1, len(ref_w) - 1)
        near = np.where(np.abs(out_w - ref_w[j - 1]) < np.abs(out_w - ref_w[j]), ref_w[j - 1], ref_w[j])
        ph = (out_w - near) * 1e9
        emit("phase_mean_ns", float(ph.mean()))
        emit("phase_rms_ns", float(ph.std()))
        emit("phase_pp_ns", float(ph.max() - ph.min()))
        emit("per_jit_rms_ps", float(np.diff(out_w).std() * 1e12))
    else:
        for n in ("f_out_mhz", "phase_mean_ns", "phase_rms_ns", "phase_pp_ns", "per_jit_rms_ps"):
            emit(n, None)

    m = t >= win0
    tw = t[m]
    if len(tw) > 1:
        dt = np.diff(tw)
        high = (lock[m][:-1] > thr[m][:-1])
        emit("lock_high_frac", float((dt * high).sum() / dt.sum()))
        emit("vpad_mean", float(_trapz(vpad[m], tw) / (tw[-1] - tw[0])))
        emit("vpad_pp", float(vpad[m].max() - vpad[m].min()))

    for i, te in enumerate(a.event):
        tf = first_after(lock_f, te)
        emit(f"drop_us_{i}", (tf - te) * 1e6 if tf is not None else -1.0)
        tr = first_after(lock_r, tf if tf is not None else te)
        emit(f"relock_us_{i}", (tr - te) * 1e6 if tr is not None else -1.0)

    if a.fft:
        fs = 20e9
        tu = np.arange(win0, tstop, 1 / fs)
        x = np.interp(tu, t, out - thr)
        x = (x - x.mean()) * np.hanning(len(x))
        spec = np.abs(np.fft.rfft(x))
        f = np.fft.rfftfreq(len(x), 1 / fs)
        band = (f > 8e6) & (f < 12e6)
        k = np.argmax(np.where(band, spec, 0))
        fc = f[k]
        side = (np.abs(f - fc) > 50e3) & (np.abs(f - fc) < 2e6)
        emit("carrier_mhz", fc / 1e6)
        emit("spur_dbc", 20 * math.log10(spec[side].max() / spec[k]) if side.any() else None)


if __name__ == "__main__":
    main()
