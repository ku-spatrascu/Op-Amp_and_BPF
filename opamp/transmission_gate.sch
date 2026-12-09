v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 120 -110 230 -110 {lab=B}
N 230 -190 230 -110 {lab=B}
N 120 -270 230 -270 {lab=B}
N 230 -270 230 -180 {lab=B}
N 0 -270 60 -270 {lab=A}
N 0 -270 0 -110 {lab=A}
N 0 -110 60 -110 {lab=A}
N 230 -190 390 -190 {lab=B}
N -100 -190 0 -190 {lab=A}
N 90 -110 150 -70 {lab=VSS}
N 90 -270 140 -310 {lab=VDD}
C {pmos_3p3.sym} 90 -290 1 0 {name=M11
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
C {ipin.sym} 90 -310 0 0 {name=p4 lab=ENB}
C {nmos_3p3.sym} 90 -90 1 1 {name=M1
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
C {ipin.sym} 90 -70 0 0 {name=p2 lab=EN}
C {iopin.sym} 390 -190 0 0 {name=p1 lab=B}
C {iopin.sym} 150 -70 0 0 {name=p3 lab=VSS}
C {iopin.sym} 140 -310 0 0 {name=p5 lab=VDD}
C {iopin.sym} -100 -190 0 1 {name=p6 lab=A}
