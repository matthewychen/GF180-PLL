![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/unit/badge.svg)

# Ding-Dong PLL

A bang-bang PLL on GF180 for Tiny Tapeout.
Built for ECE298A by Hugh Ding, Benjamin Dong, Matthew Chen and Gabriel Hoh.

![dieshot](docs/images/test_chip_layout.png)

## Docs

- [docs/info.md](docs/info.md): components, specs, pinout
- [docs/testing.md](docs/testing.md): simulations and bring-up plan
- [test/README.md](test/README.md): running the Verilog tests
- [cosim/README.md](cosim/README.md): running the analog + digital co-simulation
- [design_proposal/](design_proposal/): the original proposal and presentation (outdated)

## Repo Structure

|||
|---|---|
| `src/` | Verilog for the digital loop: phase detector, PI filter, divider, frequency helper, lock detector. `project.v` is the Tiny Tapeout wrapper. |
| `test/` | Verilog testbenches and the lookup-table VCO model. CI runs these on every push. |
| `digital/` | LibreLane config and the hardened digital block `pll_digital` (GDS, LEF, netlist) |
| `xschem/` | Schematics for the DAC and the analog block, plus the loop testbenches |
| `analog/vco/` | VCO schematics and testbench |
| `analog/mag/` | Analog layout in Magic, the extracted netlist, corner testbenches and their results |
| `cosim/` | ngspice + Verilator co-simulation of the extracted analog block with the Verilog |
| `mag/` | Chip top level in Magic and the scripts that route and check it |
| `gds/`, `lef/` | Final chip files that Tiny Tapeout builds from |
| `docs/` | Datasheet text, testing summary and graphs |
