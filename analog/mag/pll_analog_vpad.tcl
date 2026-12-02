# Move the vpad pin of pll_analog to the new output resistor in dac7.
# Run in Magic from analog/mag/, after merging origin/hugh/dac into analog:
#   source pll_analog_vpad.tcl
#
# Before: the pll_analog vpad label sits on the transmission-gate output
#         (dac7 Metal1 at x 62.6, y 75.0). That node is now the input side of
#         the new 2 x ppolyf_u_1k resistor, so the pin skips the resistor.
# After:  a 0.4 um Metal2 wire runs from the resistor's other end (dac7 vpad,
#         Metal2 stub at x 59.08-59.48, y 62.35-64.1) straight down to the
#         bottom edge of the cell (y = -1.0). The vpad pin is at the bottom end.
#         Nothing else uses Metal2 in that column. Metal3 and Metal4 are not touched.
# Coordinates are in um, in pll_analog's own frame.

load pll_analog
select clear

# 1. remove the old vpad label from the transmission-gate output
box 62.555um 75.0um 62.855um 75.3um
erase labels

# 2. Metal2 wire from the resistor end down to the bottom edge
box 59.08um -1.0um 59.48um 62.5um
paint metal2

# 3. new vpad pin at the bottom end of the wire
box 59.08um -1.0um 59.48um -0.6um
label vpad s metal2
port make 11

# 4. rule check of the whole cell, then save
select top cell
drc check
drc catchup
set n 0
foreach {why boxes} [drc listall why] {
    incr n [llength $boxes]
    puts "DRC [llength $boxes] x $why"
}
puts "drc errors: $n"
save pll_analog
