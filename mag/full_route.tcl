# full_route.tcl: all top-level routing for tt_um_ding_dong_pll
# Run in tkcon:  source /foss/designs/GF180-PLL/mag/full_route.tcl

cd /foss/designs/GF180-PLL/mag
file copy -force tt_um_ding_dong_pll.mag tt_um_ding_dong_pll_before_full_route.mag
load tt_um_ding_dong_pll
select clear

# ---------------- helpers ----------------
proc rect {layer x1 y1 x2 y2} {
    box ${x1}um ${y1}um ${x2}um ${y2}um
    paint $layer
}
proc wire {layer x1 y1 x2 y2 {w 0.6}} {
    set h [expr {$w / 2.0}]
    if {$x1 == $x2} {
        rect $layer [expr {$x1-$h}] [expr {min($y1,$y2)-$h}] [expr {$x1+$h}] [expr {max($y1,$y2)+$h}]
    } else {
        rect $layer [expr {min($x1,$x2)-$h}] [expr {$y1-$h}] [expr {max($x1,$x2)+$h}] [expr {$y1+$h}]
    }
}
proc via {type x y} {
    switch $type {
        via1 {set pads {metal1 metal2}}
        via2 {set pads {metal2 metal3}}
        via3 {set pads {metal3 metal4}}
    }
    foreach l $pads {
        rect $l [expr {$x-0.3}] [expr {$y-0.3}] [expr {$x+0.3}] [expr {$y+0.3}]
    }
    rect $type [expr {$x-0.2}] [expr {$y-0.2}] [expr {$x+0.2}] [expr {$y+0.2}]
}

# ---------------- 1. swap power stripes: VGND x=1-5, VDPWR x=6-10 ----------------
box 0.5um 4.5um 10.5um 320.86um
erase metal4
erase labels
proc draw_power_stripe {name x} {
    box $x 5um $x 320.36um
    box width 4um
    paint metal4
    label $name FreeSans 0.25u -metal4
    port make
    port use [expr {$name eq "VGND" ? "ground" : "power"}]
    port class bidirectional
    port connections n s e w
}
draw_power_stripe VGND 1um
draw_power_stripe VDPWR 6um

# ---------------- 2. top-edge signals (digital top pins -> TT pins) ----------------
# digital_x  track_y  tt_x       net
foreach {xd yt xt} {
    319.16 307.0 331.24
    282.20 308.2 323.96
    208.28 309.4 287.56
    245.24 310.6 280.28
    134.36 311.8 273.00
    171.32 313.0 265.72
     97.40 314.2 192.92
     60.44 315.4 200.20
} {
    wire metal2 $xd 304.72 $xd $yt
    wire metal3 $xd $yt $xt $yt
    wire metal4 $xt $yt $xt 324.86
    via via2 $xd $yt
    via via3 $xt $yt
}
# clk, rst_n, kp_sel[0]->ui_in[4], kp_sel[1]->ui_in[5], ki_sel[0]->ui_in[6],
# ki_sel[1]->ui_in[7], lock->uo_out[1], clk_out->uo_out[0]

# ---------------- 3. code bus (code[i] -> b[i]) ----------------
# code_x   b_x      track_y
foreach {xc xb yt} {
     60.44 187.495 118.0
     97.40 192.995 120.0
    134.36 198.495 122.0
    171.32 203.995 124.0
    208.28 209.495 126.0
    245.24 214.995 128.0
    282.20 220.495 130.0
} {
    wire metal2 $xc 165.28 $xc $yt
    wire metal1 $xc $yt $xb $yt
    wire metal2 $xb $yt $xb 110.0
    wire metal3 $xb 107.9 $xb 110.0 0.5
    via via1 $xc $yt
    via via1 $xb $yt
    via via2 $xb 110.0
}

# ---------------- 4. vpad -> ua[0] ----------------
rect metal1 242.505 89.89 242.905 90.41
wire metal2 242.705 90.15 250.5 90.15
wire metal2 250.5 90.15 250.5 113.0
wire metal1 250.5 113.0 327.32 113.0
wire metal2 327.32 113.0 327.32 4.0
wire metal3 327.32 4.0 327.32 2.0
wire metal4 327.32 2.0 327.32 0.5 1.0
rect via1 242.505 89.95 242.905 90.35
via via1 250.5 113.0
via via1 327.32 113.0
via via2 327.32 4.0
via via3 327.32 2.0

# ---------------- 5. ol_en -> ui_in[0] ----------------
wire metal3 247.45 107.9 247.45 110.0 0.5
wire metal2 247.45 110.0 247.45 115.0
wire metal1 247.45 115.0 343.0 115.0
wire metal2 343.0 115.0 343.0 316.6
wire metal3 343.0 316.6 316.68 316.6
wire metal4 316.68 316.6 316.68 324.86
via via2 247.45 110.0
via via1 247.45 115.0
via via1 343.0 115.0
via via2 343.0 316.6
via via3 316.68 316.6

# ---------------- 6. tie-offs to VGND ----------------
rect metal3 1.5 318.0 186.5 319.0
rect via3 2.0 318.2 4.0 318.8
foreach x {185.64 178.36 171.08 163.80 156.52 149.24
           141.96 134.68 127.40 120.12 112.84 105.56 98.28 91.00
           83.72 76.44 69.16 61.88 54.60 47.32 40.04 32.76} {
    wire metal4 $x 318.5 $x 324.86
    via via3 $x 318.5
}

# ---------------- 7. power: strap extensions, buses, floods ----------------
rect metal4 62.24 154.5 63.84 181.0
rect metal4 215.84 154.5 217.44 181.0
rect metal4 65.54 161.0 67.14 181.0
rect metal4 219.14 161.0 220.74 181.0
rect metal3 1.5 5.0 181.0 106.0
rect metal3 1.5 106.0 178.0 163.5
rect metal3 178.0 160.5 221.0 163.5
rect metal4 6.0 5.0 181.0 106.0
rect metal4 6.0 106.0 178.0 158.0
rect metal4 178.0 154.5 217.44 158.0
rect via3 2.0 6.0 4.0 163.0
rect via3 65.74 161.5 66.94 162.5
rect via3 219.34 161.5 220.54 162.5

# ---------------- save, DRC, extract ----------------
save tt_um_ding_dong_pll
select top cell
drc check
drc catchup
set f [open /foss/designs/GF180-PLL/mag/route_drc.txt w]
foreach {rule boxes} [drc listall why] { puts $f "[llength $boxes]  $rule" }
close $f
extract path /tmp/ext
extract all
cd /tmp/ext
ext2spice hierarchy on
ext2spice lvs
ext2spice -o top_check.spice
cd /foss/designs/GF180-PLL/mag
puts "full_route done"
