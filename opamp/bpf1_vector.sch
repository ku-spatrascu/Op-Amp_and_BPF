v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {D} -220 -230 0 0 0.4 0.4 {}
T {S} -240 -50 0 0 0.4 0.4 {}
N -200 -220 340 -220 {lab=D}
N -220 -40 340 -40 {lab=S}
N 110 -200 110 -120 {lab=#net1}
N -200 -90 -200 -40 {lab=S}
N -90 -90 -90 -40 {lab=S}
N 40 -90 40 -40 {lab=S}
N 150 -90 150 -40 {lab=S}
N 270 -90 270 -40 {lab=S}
N -200 -220 -200 -150 {lab=D}
N -90 -220 -90 -150 {lab=D}
N 40 -220 40 -150 {lab=D}
N 150 -220 150 -150 {lab=D}
N 270 -220 270 -150 {lab=D}
N -60 -60 480 -60 {lab=B}
N -450 -350 -130 -350 {lab=#net2}
N -450 -270 0 -270 {lab=#net3}
N 0 -270 -0 -120 {lab=#net3}
N -450 -430 -240 -430 {lab=#net4}
N -240 -430 -240 -320 {lab=#net4}
N -130 -350 -130 -240 {lab=#net2}
N -450 -130 230 -140 {lab=#net5}
N 230 -140 230 -120 {lab=#net5}
N -910 -420 -910 -260 {lab=G}
N -910 -260 -910 -130 {lab=G}
N -910 -130 -750 -130 {lab=G}
N -910 -420 -750 -430 {lab=G}
N -910 -350 -750 -350 {lab=G}
N -910 -270 -750 -270 {lab=G}
N -910 -200 -750 -200 {lab=G}
N -450 -410 -320 -410 {lab=VDD}
N -320 -460 -320 -410 {lab=VDD}
N -450 -330 -320 -330 {lab=VDD}
N -450 -250 -320 -250 {lab=VDD}
N -450 -180 -320 -180 {lab=VDD}
N -450 -110 -320 -110 {lab=VDD}
N -450 -160 -370 -160 {lab=VSS}
N -370 -160 -370 -90 {lab=VSS}
N -450 -90 -370 -90 {lab=VSS}
N -370 -90 -370 -30 {lab=VSS}
N -370 -30 -350 -30 {lab=VSS}
N -370 -230 -370 -160 {lab=VSS}
N -450 -230 -370 -230 {lab=VSS}
N -370 -310 -370 -230 {lab=VSS}
N -450 -310 -370 -310 {lab=VSS}
N -370 -390 -370 -310 {lab=VSS}
N -450 -390 -370 -390 {lab=VSS}
N -320 -410 -320 -330 {lab=VDD}
N -320 -330 -320 -250 {lab=VDD}
N -320 -250 -320 -180 {lab=VDD}
N -320 -180 -320 -110 {lab=VDD}
N -450 -200 110 -200 {lab=#net1}
N -220 -40 -220 30 {lab=S}
N -850 20 -220 30 {lab=S}
N -850 -410 -850 20 {lab=S}
N -850 -410 -750 -410 {lab=S}
N -850 -330 -750 -330 {lab=S}
N -850 -250 -750 -250 {lab=S}
N -850 -180 -750 -180 {lab=S}
N -850 -110 -750 -110 {lab=S}
N -200 -120 -60 -60 {lab=B}
N -90 -120 -30 -60 {lab=B}
N 40 -120 100 -60 {lab=B}
N 150 -120 210 -60 {lab=B}
N 270 -120 320 -60 {lab=B}
N 480 -60 490 -60 {lab=B}
N -240 -320 -240 -120 {lab=#net4}
N -130 -240 -130 -120 {lab=#net2}
C {nmos_3p3.sym} -220 -120 0 0 {name=M50
L=0.28u
W=0.422u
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
C {nmos_3p3.sym} -110 -120 0 0 {name=M51
L=0.28u
W=1.789u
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
C {nmos_3p3.sym} 20 -120 0 0 {name=M52
L=0.28u
W=1.367u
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
C {nmos_3p3.sym} 130 -120 0 0 {name=M53
L=0.28u
W=1.267u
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
C {nmos_3p3.sym} 250 -120 0 0 {name=M54
L=0.28u
W=1.789u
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
C {key_mux.sym} -600 -410 0 0 {name=x1}
C {key_mux.sym} -600 -330 0 0 {name=x2}
C {key_mux.sym} -600 -250 0 0 {name=x3}
C {key_mux.sym} -600 -180 0 0 {name=x4}
C {key_mux.sym} -600 -110 0 0 {name=x5}
C {ipin.sym} -910 -260 0 0 {name=p1 lab=G}
C {iopin.sym} 340 -40 0 0 {name=p2 lab=S}
C {iopin.sym} 340 -220 0 0 {name=p3 lab=D}
C {iopin.sym} 490 -60 0 0 {name=p4 lab=B}
C {iopin.sym} -320 -460 0 0 {name=p5 lab=VDD}
C {iopin.sym} -350 -30 0 0 {name=p6 lab=VSS}
C {ipin.sym} -750 -390 0 0 {name=p7 lab=K0}
C {ipin.sym} -750 -310 0 0 {name=p8 lab=K1}
C {ipin.sym} -750 -230 0 0 {name=p9 lab=K2}
C {ipin.sym} -750 -160 0 0 {name=p10 lab=K3}
C {ipin.sym} -750 -90 0 0 {name=p11 lab=K4}
