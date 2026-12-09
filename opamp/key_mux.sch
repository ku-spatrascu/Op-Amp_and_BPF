v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 130 -180 200 -180 {lab=VSS}
N 200 -180 200 70 {lab=VSS}
N 120 70 200 70 {lab=VSS}
N 130 -40 200 -40 {lab=VSS}
N 130 -240 240 -240 {lab=VDD}
N 130 -100 240 -100 {lab=VDD}
N 120 30 240 30 {lab=VDD}
N 240 -240 240 30 {lab=VDD}
N -180 70 120 70 {lab=VSS}
N -180 30 120 30 {lab=VDD}
N -480 -150 -480 30 {lab=K}
N -60 -370 180 -370 {lab=BIAS}
N 180 -370 180 -200 {lab=BIAS}
N 130 -200 180 -200 {lab=BIAS}
N -60 -330 160 -330 {lab=OFF}
N 160 -330 160 -60 {lab=OFF}
N 130 -60 160 -60 {lab=OFF}
N 130 -80 360 -80 {lab=OUT}
N 130 -220 360 -220 {lab=OUT}
N 360 -220 360 -80 {lab=OUT}
N -480 -150 -280 -150 {lab=K}
N -280 -220 -280 -150 {lab=K}
N -280 -220 -170 -220 {lab=K}
N -280 -150 -280 -100 {lab=K}
N -280 -100 -170 -100 {lab=K}
N -180 -80 -180 -10 {lab=#net1}
N -180 -80 -170 -80 {lab=#net1}
N -180 -240 -180 -80 {lab=#net1}
N -180 -240 -170 -240 {lab=#net1}
N 360 -150 370 -150 {lab=OUT}
N -180 50 -160 50 {lab=#net1}
N -160 -10 -160 50 {lab=#net1}
N -180 -10 -160 -10 {lab=#net1}
C {cmos_inverter.sym} -330 50 0 0 {name=x1}
C {transmission_gate.sym} -20 -210 0 0 {name=x2}
C {transmission_gate.sym} -20 -70 0 0 {name=x3}
C {ipin.sym} -480 -150 0 0 {name=p1 lab=K}
C {opin.sym} 370 -150 0 0 {name=p2 lab=OUT}
C {iopin.sym} 240 -100 0 0 {name=p3 lab=VDD}
C {ipin.sym} -60 -330 0 0 {name=p4 lab=OFF}
C {ipin.sym} -60 -370 0 0 {name=p5 lab=BIAS}
C {iopin.sym} 200 -40 0 0 {name=p6 lab=VSS}
