v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 0 80 10 130 {lab=#net1}
N 10 190 220 220 {lab=GND}
N 220 220 220 240 {lab=GND}
N 220 220 430 190 {lab=GND}
N 430 190 520 80 {lab=GND}
N 430 130 480 -30 {lab=#net2}
N 480 -70 480 -30 {lab=#net2}
N 480 -30 520 20 {lab=#net2}
N -0 80 50 160 {lab=#net1}
N 120 90 210 90 {lab=#net3}
N 320 30 340 -0 {lab=#net4}
N 340 0 420 -30 {lab=#net4}
N 420 -30 440 -100 {lab=#net4}
N 270 -130 480 -130 {lab=#net5}
N 340 -130 340 -60 {lab=#net5}
N 0 -120 0 20 {lab=#net5}
N 0 -120 270 -130 {lab=#net5}
N 120 -60 270 -130 {lab=#net5}
N 160 -30 300 -30 {lab=#net6}
N 120 0 120 30 {lab=#net6}
N 120 10 210 -30 {lab=#net6}
N 140 -170 270 -190 {lab=GND}
N 60 50 80 60 {lab=#net7}
N 360 60 390 50 {lab=#net8}
N 220 220 390 110 {lab=GND}
N 60 110 220 220 {lab=GND}
N 210 90 320 90 {lab=#net3}
N 360 340 360 360 {lab=GND}
N 230 90 270 320 {lab=#net3}
N 50 160 110 160 {lab=#net1}
N 110 160 110 230 {lab=#net1}
N 110 180 390 160 {lab=#net1}
N -30 340 110 230 {lab=#net1}
N 270 360 360 360 {lab=GND}
N 270 380 360 360 {lab=GND}
N 360 310 360 360 {lab=GND}
N 270 300 360 250 {lab=#net9}
N -160 300 -130 330 {lab=GND}
N -130 330 -30 300 {lab=GND}
N -130 330 -30 360 {lab=GND}
N -130 330 -30 380 {lab=GND}
N -160 240 -30 320 {lab=#net10}
N -160 240 -30 400 {lab=#net10}
N 490 280 520 310 {lab=GND}
N 520 310 620 340 {lab=GND}
N 520 310 620 360 {lab=GND}
N 490 220 620 300 {lab=#net11}
N 490 220 620 380 {lab=#net11}
N 1010 320 1010 340 {lab=GND}
N 920 360 1010 340 {lab=GND}
N 1010 290 1010 340 {lab=GND}
N 920 280 1010 230 {lab=#net12}
N 480 -70 920 300 {lab=#net2}
N 440 -100 620 320 {lab=#net4}
N 490 220 620 280 {lab=#net11}
N 480 -130 920 340 {lab=#net5}
N 10 160 440 330 {lab=#net13}
N 120 60 440 330 {lab=#net13}
N 430 160 440 330 {lab=#net13}
N 320 60 440 330 {lab=#net13}
N 340 -30 950 180 {lab=#net14}
N 120 -30 950 180 {lab=#net14}
N 270 340 440 330 {lab=#net13}
N 920 320 950 180 {lab=#net14}
N 950 240 1010 340 {lab=GND}
N 440 390 440 420 {lab=GND}
C {nmos_3p3.sym} 100 60 0 0 {name=M1
L=0.56u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nmos_3p3
spiceprefix=X
}
C {nmos_3p3.sym} 340 60 0 1 {name=M2
L=0.56u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nmos_3p3
spiceprefix=X
}
C {pmos_3p3.sym} 140 -30 0 1 {name=M3
L=0.56u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=pmos_3p3
spiceprefix=X
}
C {nmos_3p3.sym} 30 160 0 1 {name=M6
L=0.28u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nmos_3p3
spiceprefix=X
}
C {nmos_3p3.sym} 410 160 0 0 {name=M8
L=0.28u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=nmos_3p3
spiceprefix=X
}
C {gnd.sym} 220 240 0 0 {name=l1 lab=GND}
C {isource.sym} 0 50 0 0 {name=I0 value=8.25u}
C {vsource.sym} 270 -160 2 0 {name=V1 value=3 savecurrent=false}
C {capa.sym} 450 -30 1 0 {name=C1
m=1
value=300f
footprint=1206
device="ceramic capacitor"}
C {capa.sym} 520 50 0 0 {name=C2
m=1
value=10f
footprint=1206
device="ceramic capacitor"}
C {gnd.sym} 140 -170 0 0 {name=l2 lab=GND}
C {pmos_3p3.sym} 320 -30 0 0 {name=M4
L=0.56u
W=0.88u
nf=1
m=1
ad="'int((nf+1)/2) * W/nf * 0.18u'"
pd="'2*int((nf+1)/2) * (W/nf + 0.18u)'"
as="'int((nf+2)/2) * W/nf * 0.18u'"
ps="'2*int((nf+2)/2) * (W/nf + 0.18u)'"
nrd="'0.18u / W'" nrs="'0.18u / W'"
sa=0 sb=0 sd=0
model=pmos_3p3
spiceprefix=X
}
C {vsource.sym} 390 80 0 1 {name=V2 value="DC 1.2 AC 0.5 180" savecurrent=false}
C {vsource.sym} 60 80 0 1 {name=V3 value="DC 1.2 AC 0.5" savecurrent=false}
C {code_shown.sym} 390 -200 0 0 {name=MODELS only_toplevel=true value=".include /Users/stefan/analog_ic/gf180mcu-pdk/libraries/gf180mcu_fd_pr/latest/models/ngspice/design.ngspice
.lib /Users/stefan/analog_ic/gf180mcu-pdk/libraries/gf180mcu_fd_pr/latest/models/ngspice/sm141064.ngspice typical"}
C {xm5_vector.sym} 120 350 0 0 {name=x1}
C {gnd.sym} 360 360 0 0 {name=l3 lab=GND}
C {gnd.sym} -130 330 0 0 {name=l4 lab=GND}
C {vsource.sym} -160 270 0 0 {name=VK value=3 savecurrent=false}
C {vsource.sym} 360 280 0 0 {name=V5 value=3 savecurrent=false}
C {xm7_vector.sym} 770 330 0 0 {name=x2}
C {gnd.sym} 520 310 0 0 {name=l5 lab=GND}
C {vsource.sym} 490 250 0 0 {name=VK1 value=3 savecurrent=false}
C {gnd.sym} 1010 340 0 0 {name=l6 lab=GND}
C {vsource.sym} 1010 260 0 0 {name=V4 value=3 savecurrent=false}
C {code_shown.sym} -130 -240 0 0 {name=s1 only_toplevel=false value=".param sw_stat_global=0
.param sw_stat_mismatch=0"}
C {vsource.sym} 440 360 0 0 {name=VBN value=-0.1 savecurrent=false}
C {vsource.sym} 950 210 0 0 {name=VBP value=3 savecurrent=false}
C {code_shown.sym} -440 -160 0 0 {name=s2 only_toplevel=false value=".control
op

print v(net5) v(net1) v(net3)
print v(net6) v(net4) v(net2)
print i(v1) i(vbn) i(vbp)

ac dec 100 10 1e9

let differential_gain = v(net2)/(v(net8)-v(net7))
let gain_mag = mag(differential_gain)
let gain_db = db(differential_gain)

meas ac gain_vv FIND gain_mag AT=10
meas ac unity_freq WHEN gain_db=0 FALL=1

.endc"}
C {gnd.sym} 440 420 0 0 {name=l7 lab=GND}
