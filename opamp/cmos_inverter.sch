v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N -160 -30 -70 -30 {lab=K}
N -70 -40 -70 90 {lab=K}
N -70 -130 -70 -40 {lab=K}
N -30 -100 -30 60 {lab=KB}
N -30 -30 50 -30 {lab=KB}
N -30 -180 -30 -160 {lab=Vdd}
N -30 -130 30 -130 {lab=Vdd}
N 30 -180 30 -130 {lab=Vdd}
N -30 -180 30 -180 {lab=Vdd}
N -30 120 -30 140 {lab=VSS}
N -30 140 -0 140 {lab=VSS}
N -30 90 -0 90 {lab=VSS}
N -0 90 -0 140 {lab=VSS}
C {nmos_3p3.sym} -50 90 0 0 {name=M14
L=0.28u
W=0.22u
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
C {pmos_3p3.sym} -50 -130 0 0 {name=M15
L=0.28u
W=0.22u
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
C {ipin.sym} -160 -30 0 0 {name=p0 lab=K}
C {iopin.sym} 0 140 0 0 {name=p2 lab=VSS}
C {opin.sym} 50 -30 0 0 {name=p3 lab=KB}
C {iopin.sym} 30 -180 0 0 {name=p1 lab=VDD}
