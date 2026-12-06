cd /foss/designs/GF180-PLL/mag
file copy -force tt_um_ding_dong_pll.mag tt_um_ding_dong_pll_before_flood2.mag
load tt_um_ding_dong_pll
select clear
proc rect {layer x1 y1 x2 y2} {
    box ${x1}um ${y1}um ${x2}um ${y2}um
    paint $layer
}

# Metal3 = VGND
rect metal3 1.5   163.5  39.0  318.0
rect metal3 178.0 111.5  346.0 163.5
rect metal3 312.0 6.0    346.0 111.5
rect metal3 181.0 5.0    312.0 15.7
rect metal3 340.5 163.5  346.0 304.0

# Metal4 = VDPWR
rect metal4 6.0   158.0  39.0  317.0
rect metal4 178.0 112.0  346.0 158.0
rect metal4 312.0 6.0    346.0 112.0
rect metal4 181.0 5.0    312.0 15.7
rect metal4 340.5 158.0  346.0 304.0

# tie the new left Metal3 to the VGND stripe
rect via3 2.0 163.0 4.0 317.0

save tt_um_ding_dong_pll
select top cell
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc2.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "flood2 done"
