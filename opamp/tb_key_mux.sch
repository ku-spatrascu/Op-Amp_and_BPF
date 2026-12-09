v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N -30 160 70 130 {lab=GND}
N -150 50 -30 160 {lab=GND}
N -60 -0 -30 160 {lab=GND}
N 70 70 240 -0 {lab=#net1}
N -30 160 240 20 {lab=GND}
N -150 -10 -60 -20 {lab=#net2}
N -95 85 -30 160 {lab=GND}
N -95 25 -60 20 {lab=#net3}
N 240 -20 320 85 {lab=#net4}
N 320 25 340 -20 {lab=OUT}
C {key_mux.sym} 90 0 0 0 {name=x1}
C {vsource.sym} 70 100 0 0 {name=VDD value=3 savecurrent=false}
C {vsource.sym} -150 20 0 0 {name=VBIAS value=1 savecurrent=false}
C {gnd.sym} -30 160 0 0 {name=l1 lab=GND}
C {vsource.sym} -95 55 0 0 {name=VKEY value="PULSE(0 3 0 1n 1n 100n 200n)" savecurrent=false}
C {code_shown.sym} 275 -160 0 0 {name=s2 only_toplevel=false value=".control
tran 0.1 500n
print v(out)
print v(net3)
print v(net2)
plot v(net3) v(x1.net1) v(out)
.endc"}
C {code_shown.sym} -60 -240 0 0 {name=MODELS only_toplevel=true value=".include /Users/stefan/analog_ic/gf180mcu-pdk/libraries/gf180mcu_fd_pr/latest/models/ngspice/design.ngspice
.lib /Users/stefan/analog_ic/gf180mcu-pdk/libraries/gf180mcu_fd_pr/latest/models/ngspice/sm141064.ngspice typical"}
C {opin.sym} 340 -20 0 0 {name=p1 lab=OUT}
C {capa.sym} 320 55 0 0 {name=C1
m=1
value=10p
footprint=1206
device="ceramic capacitor"}
