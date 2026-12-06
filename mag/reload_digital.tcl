cd /foss/designs/GF180-PLL/mag
addpath /foss/designs/GF180-PLL/analog/mag
gds readonly true
gds read /foss/designs/GF180-PLL/digital/pll_digital/pll_digital.gds
load tt_um_ding_dong_pll
select top cell
expand
set dig [list pll_digital]
foreach c [cellname list allcells] { if {[string match gf180mcu_fd_sc_* $c]} { lappend dig $c } }
writeall force {*}$dig
save tt_um_ding_dong_pll
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc6.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "reload done"
