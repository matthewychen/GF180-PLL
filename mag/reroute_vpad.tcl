cd /foss/designs/GF180-PLL/mag
file copy -force tt_um_ding_dong_pll.mag tt_um_ding_dong_pll_before_vpad.mag
addpath /foss/designs/GF180-PLL/analog/mag
load tt_um_ding_dong_pll
select clear
proc rect {layer x1 y1 x2 y2} { box ${x1}um ${y1}um ${x2}um ${y2}um; paint $layer }
proc clr {x1 y1 x2 y2 layers} { box ${x1}um ${y1}um ${x2}um ${y2}um; foreach l $layers { erase $l } }

# 1. remove the old vpad route (top cell only; the blocks are not touched)
clr 242.3 89.5 243.1 90.7  {via1 metal1 metal2}
clr 242.3 89.8 250.9 90.5  {metal2}
clr 250.1 89.8 250.9 113.4 {via1 metal2}
clr 250.1 112.6 327.7 113.4 {via1 metal1}
clr 326.9 112.6 327.7 113.4 {via1 metal2}
clr 326.9 4.35 327.7 113.4 {metal2}

# 2. new route: stub bottom -> Metal2 down -> Metal1 along y=3 -> existing via stack to ua[0]
rect metal2 239.08 2.7 239.48 14.4
rect metal2 238.98 2.7 239.58 3.3
rect via1   239.08 2.8 239.48 3.2
rect metal1 238.98 2.7 327.62 3.3
rect metal2 327.02 2.7 327.62 4.35
rect via1   327.12 2.8 327.52 3.2

save tt_um_ding_dong_pll
select top cell
expand
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc5.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "vpad reroute done"
