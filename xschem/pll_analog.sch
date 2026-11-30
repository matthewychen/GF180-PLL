v {xschem version=3.4.4 file_version=1.2
}
G {}
K {}
V {}
S {}
E {}
T {pll_analog: dac7 drives the control voltage of vco. Net vctrl is internal.} -150 -110 0 0 0.3 0.3 {}
C {pll_dac/dac7.sym} 0 0 0 0 {name=x1}
C {../analog/vco/vco.sym} 500 0 0 0 {name=x2}
C {ipin.sym} -150 -30 0 0 {name=p1 lab=b[6:0]}
C {ipin.sym} -150 -10 0 0 {name=p2 lab=ol_en}
C {iopin.sym} 150 -30 0 0 {name=p3 lab=vpad}
C {iopin.sym} 150 -10 0 0 {name=p4 lab=VDD}
C {iopin.sym} 150 10 0 0 {name=p5 lab=VSS}
C {lab_pin.sym} 150 30 0 1 {name=l1 sig_type=std_logic lab=vctrl}
C {lab_pin.sym} 350 -20 0 0 {name=l2 sig_type=std_logic lab=vctrl}
C {lab_pin.sym} 650 -20 0 1 {name=l3 sig_type=std_logic lab=VDD}
C {lab_pin.sym} 650 20 0 1 {name=l4 sig_type=std_logic lab=VSS}
C {opin.sym} 650 0 0 0 {name=p6 lab=VOUT}
