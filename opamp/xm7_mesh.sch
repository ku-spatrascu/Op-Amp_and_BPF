v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {D} -240 -200 0 0 0.4 0.4 {}
T {S} -260 -20 0 0 0.4 0.4 {}
N -220 -190 320 -190 {lab=D}
N -90 40 470 40 {lab=S}
N -470 -320 -150 -320 {lab=#net1}
N -470 -400 -260 -400 {lab=#net2}
N -260 -400 -260 -290 {lab=#net2}
N -150 -320 -150 -210 {lab=#net1}
N -930 -390 -930 -230 {lab=G}
N -930 -230 -930 -100 {lab=G}
N -930 -100 -770 -100 {lab=G}
N -930 -390 -770 -400 {lab=G}
N -930 -320 -770 -320 {lab=G}
N -930 -240 -770 -240 {lab=G}
N -930 -170 -770 -170 {lab=G}
N -470 -380 -340 -380 {lab=VDD}
N -340 -430 -340 -380 {lab=VDD}
N -470 -300 -340 -300 {lab=VDD}
N -470 -220 -340 -220 {lab=VDD}
N -470 -150 -340 -150 {lab=VDD}
N -470 -80 -340 -80 {lab=VDD}
N -470 -130 -390 -130 {lab=VSS}
N -390 -130 -390 -60 {lab=VSS}
N -470 -60 -390 -60 {lab=VSS}
N -390 -60 -390 0 {lab=VSS}
N -390 0 -370 0 {lab=VSS}
N -390 -200 -390 -130 {lab=VSS}
N -470 -200 -390 -200 {lab=VSS}
N -390 -280 -390 -200 {lab=VSS}
N -470 -280 -390 -280 {lab=VSS}
N -390 -360 -390 -280 {lab=VSS}
N -470 -360 -390 -360 {lab=VSS}
N -340 -380 -340 -300 {lab=VDD}
N -340 -300 -340 -220 {lab=VDD}
N -340 -220 -340 -150 {lab=VDD}
N -340 -150 -340 -80 {lab=VDD}
N -870 50 -240 60 {lab=S}
N -870 -380 -770 -380 {lab=#net3}
N -870 -300 -770 -300 {lab=#net3}
N -870 -220 -770 -220 {lab=#net3}
N -870 -150 -770 -150 {lab=S}
N -870 -80 -770 -80 {lab=S}
N 170 -90 170 -60 {lab=#net3}
N 110 -40 170 -40 {lab=#net3}
N 170 -60 170 -40 {lab=#net3}
N 170 -40 280 -40 {lab=#net3}
N 110 20 170 20 {lab=S}
N 170 20 280 20 {lab=S}
N 40 -90 170 -90 {lab=#net3}
N 170 -90 300 -90 {lab=#net3}
N 40 -180 40 -150 {lab=D}
N 40 -180 170 -180 {lab=D}
N 170 -180 170 -150 {lab=D}
N 170 -190 170 -180 {lab=D}
N 170 -180 300 -180 {lab=D}
N 300 -180 300 -150 {lab=D}
N 190 20 190 40 {lab=S}
N -260 -290 0 -120 {lab=#net2}
N -150 -210 130 -120 {lab=#net1}
N -470 -240 260 -120 {lab=#net4}
N -470 -170 70 -10 {lab=#net5}
N -470 -100 240 -10 {lab=#net6}
N -240 60 -90 40 {lab=S}
N -870 -150 -870 -80 {lab=S}
N -870 -80 -870 50 {lab=S}
N -870 -380 -870 -220 {lab=#net3}
N -870 -490 -870 -380 {lab=#net3}
N -870 -490 -30 -490 {lab=#net3}
N -30 -490 -20 -70 {lab=#net3}
N -20 -70 170 -70 {lab=#net3}
N 600 -270 600 0 {lab=B}
N 300 -120 600 -260 {lab=B}
N 170 -120 600 -210 {lab=B}
N 40 -120 600 -240 {lab=B}
N 110 -10 600 -170 {lab=B}
N 280 -10 600 0 {lab=B}
C {key_mux.sym} -620 -380 0 0 {name=x1}
C {key_mux.sym} -620 -300 0 0 {name=x2}
C {key_mux.sym} -620 -220 0 0 {name=x3}
C {key_mux.sym} -620 -150 0 0 {name=x4}
C {key_mux.sym} -620 -80 0 0 {name=x5}
C {ipin.sym} -930 -230 0 0 {name=p1 lab=G}
C {iopin.sym} 470 40 0 0 {name=p2 lab=S}
C {iopin.sym} 320 -190 0 0 {name=p3 lab=D}
C {iopin.sym} 600 -270 0 0 {name=p4 lab=B}
C {iopin.sym} -340 -430 0 0 {name=p5 lab=VDD}
C {iopin.sym} -370 0 0 0 {name=p6 lab=VSS}
C {ipin.sym} -770 -360 0 0 {name=p7 lab=K0}
C {ipin.sym} -770 -280 0 0 {name=p8 lab=K1}
C {ipin.sym} -770 -200 0 0 {name=p9 lab=K2}
C {ipin.sym} -770 -130 0 0 {name=p10 lab=K3}
C {ipin.sym} -770 -60 0 0 {name=p11 lab=K4}
C {pmos_3p3.sym} 20 -120 2 1 {name=M1
L=0.28u
W=1.129u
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
C {pmos_3p3.sym} 150 -120 2 1 {name=M2
L=0.28u
W=1u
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
C {pmos_3p3.sym} 280 -120 2 1 {name=M3
L=0.28u
W=2.75u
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
C {pmos_3p3.sym} 90 -10 2 1 {name=M4
L=0.28u
W=0.5u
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
C {pmos_3p3.sym} 260 -10 2 1 {name=M5
L=0.28u
W=1.5u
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
