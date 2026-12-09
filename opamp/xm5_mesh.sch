v {xschem version=3.4.6 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {D} -220 -230 0 0 0.4 0.4 {}
T {S} -240 -50 0 0 0.4 0.4 {}
N -200 -220 340 -220 {lab=D}
N -70 10 490 10 {lab=S}
N -450 -350 -130 -350 {lab=#net1}
N -450 -430 -240 -430 {lab=#net2}
N -240 -430 -240 -320 {lab=#net2}
N -130 -350 -130 -240 {lab=#net1}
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
N -850 20 -220 30 {lab=S}
N -850 -410 -750 -410 {lab=#net3}
N -850 -330 -750 -330 {lab=#net3}
N -850 -250 -750 -250 {lab=#net3}
N -850 -180 -750 -180 {lab=S}
N -850 -110 -750 -110 {lab=S}
N 190 -120 190 -90 {lab=#net3}
N 130 -70 190 -70 {lab=#net3}
N 190 -90 190 -70 {lab=#net3}
N 190 -70 300 -70 {lab=#net3}
N 130 -10 190 -10 {lab=S}
N 190 -10 300 -10 {lab=S}
N 60 -120 190 -120 {lab=#net3}
N 190 -120 320 -120 {lab=#net3}
N 60 -210 60 -180 {lab=D}
N 60 -210 190 -210 {lab=D}
N 190 -210 190 -180 {lab=D}
N 190 -220 190 -210 {lab=D}
N 190 -210 320 -210 {lab=D}
N 320 -210 320 -180 {lab=D}
N 210 -10 210 10 {lab=S}
N -240 -320 20 -150 {lab=#net2}
N -130 -240 150 -150 {lab=#net1}
N -450 -270 280 -150 {lab=#net4}
N -450 -200 90 -40 {lab=#net5}
N -450 -130 260 -40 {lab=#net6}
N -220 30 -70 10 {lab=S}
N -850 -180 -850 -110 {lab=S}
N -850 -110 -850 20 {lab=S}
N -850 -410 -850 -250 {lab=#net3}
N -850 -520 -850 -410 {lab=#net3}
N -850 -520 -10 -520 {lab=#net3}
N -10 -520 -0 -100 {lab=#net3}
N -0 -100 190 -100 {lab=#net3}
N 620 -300 620 -30 {lab=B}
N 320 -150 620 -290 {lab=B}
N 190 -150 620 -240 {lab=B}
N 60 -150 620 -270 {lab=B}
N 130 -40 620 -200 {lab=B}
N 300 -40 620 -30 {lab=B}
C {nmos_3p3.sym} 40 -150 0 0 {name=M50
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
model=nmos_3p3
spiceprefix=X
}
C {nmos_3p3.sym} 170 -150 0 0 {name=M51
L=0.28u
W=1.9195u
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
C {nmos_3p3.sym} 300 -150 0 0 {name=M52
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
model=nmos_3p3
spiceprefix=X
}
C {nmos_3p3.sym} 110 -40 0 0 {name=M53
L=0.28u
W=2u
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
C {nmos_3p3.sym} 280 -40 0 0 {name=M54
L=0.28u
W=1.625u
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
C {iopin.sym} 490 10 0 0 {name=p2 lab=S}
C {iopin.sym} 340 -220 0 0 {name=p3 lab=D}
C {iopin.sym} 620 -300 0 0 {name=p4 lab=B}
C {iopin.sym} -320 -460 0 0 {name=p5 lab=VDD}
C {iopin.sym} -350 -30 0 0 {name=p6 lab=VSS}
C {ipin.sym} -750 -390 0 0 {name=p7 lab=K0}
C {ipin.sym} -750 -310 0 0 {name=p8 lab=K1}
C {ipin.sym} -750 -230 0 0 {name=p9 lab=K2}
C {ipin.sym} -750 -160 0 0 {name=p10 lab=K3}
C {ipin.sym} -750 -90 0 0 {name=p11 lab=K4}
