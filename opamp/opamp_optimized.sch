v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 0 80 10 130 {lab=#net1}
N 10 190 220 220 {lab=GND}
N 220 220 220 240 {lab=GND}
N 210 190 220 220 {lab=GND}
N 220 220 430 190 {lab=GND}
N 430 190 520 80 {lab=GND}
N 430 130 480 -30 {lab=#net2}
N 480 -70 480 -30 {lab=#net2}
N 480 -30 520 20 {lab=#net2}
N 50 160 170 160 {lab=#net1}
N -0 80 50 160 {lab=#net1}
N 210 90 210 130 {lab=#net3}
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
N 210 160 220 220 {lab=GND}
N 220 220 430 160 {lab=GND}
N 10 160 220 220 {lab=GND}
N 120 60 220 220 {lab=GND}
N 220 220 320 60 {lab=GND}
N 270 -130 340 -30 {lab=#net5}
N 120 -30 270 -130 {lab=#net5}
N 270 -130 480 -100 {lab=#net5}
N 60 50 80 60 {lab=#net7}
N 360 60 390 50 {lab=#net8}
N 220 220 390 110 {lab=GND}
N 60 110 220 220 {lab=GND}
N 210 90 320 90 {lab=#net3}
N 140 180 390 160 {lab=#net1}
N 140 160 140 180 {lab=#net1}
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
C {nmos_3p3.sym} 190 160 0 0 {name=M5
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
C {pmos_3p3.sym} 460 -100 0 0 {name=M7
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
model=pmos_3p3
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
C {isource.sym} 0 50 0 0 {name=I0 value=0.0000096}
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
C {code_shown.sym} 180 -340 0 0 {name=s1 only_toplevel=false value=".param sw_stat_global=0
.param sw_stat_mismatch=0"}
C {code_shown.sym} 890 -100 0 0 {name=s3 only_toplevel=false value=".control
op

print v(net5) v(net1) v(net3)
print v(net6) v(net4) v(net2)
print i(v1)

ac dec 100 10 1e9

let differential_gain = v(net2)/(v(net8)-v(net7))
let gain_mag = mag(differential_gain)
let gain_db = db(differential_gain)

meas ac gain_vv FIND gain_mag AT=10
meas ac unity_freq WHEN gain_db=0 FALL=1

.endc"}
