cd /foss/designs/GF180-PLL/mag
addpath /foss/designs/GF180-PLL/analog/mag
load tt_um_ding_dong_pll
select top cell
expand
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc4.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "verify done"
