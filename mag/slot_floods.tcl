cd /foss/designs/GF180-PLL/mag
file copy -force tt_um_ding_dong_pll.mag tt_um_ding_dong_pll_before_slots.mag
load tt_um_ding_dong_pll
select clear

proc cutgap {layer x y1 y2} {
    box [expr {$x-1.0}]um ${y1}um [expr {$x+1.0}]um ${y2}um
    erase $layer
}

# flood rectangles (x1 y1 x2 y2), same as drawn earlier
set floods(metal3) {
    {1.5   5.0   181.0 106.0}
    {1.5   106.0 178.0 163.5}
    {1.5   163.5 39.0  318.0}
    {178.0 111.5 346.0 163.5}
    {312.0 6.0   346.0 111.5}
    {181.0 5.0   312.0 15.7}
}
set floods(metal4) {
    {6.0   5.0   181.0 106.0}
    {6.0   106.0 178.0 158.0}
    {6.0   158.0 39.0  317.0}
    {178.0 112.0 346.0 158.0}
    {312.0 6.0   346.0 112.0}
    {181.0 5.0   312.0 15.7}
}
set cols {22 47 72 97 122 147 172 197 222 247 272 297 322}

foreach layer {metal3 metal4} {
    foreach r $floods($layer) {
        lassign $r rx1 ry1 rx2 ry2
        foreach x $cols {
            if {$x - 1.0 <= $rx1 || $x + 1.0 >= $rx2} continue
            for {set k 0} {$k < 13} {incr k} {
                set g1 [expr {8.0 + 25.0*$k}]
                set g2 [expr {$g1 + 20.0}]
                set y1 [expr {max($g1, $ry1)}]
                set y2 [expr {min($g2, $ry2)}]
                if {$y2 > $y1} { cutgap $layer $x $y1 $y2 }
            }
        }
    }
}

save tt_um_ding_dong_pll
select top cell
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc3.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "slots done"
