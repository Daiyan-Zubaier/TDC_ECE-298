v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Loaded system medium chain and shared encoder} -300 -150 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -300 -45 0 0 0.2 0.2 {}
C {generated/tdc_medium.sym} 0 0 0 0 {name=Xdut}
C {ipin.sym} -180 0 0 0 {name=L_Xdut_0 lab=launch}
C {ipin.sym} -180 24 0 0 {name=L_Xdut_1 lab=capture}
C {lab_pin.sym} 180 0 2 0 {name=L_Xdut_2 lab=therm_0}
C {lab_pin.sym} 180 24 2 0 {name=L_Xdut_3 lab=therm_1}
C {lab_pin.sym} 180 48 2 0 {name=L_Xdut_4 lab=therm_2}
C {lab_pin.sym} 180 72 2 0 {name=L_Xdut_5 lab=therm_3}
C {lab_pin.sym} 180 96 2 0 {name=L_Xdut_6 lab=therm_4}
C {lab_pin.sym} 180 120 2 0 {name=L_Xdut_7 lab=therm_5}
C {lab_pin.sym} 180 144 2 0 {name=L_Xdut_8 lab=therm_6}
C {lab_pin.sym} 180 168 2 0 {name=L_Xdut_9 lab=therm_7}
C {lab_pin.sym} 180 192 2 0 {name=L_Xdut_10 lab=therm_8}
C {lab_pin.sym} 180 216 2 0 {name=L_Xdut_11 lab=therm_9}
C {lab_pin.sym} 180 240 2 0 {name=L_Xdut_12 lab=therm_10}
C {lab_pin.sym} 180 264 2 0 {name=L_Xdut_13 lab=therm_11}
C {lab_pin.sym} 180 288 2 0 {name=L_Xdut_14 lab=therm_12}
C {lab_pin.sym} 180 312 2 0 {name=L_Xdut_15 lab=therm_13}
C {lab_pin.sym} 180 336 2 0 {name=L_Xdut_16 lab=therm_14}
C {lab_pin.sym} 180 360 2 0 {name=L_Xdut_17 lab=therm_15}
C {ipin.sym} -180 48 0 0 {name=L_Xdut_18 lab=VDD}
C {ipin.sym} -180 72 0 0 {name=L_Xdut_19 lab=VSS}
C {generated/therm_encoder.sym} 600 0 0 0 {name=Xencoder}
C {lab_pin.sym} 420 0 0 0 {name=L_Xencoder_0 lab=therm_0}
C {lab_pin.sym} 420 24 0 0 {name=L_Xencoder_1 lab=therm_1}
C {lab_pin.sym} 420 48 0 0 {name=L_Xencoder_2 lab=therm_2}
C {lab_pin.sym} 420 72 0 0 {name=L_Xencoder_3 lab=therm_3}
C {lab_pin.sym} 420 96 0 0 {name=L_Xencoder_4 lab=therm_4}
C {lab_pin.sym} 420 120 0 0 {name=L_Xencoder_5 lab=therm_5}
C {lab_pin.sym} 420 144 0 0 {name=L_Xencoder_6 lab=therm_6}
C {lab_pin.sym} 420 168 0 0 {name=L_Xencoder_7 lab=therm_7}
C {lab_pin.sym} 420 192 0 0 {name=L_Xencoder_8 lab=therm_8}
C {lab_pin.sym} 420 216 0 0 {name=L_Xencoder_9 lab=therm_9}
C {lab_pin.sym} 420 240 0 0 {name=L_Xencoder_10 lab=therm_10}
C {lab_pin.sym} 420 264 0 0 {name=L_Xencoder_11 lab=therm_11}
C {lab_pin.sym} 420 288 0 0 {name=L_Xencoder_12 lab=therm_12}
C {lab_pin.sym} 420 312 0 0 {name=L_Xencoder_13 lab=therm_13}
C {lab_pin.sym} 420 336 0 0 {name=L_Xencoder_14 lab=therm_14}
C {lab_pin.sym} 420 360 0 0 {name=L_Xencoder_15 lab=therm_15}
C {opin.sym} 780 0 0 0 {name=L_Xencoder_16 lab=code_0}
C {opin.sym} 780 24 0 0 {name=L_Xencoder_17 lab=code_1}
C {opin.sym} 780 48 0 0 {name=L_Xencoder_18 lab=code_2}
C {opin.sym} 780 72 0 0 {name=L_Xencoder_19 lab=code_3}
C {opin.sym} 780 96 0 0 {name=L_Xencoder_20 lab=overflow}
C {opin.sym} 780 120 0 0 {name=L_Xencoder_21 lab=bubble}
C {lab_pin.sym} 420 384 0 0 {name=L_Xencoder_22 lab=VDD}
C {lab_pin.sym} 420 408 0 0 {name=L_Xencoder_23 lab=VSS}
C {code.sym} -300 2340 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vlaunch launch 0 PULSE(0 3.3 5n 20p 20p 100n 400n)
Vcapture capture 0 PULSE(0 3.3 12n 20p 20p 100n 400n)
.tran 0.02n 110n 0 0.02n
.save v(launch) v(capture) v(xdut.taps_0) v(xdut.taps_1) v(xdut.taps_2) v(xdut.taps_3) v(xdut.taps_4) v(xdut.taps_5) v(xdut.taps_6) v(xdut.taps_7) v(xdut.taps_8) v(xdut.taps_9) v(xdut.taps_10) v(xdut.taps_11) v(xdut.taps_12) v(xdut.taps_13) v(xdut.taps_14) v(xdut.taps_15) v(xdut.taps_16) v(xdut.taps_17) v(xdut.taps_18) v(xdut.taps_19) v(xdut.taps_20) v(xdut.taps_21) v(xdut.taps_22) v(xdut.taps_23) v(xdut.taps_24) v(xdut.taps_25) v(xdut.taps_26) v(xdut.taps_27) v(xdut.taps_28) v(xdut.taps_29) v(xdut.taps_30) v(xdut.taps_31) v(therm_0) v(therm_1) v(therm_2) v(therm_3) v(therm_4) v(therm_5) v(therm_6) v(therm_7) v(therm_8) v(therm_9) v(therm_10) v(therm_11) v(therm_12) v(therm_13) v(therm_14) v(therm_15) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble) i(VDD)
.meas tran tap0 WHEN v(xdut.taps_0)=1.65 RISE=1
.meas tran tap1 WHEN v(xdut.taps_1)=1.65 RISE=1
.meas tran tap2 WHEN v(xdut.taps_2)=1.65 RISE=1
.meas tran tap3 WHEN v(xdut.taps_3)=1.65 RISE=1
.meas tran tap4 WHEN v(xdut.taps_4)=1.65 RISE=1
.meas tran tap5 WHEN v(xdut.taps_5)=1.65 RISE=1
.meas tran tap6 WHEN v(xdut.taps_6)=1.65 RISE=1
.meas tran tap7 WHEN v(xdut.taps_7)=1.65 RISE=1
.meas tran tap8 WHEN v(xdut.taps_8)=1.65 RISE=1
.meas tran tap9 WHEN v(xdut.taps_9)=1.65 RISE=1
.meas tran tap10 WHEN v(xdut.taps_10)=1.65 RISE=1
.meas tran tap11 WHEN v(xdut.taps_11)=1.65 RISE=1
.meas tran tap12 WHEN v(xdut.taps_12)=1.65 RISE=1
.meas tran tap13 WHEN v(xdut.taps_13)=1.65 RISE=1
.meas tran tap14 WHEN v(xdut.taps_14)=1.65 RISE=1
.meas tran tap15 WHEN v(xdut.taps_15)=1.65 RISE=1
.meas tran tap16 WHEN v(xdut.taps_16)=1.65 RISE=1
.meas tran tap17 WHEN v(xdut.taps_17)=1.65 RISE=1
.meas tran tap18 WHEN v(xdut.taps_18)=1.65 RISE=1
.meas tran tap19 WHEN v(xdut.taps_19)=1.65 RISE=1
.meas tran tap20 WHEN v(xdut.taps_20)=1.65 RISE=1
.meas tran tap21 WHEN v(xdut.taps_21)=1.65 RISE=1
.meas tran tap22 WHEN v(xdut.taps_22)=1.65 RISE=1
.meas tran tap23 WHEN v(xdut.taps_23)=1.65 RISE=1
.meas tran tap24 WHEN v(xdut.taps_24)=1.65 RISE=1
.meas tran tap25 WHEN v(xdut.taps_25)=1.65 RISE=1
.meas tran tap26 WHEN v(xdut.taps_26)=1.65 RISE=1
.meas tran tap27 WHEN v(xdut.taps_27)=1.65 RISE=1
.meas tran tap28 WHEN v(xdut.taps_28)=1.65 RISE=1
.meas tran tap29 WHEN v(xdut.taps_29)=1.65 RISE=1
.meas tran tap30 WHEN v(xdut.taps_30)=1.65 RISE=1
.meas tran tap31 WHEN v(xdut.taps_31)=1.65 RISE=1
.meas tran therm_0 FIND v(therm_0) AT=80n
.meas tran therm_1 FIND v(therm_1) AT=80n
.meas tran therm_2 FIND v(therm_2) AT=80n
.meas tran therm_3 FIND v(therm_3) AT=80n
.meas tran therm_4 FIND v(therm_4) AT=80n
.meas tran therm_5 FIND v(therm_5) AT=80n
.meas tran therm_6 FIND v(therm_6) AT=80n
.meas tran therm_7 FIND v(therm_7) AT=80n
.meas tran therm_8 FIND v(therm_8) AT=80n
.meas tran therm_9 FIND v(therm_9) AT=80n
.meas tran therm_10 FIND v(therm_10) AT=80n
.meas tran therm_11 FIND v(therm_11) AT=80n
.meas tran therm_12 FIND v(therm_12) AT=80n
.meas tran therm_13 FIND v(therm_13) AT=80n
.meas tran therm_14 FIND v(therm_14) AT=80n
.meas tran therm_15 FIND v(therm_15) AT=80n
.meas tran code_0 FIND v(code_0) AT=80n
.meas tran code_1 FIND v(code_1) AT=80n
.meas tran code_2 FIND v(code_2) AT=80n
.meas tran code_3 FIND v(code_3) AT=80n
.meas tran overflow FIND v(overflow) AT=80n
.meas tran bubble FIND v(bubble) AT=80n
.control
set filetype=binary
set numdgt=15
run
write medium.raw
set wr_singlescale
set wr_vecnames
wrdata medium.dat v(launch) v(capture) v(xdut.taps_0) v(xdut.taps_1) v(xdut.taps_2) v(xdut.taps_3) v(xdut.taps_4) v(xdut.taps_5) v(xdut.taps_6) v(xdut.taps_7) v(xdut.taps_8) v(xdut.taps_9) v(xdut.taps_10) v(xdut.taps_11) v(xdut.taps_12) v(xdut.taps_13) v(xdut.taps_14) v(xdut.taps_15) v(xdut.taps_16) v(xdut.taps_17) v(xdut.taps_18) v(xdut.taps_19) v(xdut.taps_20) v(xdut.taps_21) v(xdut.taps_22) v(xdut.taps_23) v(xdut.taps_24) v(xdut.taps_25) v(xdut.taps_26) v(xdut.taps_27) v(xdut.taps_28) v(xdut.taps_29) v(xdut.taps_30) v(xdut.taps_31) v(therm_0) v(therm_1) v(therm_2) v(therm_3) v(therm_4) v(therm_5) v(therm_6) v(therm_7) v(therm_8) v(therm_9) v(therm_10) v(therm_11) v(therm_12) v(therm_13) v(therm_14) v(therm_15) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble) i(VDD)
quit
.endc
"}
C {launcher.sym} 0 502 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves medium"}
T {Launch and capture} 1200 -28 0 0 0.23 0.23 {}
B 2 1200 0 2300 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5"
node="launch
capture"
digital=1
rainbow=1}
T {Loaded cells 0 to 7} 1200 252 0 0 0.23 0.23 {}
B 2 1200 280 2300 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11"
node="xdut.taps_0
xdut.taps_1
xdut.taps_2
xdut.taps_3
xdut.taps_4
xdut.taps_5
xdut.taps_6
xdut.taps_7"
digital=0
rainbow=0}
T {Loaded cells 8 to 15} 1200 532 0 0 0.23 0.23 {}
B 2 1200 560 2300 790 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11"
node="xdut.taps_8
xdut.taps_9
xdut.taps_10
xdut.taps_11
xdut.taps_12
xdut.taps_13
xdut.taps_14
xdut.taps_15"
digital=0
rainbow=0}
T {Loaded cells 16 to 23} 1200 812 0 0 0.23 0.23 {}
B 2 1200 840 2300 1070 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11"
node="xdut.taps_16
xdut.taps_17
xdut.taps_18
xdut.taps_19
xdut.taps_20
xdut.taps_21
xdut.taps_22
xdut.taps_23"
digital=0
rainbow=0}
T {Loaded cells 24 to 31} 1200 1092 0 0 0.23 0.23 {}
B 2 1200 1120 2300 1350 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11"
node="xdut.taps_24
xdut.taps_25
xdut.taps_26
xdut.taps_27
xdut.taps_28
xdut.taps_29
xdut.taps_30
xdut.taps_31"
digital=0
rainbow=0}
T {Captured thermometer (first tap is therm_0)} 1200 1372 0 0 0.23 0.23 {}
B 2 1200 1400 2300 1630 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12 13 14 15 4 5 6 7"
node="therm_0
therm_1
therm_2
therm_3
therm_4
therm_5
therm_6
therm_7
therm_8
therm_9
therm_10
therm_11
therm_12
therm_13
therm_14
therm_15"
digital=1
rainbow=1}
T {Shared encoder and flags} 1200 1652 0 0 0.23 0.23 {}
B 2 1200 1680 2300 1910 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9"
node="code_0
code_1
code_2
code_3
overflow
bubble"
digital=0
rainbow=0}
T {Supply current} 1200 1932 0 0 0.23 0.23 {}
B 2 1200 1960 2300 2190 {flags=graph
y1=-0.001
y2=0.001
ypos1=-0.001
ypos2=0.001
x1=0
x2=5e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4"
node="i(vdd)"
digital=0
rainbow=0}
