## Overview

Ding-Dong PLL is a Bang-Bang PLL that multiplies a given 10 MHz reference clock up to 80 MHz.

There are five primary blocks:

- **Bang-bang phase-frequency detector:** once per reference cycle, it compares the reference clock with the divided-down VCO clock. It outputs a single bit, `early`, that says whether the VCO edge arrived early (VCO too fast) or late (VCO too slow).
- **Digital PI loop filter:** turns the stream of `early` decisions into a 7-bit control code. The proportional gain (Kp) and integral gain (Ki) each have 4 settings, selected from input pins.
- **7-bit DAC:** converts the 0-127 code to a control voltage between 0 V and ~2V. A higher code gives a lower voltage.
- **Ring-oscillator VCO:** Turns the given voltage into an oscillating clock. It runs at 80 MHz when the loop is locked. Its frequency falls as the control voltage rises. Every DAC code delivers about 1MHz change in output frequency
- **Feedback divider:** divides the VCO clock by 8 and feeds it back to the phase detector. The divided clock is also brought out on `uo_out[0]`.

Other components:

A **frequency-acquisition helper** handles large frequency errors, which the phase detector can't see. Every 32 reference cycles it counts VCO cycles (256 expected at 80 MHz). If the count is outside a certain sensitivity threshold, it nudges the filter's integrator two codes in the right direction. Once the VCO is close, the bang-bang loop finishes the precise lock.

A **lock detector** watches the EARLY stream. While the loop is acquiring frequency, the phase detector makes long runs of identical decisions. Once the loop is locked, the decisions dither back and forth. LOCK goes high after 256 consecutive reference cycles in which 

a) no run of identical decisions was longer than 255 **and** 
b) the VCO cycle count stayed within about 2% of the expected count (256). 

![](images/block_diagram.png)

### Specifications

| Item | Value |
|---|---|
| Supply | 3.3 V |
| Reference clock | 10 MHz on `clk` |
| VCO frequency when locked | 80 MHz |
| VCO range at tt conditions | about 18 to 123 MHz |
| DAC | 7-bit R-2R ladder topology, 1.96 V at code 0 to 0 V at code 127, 15.5 mV per code |
| Frequency step | about 1 MHz per code |
| Loop filter | digital PI, 4 proportional and 4 integral settings |
| Time to lock | about 55 µs typical, under 100 µs at all corners |
| Outputs | CLK_OUT (VCO divided by 8), LOCK, VCTRL on `ua[0]` through 126 kΩ |

### Pinout

| Pin | Name | Use |
|---|---|---|
| `clk` | | 10 MHz ref clk |
| `rst_n` | | Active low reset for digital blocks |
| `ui_in[0]` | OL_EN | Enables VCTRL output on `ua[0]`, otherwise floating |
| `ui_in[5:4]` | KP_SEL | Proportional gain |
| `ui_in[7:6]` | KI_SEL | Integral gain |
| `uo_out[0]` | CLK_OUT | VCO clock divided by 8 (10 MHz when locked) |
| `uo_out[1]` | LOCK | High when the loop is locked |
| `ua[0]` | VCTRL | Control voltage, through 126 kΩ, when OL_EN is high |

All other outputs are tied low.

### KP and KI settings

| KP_SEL | Proportional step | KI_SEL | Integral step |
|---|---|---|---|
| 0 | 1/2 code | 0 | 1/32 code |
| 1 | 1 code | 1 | 1/16 code |
| 2 | 2 codes | 2 | 1/8 code |
| 3 | 4 codes | 3 | 1/4 code |

**Use KP_SEL 0 with KI_SEL 0 or 1.** KP_SEL 0 with KI_SEL 2 or 3 does not lock. Larger KP_SEL settings react faster but give more jitter. KI_SEL 3 is for experiments only.

### Analog topology

7-bit R-2R ladder

![](images/dac_topology.png)

Ring VCO: 5-stage current-starved ring oscillator

![](images/vco_topology.png)

### Dithering and PI Filter

A bang-bang loop never sits still. Even when locked, the code can move by about two codes. The loop filter keeps the part of a code that the DAC cannot show, adds it in the next cycle, and adds a small random offset before rounding to the VCO code. This keeps the average code correct, and stops the it from repeating a monotonous short pattern, which could put tones in the freq.domain next to the 80 MHz signal.
