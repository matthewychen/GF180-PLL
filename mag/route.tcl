# wire layer x1 y1 x2 y2 ?width?  -- straight wire, coordinates in um
proc wire {layer x1 y1 x2 y2 {w 0.6}} {
    set h [expr {$w / 2.0}]
    if {$x1 == $x2} {
        set lx [expr {$x1 - $h}]; set ux [expr {$x1 + $h}]
        set ly [expr {min($y1,$y2) - $h}]; set uy [expr {max($y1,$y2) + $h}]
    } else {
        set lx [expr {min($x1,$x2) - $h}]; set ux [expr {max($x1,$x2) + $h}]
        set ly [expr {$y1 - $h}]; set uy [expr {$y1 + $h}]
    }
    box ${lx}um ${ly}um ${ux}um ${uy}um
    paint $layer
}

# via type x y ?size?  -- via1 = M1-M2, via2 = M2-M3, via3 = M3-M4
proc via {type x y {s 0.4}} {
    set h [expr {$s / 2.0}]
    box [expr {$x - $h}]um [expr {$y - $h}]um [expr {$x + $h}]um [expr {$y + $h}]um
    paint $type
}
