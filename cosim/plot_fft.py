#!/usr/bin/env python3
"""Plot the VOUT spectra written by "make fft" (spectrum.txt from make_cosim_tb.py --fft-wait).

    python3 cosim/plot_fft.py cosim/out/fft/fft_on/spectrum.txt cosim/out/fft/fft_off/spectrum.txt -o cosim/out/fft

Writes fft_50_200MHz.png (linear axis, 50 to 200 MHz) and fft_70_90MHz.png (the spurs next to
80 MHz), in dBc: 0 dB is the highest point between 60 and 100 MHz of each spectrum.
Prints the strongest points next to the carrier. Needs numpy; the plots also need matplotlib.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

LABELS = {"fft_on": "analog pin on (OL_EN high)", "fft_off": "analog pin off (OL_EN low)"}
COLORS = ["#257de0", "#f47230", "#2a9d5c", "#8e5bd0"]
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"


def load(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        parts = line.split()
        try:
            rows.append([float(x) for x in parts[:2]])
        except (ValueError, IndexError):
            continue          # header line with the vector names
    a = np.array(rows)
    f, db = a[:, 0], a[:, 1]
    m = (f >= 60e6) & (f <= 100e6)
    ic = np.argmax(np.where(m, db, -np.inf))
    return f, db - db[ic], f[ic]


def spurs(f, dbc, fc, n=3, lo=70e6, hi=90e6, guard=0.25e6):
    m = (f >= lo) & (f <= hi)
    idx = [j for j in np.nonzero(m)[0][1:-1]
           if dbc[j] > dbc[j - 1] and dbc[j] >= dbc[j + 1] and abs(f[j] - fc) > guard]
    return sorted(idx, key=lambda j: -dbc[j])[:n]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spectra", nargs="+", help="spectrum.txt files")
    ap.add_argument("-o", "--out", default=".", help="folder for the PNG files")
    a = ap.parse_args()

    data = []
    for p in a.spectra:
        name = Path(p).resolve().parent.name
        f, dbc, fc = load(p)
        data.append((LABELS.get(name, name), f, dbc, fc))
        top = spurs(f, dbc, fc)
        print(f"{LABELS.get(name, name)}: carrier {fc / 1e6:.3f} MHz, bins {(f[1] - f[0]) / 1e3:.0f} kHz apart")
        for j in top:
            print(f"    {(f[j] - fc) / 1e6:+7.2f} MHz from the carrier: {dbc[j]:6.1f} dBc")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        sys.exit("matplotlib is missing: numbers above only. Install it, e.g. "
                 "~/drcenv/bin/pip install numpy matplotlib, and run this script with ~/drcenv/bin/python")

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for lo, hi, fname, title in ((50e6, 200e6, "fft_50_200MHz.png", "VCO output spectrum, 50 to 200 MHz"),
                                 (70e6, 90e6, "fft_70_90MHz.png", "VCO output spectrum, 70 to 90 MHz")):
        fig, ax = plt.subplots(figsize=(9, 4.2))
        for k, (label, f, dbc, fc) in enumerate(data):
            m = (f >= lo) & (f <= hi)
            ax.plot(f[m] / 1e6, dbc[m], color=COLORS[k % len(COLORS)], lw=1.0, label=label)
        ax.set_xlim(lo / 1e6, hi / 1e6)
        ax.set_ylim(-110, 10)
        ax.set_xlabel("frequency (MHz)", color=TXT)
        ax.set_ylabel("dBc (0 dB = 80 MHz line)", color=TXT)
        ax.set_title(title + " (post-layout analog block, tt, KP_SEL 0, KI_SEL 1)", loc="left", color=TXT, fontsize=10)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=TXT2)
        ax.legend(loc="upper right", frameon=False, labelcolor=TXT)
        fig.tight_layout()
        fig.savefig(out / fname, dpi=160)
        plt.close(fig)
        print(f"wrote {out / fname}")


if __name__ == "__main__":
    main()
