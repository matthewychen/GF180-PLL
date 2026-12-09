# Presilicon Simulations

We tested different parts of the design separately and then brought them together:
1. each analog block separately (DAC and VCO), 
2. the analog blocks together, 
3. the digital feedback loop,
4. the full loop (RTL and analog).

We did this at process corners tt (typical), ss (slow) and ff (fast) at  27C and 3.3 V supply. For some tests I also tested a worst case: ss at 85C and 3.0 V supply.

### VCO

We started with the ring-oscillator VCO alone in xschem and swept the control voltage to find output frequency. It seems to be robust across our desired 0-2V range, locking at ~1V as desired.

First I did xschem tests. After drawing the layout we extracted it with Magic, wire capacitance included, and ran it again. The layout version is 10 to 14% slower (I think because of the extra wire capacitance), but 80 MHz is still roughly in middle of range.

![VCO frequency vs control voltage](images/test_vco.png)

### DAC

Linearity across the VCO is the most important thing here and we observe this.

Hugh checked the DAC on its own, and we checked it again inside the extracted analog block. The output falls in a straight line from 1.96 V at code 0 to 0 V at code 127, about 15.5 mV per code. The output is set by resistor ratios, so tt, ss and ff give the same line (no transistor effect).

![DAC output vs code](images/test_dac.png)

### Analog Block (DAC + VCO)

Next, we extracted the combined block (`pll_analog`) and swept every DAC code at each corner. 80 MHz is reached at code 60 (ff), 79 (tt) and 96 (ss, and ss at 85C and 3.0 V), so the loop has room to lock at every corner. The VCO tops out at 151 MHz (ff, code 127), which sets the max speed the digital block has to handle. 

The numbers are in `analog/mag/pll_analog_corners.txt` and `analog/mag/pll_analog_ss85.txt`.

![Frequency vs code at four corners](images/test_analog_block.png)

### Full Loop (schematic level)

Before layout we ran the whole loop in ngspice. The DAC and VCO are transistor level, and the digital Verilog through ngspice's Digital co-simulation (`xschem/pll_dac/tb_pll7_ol.sch`). Initially these runs showed spurious tones about 0.8 MHz either side of 80 MHz. 

To address this, Matthew changed the filter by applying 4 fixes (fractional code capture, reduce Kp, dithering, update on the falling clock edge). The strongest tone dropped by 11 to 21 dB, and the timing wobble of the VCO edges went down by 2.6 to 4 times. Great success!

![Old vs new filter, schematic level](images/test_loop_schematic.png)

### Full Loop (after layout) with different settings and process permutations

We then repeated the loop test with the extracted analog block (in `cosim/`). We ran tt, ss and ff, different gain settings, a reset in the middle of a run, and a supply drop from 3.3 V to 3.1 V. Every run locked in 45 to 85 µs except one gain setting, KP_SEL 0 with KI_SEL 2, which never settles. After the reset the loop locked again in 56 µs, and the supply drop did not make LOCK fall. The slow-hot case needs about 50 µs after LOCK to settle fully, so we ran it for 300 µs.

![Post-layout runs](images/test_cosim_runs.png)

We also compared the VCO spectrum from 50 µs after lock to the end of a 300 µs run,with both the old and the new filter. The new oine removes the tall tones next to 80 MHz. With the analog pin on, the strongest one goes from −7 dBc to −25 dBc.

![VCO spectrum, old vs new filter](images/test_cosim_spectrum.png)

### Verilog Simulation

For testing the Digital components more quickly than doing a full analog sim, we have Verilog testbenches (`test/tb_pll_closed_loop.v`) where the DAC and VCO are a lookup table taken from the extracted analog block. It runs every KP_SEL and KI_SEL setting at each corner, plus a VCO response sweep with the VCO from 34% slower to 34% faster. All cases lock with no false LOCK assertion.

![Behavioural loop](images/test_behavioural.png)

Each digital block also has its own unit testbench (`tb_fb_divider`, `tb_pi_filter`, `tb_freq_acq`, `tb_lock_detector`, `tb_phase_detector`). Everything runs with `bash test/run_unit_tests.sh`, which CI also runs on every push.

![Re-lock across corners](images/waves_corners.png)

Three acquisitions back to back (KP_SEL 0, KI_SEL 0), with the VCO model switched from tt to ss to ff. Each time LOCK drops, the code moves to the value that gives 80 MHz at that corner (higher for ss, lower for ff), and LOCK comes back.

### Digital Hardening

Gabe hardened the digital block (`pll_digital`) with LibreLane as a 300 x 140 um macro. Its pins sit on the top edge, facing the TT pins, and on the bottom edge, facing the analog block, so the top-level wires are short and don't cross.

| Item | Result |
|---|---|
| Libraries | gf180mcu_fd_sc_mcu7t5v0, 3.3 V corners (tt 3.3 V, ss 3.0 V 125 C, ff 3.6 V -40 C) |
| Routing layers | Metal1 to Metal4 (Metal5 is reserved by Tiny Tapeout) |
| Utilization | 68 % |
| Setup / hold slack | +0.58 ns / +0.20 ns, no violations at any corner |
| Static IR drop | 1.22 mV worst case (0.04 % of 3.3 V) |
| DRC / LVS / antenna | Clean |

### Gate-level Netlist Check

After Gabe hardened the digital block, we ran the same digital testbench on the gate-level netlist (`digital/pll_digital/pll_digital.nl.v`) with the GF180 standard-cell models. All 48 cases lock again, and from the same start the code matches the RTL in every cycle. So the logic of the netlist is good and the netlist generation didn't screw up, hooray. 

![Gate level vs RTL](images/test_gate_level.png)

### Long Lock

Flat line means stable means good.

To check that the loop stays locked, we ran 10 ms (100,000 reference cycles) at each corner with four gain settings, on the RTL and on the gate-level netlist. LOCK never dropped, the code stayed within a band of 2 to 4 codes, and the average frequency stayed within 0.03 % of 80 MHz. 

![10 ms lock retention](images/test_long_lock.png)

# Postsilicon Bring-up

Needs a 10 MHz clock source and an oscilloscope to observe CLK_OUT, LOCK and VCTRL.

1. Apply a 10 MHz clock to `clk` and pulse and release `rst_n`.
2. Set the loop gains with `ui_in[5:4]` (KP_SEL) and `ui_in[7:6]` (KI_SEL). Best to use KP_SEL 0 with KI_SEL 0 or 1; all four pins low is fine. Do not use KP_SEL 0 with KI_SEL 2 or 3 as the loop does not lock.
3. Watch `uo_out[1]` (LOCK). It should go high within about 1000 reference cycles (100 µs).
4. Once locked, `uo_out[0]` (CLK_OUT) is a 10 MHz clock that is phase-aligned with `clk`. Compare the two on an oscilloscope to check alignment and jitter.
5. Try different KP_SEL and KI_SEL settings and compare lock time and jitter. Larger KP_SEL settings lock in fewer cycles but dither more.
6. Set `ui_in[0]` (OL_EN) high, then probe `ua[0]` (VCTRL, the DAC output that tunes the VCO) with a high-impedance probe. When the loop is locked it settles to a near-constant voltage, about 0.73 V in simulation at typical conditions. With OL_EN low the pin is not connected.
