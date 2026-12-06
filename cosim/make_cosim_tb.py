#!/usr/bin/env python3
"""Build a mixed-signal co-simulation testbench: post-layout pll_analog in SPICE,
pll_digital RTL inside ngspice through the d_cosim code model.

  SPICE side  : analog/mag/pll_analog_pex.spice (DAC, VCO, TG, 126k resistor), real loads
  Event side  : src/pll_digital.v and its blocks, compiled by Verilator (ngspice vlnggen)
                or by Icarus Verilog (needs an Icarus built with --enable-libvvp)
  Bridges     : adc_bridge for clk, rst_n, KP/KI, VOUT -> digital
                dac_bridge for code[6:0] -> DAC b[6:0], CLK_OUT, LOCK

The digital block is ideal RTL (no post-layout gate delays; static timing signs that off),
so a 130 us lock costs about what the analog block alone costs: minutes, not hours.

Prints MC name = value results (lock time, CLK_OUT frequency, VPAD) and writes wave.txt, plus a self-check of the
d_cosim bit order: during reset the code is 64 (only b[6] high), so VCTRL must be ~0.98 V.
~1.95 V means the vector bits are connected in reverse: use the other --bit-order.

Examples:
  python3 make_cosim_tb.py --pex analog/mag/pll_analog_pex.spice --digital out/cosim/pll_digital.so -o lock_tt.spice
  python3 make_cosim_tb.py --pex ... --digital out/cosim/pll_digital --engine icarus -o lock_tt.spice
  python3 make_cosim_tb.py --pex ... --digital ... --mc --res-mismatch --vdd 3.0 --temp 85 -o cosim_mc.spice.tmpl
"""
import argparse
import re
import sys
from pathlib import Path

DEFAULT_PDK = "/usr/local/share/pdk/gf180mcuD/libs.tech/ngspice"
RELEASE = 2e-6     # rst_n released at 2 us (long enough for the bit-order check during reset)


def si(s):
    m = re.fullmatch(r"([\d.eE+-]+)([munpf]?)", str(s).strip())
    if not m:
        raise argparse.ArgumentTypeError(f"bad value {s}")
    return float(m.group(1)) * {"": 1, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "f": 1e-15}[m.group(2)]


def analog_ports(text):
    m = re.search(r"^\.subckt\s+pll_analog\s+(.*(?:\n\+.*)*)", text, re.M | re.I)
    if not m:
        raise SystemExit("no .subckt pll_analog in the netlist")
    return m.group(1).replace("\n+", " ").split()


RES_MODELS = ("ppolyf_u_1k", "ppolyf_u")


def add_res_mismatch(pex_text):
    """Give every 3-terminal poly resistor its own random mismatch (the PDK models have none).

    sigma(dR/R) = ares_pct_um[%*um] / sqrt(W*L[um^2]), gated by sw_stat_mismatch.
    """
    count, out = 0, []
    for line in pex_text.splitlines():
        for model in RES_MODELS:
            new, n = re.subn(rf"^(X\S+\s+\S+\s+\S+\s+\S+\s+){model}(\s)", rf"\g<1>{model}_mm\2", line)
            if n:
                line, count = new, count + n
                break
        out.append(line)
    wrappers = ["", "* ---- added: per-instance poly resistor mismatch ----"]
    for model in RES_MODELS:
        wrappers += [
            f".subckt {model}_mm 1 2 3 r_width=1e-6 r_length=1e-6",
            ".param sig_r='ares_pct_um*1e-8/sqrt(r_width*r_length)'",
            ".param mm_r=agauss(0, sig_r, 1)",
            f"X1 1 2 3 {model} r_width=r_width r_length='r_length*(1+mm_r*sw_stat_mismatch)'",
            f".ends {model}_mm",
        ]
    return "\n".join(out) + "\n" + "\n".join(wrappers) + "\n", count


def prepare_analog(pex, res_mismatch=False, outdir=None):
    pex = Path(pex).resolve()
    text = pex.read_text()
    ports = analog_ports(text)
    if not res_mismatch:
        return pex, ports
    text, n = add_res_mismatch(text)
    out = Path(outdir or pex.parent) / f"{pex.stem}_mm.spice"
    out.write_text(text)
    print(f"wrapped {n} poly resistors with mismatch -> {out}")
    return out.resolve(), ports


def port_order(digital, engine, decl_in, decl_out):
    """d_cosim connects ports in the order the compiled model lists them, which is not
    always the Verilog declaration order: Verilator puts 1-bit ports first
    (clk, rst_n, vco_clk, kp_sel, ki_sel). vlnggen writes that order to inputs.h and
    outputs.h in <name>_obj_dir next to the .so, so read it from there."""
    if engine != "verilator":
        return decl_in, decl_out
    obj = Path(digital).with_name(Path(digital).stem + "_obj_dir")
    fi, fo = obj / "inputs.h", obj / "outputs.h"
    if not (fi.exists() and fo.exists()):
        print(f"warning: {fi} not found; assuming declaration order {decl_in} / {decl_out}. "
              "Check it against inputs.h after the build.", file=sys.stderr)
        return decl_in, decl_out
    rd = lambda f: re.findall(r"VL_DATA\(\s*\d+\s*,\s*(\w+)", f.read_text())
    got_in, got_out = rd(fi), rd(fo)
    if sorted(got_in) != sorted(decl_in) or sorted(got_out) != sorted(decl_out):
        raise SystemExit(f"pll_digital ports in {obj} are {got_in} / {got_out}, "
                         f"expected {decl_in} / {decl_out}: rebuild (make clean build)")
    return got_in, got_out


def make_cosim_tb(netlist, ports, digital, *, engine="verilator", bit_order="msb", pdk=DEFAULT_PDK,
                  corner="typical", mc=False, vdd=3.3, temp=27, kp=0, ki=1, ol_en=1,
                  tstop=130e-6, tmax=None, rst_pulse=None, vdd_step=None, title="", fft=None):
    """fft=(wait, segment): also write spectrum.txt, the averaged spectrum of VOUT. It starts
    `wait` after LOCK rises (or 150 us before tstop if LOCK never rises) and averages Hann
    segments of length `segment` with 50 % overlap up to tstop."""
    fixed = {"VDD": "vdd", "VSS": "0", "ol_en": "ol_en", "vpad": "vpad", "VOUT": "vout"}
    fixed.update({f"b[{k}]": f"b{k}" for k in range(7)})
    missing = [p for p in fixed if p not in ports]
    if missing:
        raise SystemExit(f"pll_analog ports missing from the netlist: {missing}")
    nodes, extra = [], []
    for p in ports:
        if p in fixed:
            nodes.append(fixed[p])
        elif p.lower() == "vsubs":
            nodes.append("0")
        else:
            n = "nc_" + re.sub(r"\W", "_", p)
            nodes.append(n)
            extra.append(f"R{n} {n} 0 1e9")

    if mc:
        models = (".option seed=@@SEED@@\n"
                  ".param sw_stat_global=@@GLOBAL@@ sw_stat_mismatch=@@MISMATCH@@\n"
                  "+ mc_skew=3 res_mc_skew=3 cap_mc_skew=3 fnoicor=0\n"
                  ".param ares_pct_um=@@ARES@@\n"
                  f".lib {pdk}/sm141064.ngspice statistical\n"
                  f".lib {pdk}/sm141064.ngspice res_statistical\n")
    else:
        res = "res_typical" if corner in ("typical", "sf", "fs") else f"res_{corner}"
        models = ("* Mismatch off: a clean corner (design.ngspice would turn it on)\n"
                  ".param sw_stat_global=0 sw_stat_mismatch=0\n"
                  "+ mc_skew=3 res_mc_skew=3 cap_mc_skew=3 fnoicor=0\n"
                  ".param ares_pct_um=0\n"
                  f".lib {pdk}/sm141064.ngspice {corner}\n"
                  f".lib {pdk}/sm141064.ngspice {res}\n")

    if engine == "verilator":
        dmodel = f'.model dut d_cosim simulation="{digital}"'
    else:
        dmodel = f'.model dut d_cosim simulation="ivlng" sim_args=["{digital}"]'

    def vec(name, width):          # d_cosim connects vector bits MSB first (ngspice examples)
        bits = [f"{name}{k}" for k in range(width)]
        return list(reversed(bits)) if bit_order == "msb" else bits

    # digital port -> (event nodes, analog nodes)
    ins = {"clk": (["d_clk"], ["clk"]), "rst_n": (["d_rst"], ["rst_n"]),
           "kp_sel": (vec("d_kp", 2), [n[2:] for n in vec("d_kp", 2)]),
           "ki_sel": (vec("d_ki", 2), [n[2:] for n in vec("d_ki", 2)]),
           "vco_clk": (["d_vco"], ["vout"])}
    outs = {"code": (vec("d_c", 7), [n.replace("d_c", "b") for n in vec("d_c", 7)]),
            "clk_out": (["d_clkout"], ["clk_out"]), "lock": (["d_lock"], ["lock"])}
    in_order, out_order = port_order(digital, engine, list(ins), list(outs))
    d_in = [n for p in in_order for n in ins[p][0]]
    a_in = [n for p in in_order for n in ins[p][1]]
    d_out = [n for p in out_order for n in outs[p][0]]
    a_out = [n for p in out_order for n in outs[p][1]]

    # Constant supply and an .ic kick on the 5-stage ring, as in the pll_analog corner
    # testbenches: a noise-free simulation can leave a ring at its midpoint otherwise.
    if vdd_step:
        t_s, v_s = vdd_step
        vdd_src = f"Vdd vdd 0 PWL(0 {vdd} {t_s:.6g} {vdd} {t_s + 10e-9:.6g} {v_s})"
    else:
        vdd_src = f"Vdd vdd 0 {vdd}"
    kick = (f".ic v(xana.vco_0_vco_stage_1_in)=0 v(xana.vco_0_vco_stage_2_in)={vdd} "
            f"v(xana.vco_0_vco_stage_3_in)=0 v(xana.vco_0_vco_stage_4_in)={vdd} v(xana.vco_0_vco_buf_0_a)=0\n"
            f".ic v(xana.xvco_0.vco_stage_1_in)=0 v(xana.xvco_0.vco_stage_2_in)={vdd} "
            f"v(xana.xvco_0.vco_stage_3_in)=0 v(xana.xvco_0.vco_stage_4_in)={vdd} v(xana.xvco_0.vco_buf_0_a)=0\n"
            f".ic v(xana.vco_0/vco_stage_1/in)=0 v(xana.vco_0/vco_stage_2/in)={vdd} "
            f"v(xana.vco_0/vco_stage_3/in)=0 v(xana.vco_0/vco_stage_4/in)={vdd} v(xana.vco_0/vco_buf_0/a)=0")
    rst_pwl = f"0 0 {RELEASE:.6g} 0 {RELEASE + 1e-9:.6g} {vdd}"
    if rst_pulse:
        rst_pwl += f" {rst_pulse:.6g} {vdd} {rst_pulse + 1e-9:.6g} 0 {rst_pulse + 1e-6:.6g} 0 {rst_pulse + 1.001e-6:.6g} {vdd}"

    window = min(10e-6, tstop / 2)
    nper = max(1, round(window / 100e-9))
    t1 = max(0.0, tstop - window - 1e-6)
    # Magic 8.3.573 (extraction of 2026-12-05) writes sub-cell node names with "/" (vco_0/VCTRL).
    # The extraction of 2026-11-29 used "_" (vco_0_VCTRL). The .ic lines above cover both.
    slash = "vco_0/VCTRL" in Path(netlist).read_text()
    vctrl = "v(xana.vco_0/vctrl)" if slash else "v(xana.vco_0_vctrl)"
    saves = ["v(clk)", "v(clk_out)", "v(lock)", "v(vpad)", "v(rst_n)", "v(vdd)", vctrl]
    half = vdd / 2 if not vdd_step else min(vdd, vdd_step[1]) / 2
    th = vdd / 2
    # .tran in the netlist and "run" in .control: .option minbreak only reaches a .tran line.
    # Without it, runs past 2^-14 s = 61 us can stop with "Timestep too small" (seen in other decks).
    tran = f".tran 100p {tstop:.6g}" + (f" 0 {tmax:.6g}" if tmax else "")
    sel_src = lambda on: f"PWL(0 0 100n 0 101n {vdd})" if on else "0"
    # VCO diagnostics straight from VOUT (kept out of wave.txt to keep it small):
    # free-running frequency during reset (code 64) and at the end, plus the VOUT swing.
    # They tell "VCO dead" apart from "VCO runs but the digital never sees it".
    vco_rst_td = max(0.0, RELEASE - 0.6e-6)   # after the DAC has settled from power-up
    vco_end_td = max(0.0, tstop - 2e-6)

    fft_block = ""
    if fft:
        wait, seg = fft
        fft_block = f"""* ---- VOUT spectrum: from {wait * 1e6:g} us after LOCK rises to the end, {seg * 1e6:g} us Hann segments, 50 % overlap ----
let t_fft_lock = {max(0.0, tstop - 150e-6 - wait):.6g}
meas tran t_fft_lock when v(lock)={half:.4g} rise=1
let t_fft = t_fft_lock + {wait:.6g}
let t_fft_us = t_fft*1e6
echo MC fft_start_us = $&t_fft_us
set tp = $curplot
set specwindow=hanning
linearize v(vout)
set lp = $curplot
let dt = time[1] - time[0]
let nhalf = floor({seg:.6g}/dt/2 + 0.5)
let nseg = 2*nhalf
let iskip = ceil(({{$tp}}.t_fft - time[0])/dt)
let nwin = floor((length(time) - iskip)/nhalf) - 1
set nwin = $&nwin
set k = 0
repeat $nwin
  setplot $lp
  let i1 = iskip + $k*nhalf
  let i2 = i1 + nseg - 1
  setplot new
  let time = {{$lp}}.time[{{$lp}}.i1,{{$lp}}.i2]
  let vco = {{$lp}}.v(vout)[{{$lp}}.i1,{{$lp}}.i2]
  setscale time
  fft vco
  if $k = 0
    set sp = $curplot
    let psum = mag(vco)^2
  else
    let {{$sp}}.psum = {{$sp}}.psum + mag(vco)^2
  end
  let kk = $k + 1
  set k = $&kk
end
setplot $sp
let mag_avg = db(sqrt(psum/$k))
wrdata spectrum.txt mag_avg
echo MC fft_segments = $k
"""

    inst, cur = [], "Xana"
    for n in nodes:
        if len(cur) + len(n) > 90:
            inst.append(cur)
            cur = "+"
        cur += " " + n
    inst.append(cur + " pll_analog")

    return f"""* Co-simulation: post-layout pll_analog (SPICE) + pll_digital RTL ({engine}) {title}
* {'Monte Carlo' if mc else 'corner ' + corner}, VDD {vdd} V, {temp} C, KP_SEL {kp}, KI_SEL {ki}, OL_EN {1 if ol_en else 0}
* reset pulse: {rst_pulse or 'none'}, VDD step: {vdd_step or 'none'}, bit order: {bit_order}
.temp {temp}
{models}.include {netlist}
.global vsubs
Vsubtie vsubs 0 0

{vdd_src}
Vclk clk 0 PULSE(0 {vdd} 0 1n 1n 49n 100n)
Vrst rst_n 0 PWL({rst_pwl})
* KP_SEL / KI_SEL bits that are 1 rise at 100 ns, not at 0. In ngspice 42 and 43, d_cosim reads
* a 2-bit input of 2 as 0 when both bits are set at time 0 (verilator_shim.cpp: "&=" without "~").
Vkp0 kp0 0 {sel_src(kp & 1)}
Vkp1 kp1 0 {sel_src(kp & 2)}
Vki0 ki0 0 {sel_src(ki & 1)}
Vki1 ki1 0 {sel_src(ki & 2)}
* OL_EN (ui_in[0]) drives the TG between VCTRL and ua[0] directly
Vol ol_en 0 {vdd if ol_en else 0}

* ---- analog block, post-layout ----
{chr(10).join(inst)}
{chr(10).join(extra)}
* Start the ring (both node-naming styles, as in the corner testbenches)
{kick}
* VCO output into the digital clock input, ua[0] probe load
Cvout vout 0 10f
Rpad vpad 0 10Meg
Cpad vpad 0 15p

* ---- digital block: pll_digital RTL inside ngspice ----
* Port order as the compiled model lists it: {' '.join(in_order)} / {' '.join(out_order)}
Aadc [{' '.join(a_in)}] [{' '.join(d_in)}] to_digital
.model to_digital adc_bridge(in_low={th - 0.01:.4g} in_high={th + 0.01:.4g} rise_delay=1p fall_delay=1p)
Adig [{' '.join(d_in)}] [{' '.join(d_out)}] null dut
{dmodel}
Adac [{' '.join(d_out)}] [{' '.join(a_out)}] to_analog
* Digital outputs swing 0..{vdd} V (a VDD step does not change this level)
.model to_analog dac_bridge(out_low=0 out_high={vdd} out_undef={vdd / 2} t_rise=50p t_fall=50p)
Cload_clkout clk_out 0 5p
Cload_lock lock 0 5p

.option minbreak=1e-15
{tran}
.control
set wr_singlescale
set wr_vecnames
save {' '.join(saves)} v(vout)
run
wrdata wave.txt {' '.join(saves)}
meas tran vctrl_reset find {vctrl} at={RELEASE - 0.1e-6:.6g}
meas tran t_lock when v(lock)={half:.4g} rise=1
meas tran t_a when v(clk_out)={half:.4g} rise=1 td={t1:.6g}
meas tran t_b when v(clk_out)={half:.4g} rise={nper + 1} td={t1:.6g}
meas tran vpad_avg avg v(vpad) from={tstop - window:.6g} to={tstop:.6g}
let f_clk_out = {nper}/(t_b-t_a)/1e6
let t_lock_us = (t_lock-{RELEASE:.6g})*1e6
echo MC vctrl_reset = $&vctrl_reset
echo MC t_lock_us = $&t_lock_us
echo MC f_clk_out_mhz = $&f_clk_out
echo MC vpad_avg = $&vpad_avg
meas tran tv_a when v(vout)={th:.4g} rise=1 td={vco_rst_td:.6g}
meas tran tv_b when v(vout)={th:.4g} rise=21 td={vco_rst_td:.6g}
let f_vco_rst = 20/(tv_b-tv_a)/1e6
echo MC f_vco_rst_mhz = $&f_vco_rst
meas tran tv_c when v(vout)={half:.4g} rise=1 td={vco_end_td:.6g}
meas tran tv_d when v(vout)={half:.4g} rise=21 td={vco_end_td:.6g}
let f_vco_end = 20/(tv_d-tv_c)/1e6
echo MC f_vco_end_mhz = $&f_vco_end
meas tran vout_pp pp v(vout) from={vco_end_td:.6g} to={tstop:.6g}
echo MC vout_pp = $&vout_pp
{fft_block}.endc
.end
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pex", required=True, help="analog/mag/pll_analog_pex.spice")
    ap.add_argument("--digital", required=True,
                    help="compiled pll_digital: the .so from vlnggen, or the iverilog output (engine icarus)")
    ap.add_argument("--engine", default="verilator", choices=["verilator", "icarus"])
    ap.add_argument("--bit-order", default="msb", choices=["msb", "lsb"])
    ap.add_argument("--pdk", default=DEFAULT_PDK)
    ap.add_argument("-o", "--out", default="tb_cosim.spice")
    ap.add_argument("--corner", default="typical", choices=["typical", "ss", "ff", "sf", "fs"])
    ap.add_argument("--mc", action="store_true")
    ap.add_argument("--res-mismatch", action="store_true")
    ap.add_argument("--vdd", type=float, default=3.3)
    ap.add_argument("--temp", type=float, default=27)
    ap.add_argument("--kp", type=int, default=0, choices=range(4))
    ap.add_argument("--ki", type=int, default=1, choices=range(4))
    ap.add_argument("--ol-en", type=int, default=1, choices=(0, 1))
    ap.add_argument("--tstop", type=si, default=si("130u"))
    ap.add_argument("--tmax", type=si, help="max time step (default: ngspice chooses)")
    ap.add_argument("--rst-pulse", type=si)
    ap.add_argument("--vdd-step", help="TIME:VOLTS, e.g. 100u:3.1")
    ap.add_argument("--fft-wait", type=si, help="also write spectrum.txt (VOUT), starting this long after LOCK rises")
    ap.add_argument("--fft-seg", type=si, default=si("10u"), help="FFT segment length (default 10u)")
    a = ap.parse_args()

    step = None
    if a.vdd_step:
        t, v = a.vdd_step.split(":")
        step = (si(t), float(v))
    netlist, ports = prepare_analog(a.pex, a.res_mismatch, Path(a.out).resolve().parent)
    tb = make_cosim_tb(netlist, ports, Path(a.digital).resolve(), engine=a.engine, bit_order=a.bit_order,
                       pdk=a.pdk, corner=a.corner, mc=a.mc, vdd=a.vdd, temp=a.temp, kp=a.kp, ki=a.ki,
                       ol_en=a.ol_en, tstop=a.tstop, tmax=a.tmax, rst_pulse=a.rst_pulse, vdd_step=step,
                       fft=(a.fft_wait, a.fft_seg) if a.fft_wait else None)
    Path(a.out).write_text(tb)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
