# GF180-PLL full-chip co-simulation

Run from the repo root. Outputs go to `cosim/out/`.

## Commands

| Command | What it does | Output |
|---|---|---|
| `make -C cosim check-tools` | Checks that ngspice, Verilator (or Icarus), numpy and the PDK are present | screen |
| `make -C cosim build` | Compiles the `pll_digital` RTL for ngspice | `cosim/out/build/` |
| `make -C cosim smoke` | 20 µs run at tt. Fails unless CLK_OUT runs at 5–15 MHz and VCTRL during reset is ≈ 0.98 V | `cosim/out/smoke/summary.txt` |
| `make -C cosim runs` | The 11 full runs (below) | `cosim/out/runs/summary.txt` |
| `make -C cosim mc` | Monte Carlo: 50 random chips at 3.0 V, 85 °C | `cosim/out/mc/summary.txt` |
| `make -C cosim all` | `smoke`, `runs` and `mc` | all of the above |
| `make -C cosim help` | Lists targets and knob values | screen |
| `make -C cosim clean` | Deletes `cosim/out/` | |

`runs` and `mc` start with `smoke` and `build`, so `make -C cosim all` is enough on a fresh checkout. A finished stage is skipped on the next `make` unless the RTL, the analog netlist or the scripts changed.

## The runs

| Run | Conditions | Pass if |
|---|---|---|
| `lock_tt` | tt, 3.3 V, 27 °C, KP 0, KI 1, 130 µs | lock < 100 µs, CLK_OUT 10.000 MHz, LOCK high = 1.000 |
| `lock_tt_noprobe` | same, OL_EN low | same; VPAD ≈ 0 V |
| `ss_hot` | ss, 3.0 V, 85 °C | same as `lock_tt` |
| `ff_cold` | ff, 3.6 V, −40 °C | same as `lock_tt` |
| `gain_00`, `gain_02`, `gain_20`, `gain_22` | tt, (KP, KI) corners | lock < 100 µs |
| `reset` | tt, rst_n low for 1 µs at 100 µs | LOCK drops, re-locks < 100 µs |
| `supply_step` | tt, VDD 3.3 → 3.1 V at 100 µs | LOCK holds or re-locks < 100 µs |
| `spectrum` | tt, 200 µs, FFT of the last 100 µs | spur level (dBc) |

`summary.txt` columns: VCTRL@rst (≈ 0.98 V), t_lock_us, f_out MHz, phase ns, jit rms ns, LOCK high, VPAD V, relock us (−1 = LOCK never dropped), spur dBc. Each run's folder keeps `tb.spice`, `ngspice.log`, `wave.txt` and `post.log`.

`mc` gives the mean, σ, min and max of the same numbers over the 50 chips.

## Knobs

Set on the command line, e.g. `make -C cosim runs JOBS=4`. A finished stage is not rerun when a knob changes: delete its folder under `cosim/out/` first, or run `make -C cosim clean`.

| Knob | Default | Meaning |
|---|---|---|
| `JOBS` | nproc | parallel runs |
| `N_MC` | 50 | Monte Carlo chips |
| `MC_VDD`, `MC_TEMP` | 3.0, 85 | Monte Carlo supply (V) and temperature (°C) |
| `ARES` | 1 | poly-resistor mismatch in the Monte Carlo, %·µm |
| `ENGINE` | verilator | or `icarus` |
| `BIT_ORDER` | msb | use `lsb` if `smoke` reports the bit order reversed |
| `VLNGGEN_ARGS` | empty | e.g. `"-- -Wno-fatal"` if Verilator stops on warnings |
| `PDK_ROOT`, `PDK` | `/usr/local/share/pdk`, `gf180mcuD` | PDK location |

## If something fails

- **`smoke` says the bit order is reversed** (VCTRL during reset ≈ 1.95 V): `make -C cosim clean && make -C cosim smoke BIT_ORDER=lsb`
- **`build` fails on Verilator warnings:** `make -C cosim build VLNGGEN_ARGS="-- -Wno-fatal"`
- **`mc` warns every chip came out identical:** the random seed isn't taking effect; check `cosim/out/mc/runs/seed1/tb.log`.
- **Any run fails:** read its `ngspice.log` in the run's folder.
