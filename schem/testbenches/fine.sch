v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Thirteen-stage Vernier and shared encoder} -300 -150 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -300 -45 0 0 0.2 0.2 {}
C {generated/tdc_vernier.sym} 0 0 0 0 {name=Xdut}
C {ipin.sym} -180 0 0 0 {name=L_Xdut_0 lab=slow_in}
C {ipin.sym} -180 24 0 0 {name=L_Xdut_1 lab=fast_in}
C {lab_pin.sym} 180 0 2 0 {name=L_Xdut_2 lab=fine_0}
C {lab_pin.sym} 180 24 2 0 {name=L_Xdut_3 lab=fine_1}
C {lab_pin.sym} 180 48 2 0 {name=L_Xdut_4 lab=fine_2}
C {lab_pin.sym} 180 72 2 0 {name=L_Xdut_5 lab=fine_3}
C {lab_pin.sym} 180 96 2 0 {name=L_Xdut_6 lab=fine_4}
C {lab_pin.sym} 180 120 2 0 {name=L_Xdut_7 lab=fine_5}
C {lab_pin.sym} 180 144 2 0 {name=L_Xdut_8 lab=fine_6}
C {lab_pin.sym} 180 168 2 0 {name=L_Xdut_9 lab=fine_7}
C {lab_pin.sym} 180 192 2 0 {name=L_Xdut_10 lab=fine_8}
C {lab_pin.sym} 180 216 2 0 {name=L_Xdut_11 lab=fine_9}
C {lab_pin.sym} 180 240 2 0 {name=L_Xdut_12 lab=fine_10}
C {lab_pin.sym} 180 264 2 0 {name=L_Xdut_13 lab=fine_11}
C {lab_pin.sym} 180 288 2 0 {name=L_Xdut_14 lab=fine_12}
C {ipin.sym} -180 48 0 0 {name=L_Xdut_15 lab=VDD}
C {ipin.sym} -180 72 0 0 {name=L_Xdut_16 lab=VSS}
C {generated/fine_encoder.sym} 600 0 0 0 {name=Xencoder}
C {lab_pin.sym} 420 0 0 0 {name=L_Xencoder_0 lab=fine_0}
C {lab_pin.sym} 420 24 0 0 {name=L_Xencoder_1 lab=fine_1}
C {lab_pin.sym} 420 48 0 0 {name=L_Xencoder_2 lab=fine_2}
C {lab_pin.sym} 420 72 0 0 {name=L_Xencoder_3 lab=fine_3}
C {lab_pin.sym} 420 96 0 0 {name=L_Xencoder_4 lab=fine_4}
C {lab_pin.sym} 420 120 0 0 {name=L_Xencoder_5 lab=fine_5}
C {lab_pin.sym} 420 144 0 0 {name=L_Xencoder_6 lab=fine_6}
C {lab_pin.sym} 420 168 0 0 {name=L_Xencoder_7 lab=fine_7}
C {lab_pin.sym} 420 192 0 0 {name=L_Xencoder_8 lab=fine_8}
C {lab_pin.sym} 420 216 0 0 {name=L_Xencoder_9 lab=fine_9}
C {lab_pin.sym} 420 240 0 0 {name=L_Xencoder_10 lab=fine_10}
C {lab_pin.sym} 420 264 0 0 {name=L_Xencoder_11 lab=fine_11}
C {lab_pin.sym} 420 288 0 0 {name=L_Xencoder_12 lab=fine_12}
C {opin.sym} 780 0 0 0 {name=L_Xencoder_13 lab=code_0}
C {opin.sym} 780 24 0 0 {name=L_Xencoder_14 lab=code_1}
C {opin.sym} 780 48 0 0 {name=L_Xencoder_15 lab=code_2}
C {opin.sym} 780 72 0 0 {name=L_Xencoder_16 lab=code_3}
C {opin.sym} 780 96 0 0 {name=L_Xencoder_17 lab=overflow}
C {opin.sym} 780 120 0 0 {name=L_Xencoder_18 lab=bubble}
C {lab_pin.sym} 420 312 0 0 {name=L_Xencoder_19 lab=VDD}
C {lab_pin.sym} 420 336 0 0 {name=L_Xencoder_20 lab=VSS}
C {code.sym} -300 1500 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vslow_in slow_in 0 PULSE(0 3.3 5n 20p 20p 25n 100n)
Vfast_in fast_in 0 PULSE(0 3.3 5.4n 20p 20p 25n 100n)
.tran 0.005n 45n 0 0.005n
.save v(slow_in) v(fast_in) v(xdut.slow_0) v(xdut.slow_1) v(xdut.slow_2) v(xdut.slow_3) v(xdut.slow_4) v(xdut.slow_5) v(xdut.slow_6) v(xdut.slow_7) v(xdut.slow_8) v(xdut.slow_9) v(xdut.slow_10) v(xdut.slow_11) v(xdut.slow_12) v(xdut.fast_0) v(xdut.fast_1) v(xdut.fast_2) v(xdut.fast_3) v(xdut.fast_4) v(xdut.fast_5) v(xdut.fast_6) v(xdut.fast_7) v(xdut.fast_8) v(xdut.fast_9) v(xdut.fast_10) v(xdut.fast_11) v(xdut.fast_12) v(fine_0) v(fine_1) v(fine_2) v(fine_3) v(fine_4) v(fine_5) v(fine_6) v(fine_7) v(fine_8) v(fine_9) v(fine_10) v(fine_11) v(fine_12) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble)
.meas tran slow0 WHEN v(xdut.slow_0)=1.65 RISE=1
.meas tran slow1 WHEN v(xdut.slow_1)=1.65 RISE=1
.meas tran slow2 WHEN v(xdut.slow_2)=1.65 RISE=1
.meas tran slow3 WHEN v(xdut.slow_3)=1.65 RISE=1
.meas tran slow4 WHEN v(xdut.slow_4)=1.65 RISE=1
.meas tran slow5 WHEN v(xdut.slow_5)=1.65 RISE=1
.meas tran slow6 WHEN v(xdut.slow_6)=1.65 RISE=1
.meas tran slow7 WHEN v(xdut.slow_7)=1.65 RISE=1
.meas tran slow8 WHEN v(xdut.slow_8)=1.65 RISE=1
.meas tran slow9 WHEN v(xdut.slow_9)=1.65 RISE=1
.meas tran slow10 WHEN v(xdut.slow_10)=1.65 RISE=1
.meas tran slow11 WHEN v(xdut.slow_11)=1.65 RISE=1
.meas tran slow12 WHEN v(xdut.slow_12)=1.65 RISE=1
.meas tran fast0 WHEN v(xdut.fast_0)=1.65 RISE=1
.meas tran fast1 WHEN v(xdut.fast_1)=1.65 RISE=1
.meas tran fast2 WHEN v(xdut.fast_2)=1.65 RISE=1
.meas tran fast3 WHEN v(xdut.fast_3)=1.65 RISE=1
.meas tran fast4 WHEN v(xdut.fast_4)=1.65 RISE=1
.meas tran fast5 WHEN v(xdut.fast_5)=1.65 RISE=1
.meas tran fast6 WHEN v(xdut.fast_6)=1.65 RISE=1
.meas tran fast7 WHEN v(xdut.fast_7)=1.65 RISE=1
.meas tran fast8 WHEN v(xdut.fast_8)=1.65 RISE=1
.meas tran fast9 WHEN v(xdut.fast_9)=1.65 RISE=1
.meas tran fast10 WHEN v(xdut.fast_10)=1.65 RISE=1
.meas tran fast11 WHEN v(xdut.fast_11)=1.65 RISE=1
.meas tran fast12 WHEN v(xdut.fast_12)=1.65 RISE=1
.meas tran fine_0 FIND v(fine_0) AT=25n
.meas tran fine_1 FIND v(fine_1) AT=25n
.meas tran fine_2 FIND v(fine_2) AT=25n
.meas tran fine_3 FIND v(fine_3) AT=25n
.meas tran fine_4 FIND v(fine_4) AT=25n
.meas tran fine_5 FIND v(fine_5) AT=25n
.meas tran fine_6 FIND v(fine_6) AT=25n
.meas tran fine_7 FIND v(fine_7) AT=25n
.meas tran fine_8 FIND v(fine_8) AT=25n
.meas tran fine_9 FIND v(fine_9) AT=25n
.meas tran fine_10 FIND v(fine_10) AT=25n
.meas tran fine_11 FIND v(fine_11) AT=25n
.meas tran fine_12 FIND v(fine_12) AT=25n
.meas tran code_0 FIND v(code_0) AT=25n
.meas tran code_1 FIND v(code_1) AT=25n
.meas tran code_2 FIND v(code_2) AT=25n
.meas tran code_3 FIND v(code_3) AT=25n
.meas tran overflow FIND v(overflow) AT=25n
.meas tran bubble FIND v(bubble) AT=25n
.control
set filetype=binary
set numdgt=15
run
write fine.raw
set wr_singlescale
set wr_vecnames
wrdata fine.dat v(slow_in) v(fast_in) v(xdut.slow_0) v(xdut.slow_1) v(xdut.slow_2) v(xdut.slow_3) v(xdut.slow_4) v(xdut.slow_5) v(xdut.slow_6) v(xdut.slow_7) v(xdut.slow_8) v(xdut.slow_9) v(xdut.slow_10) v(xdut.slow_11) v(xdut.slow_12) v(xdut.fast_0) v(xdut.fast_1) v(xdut.fast_2) v(xdut.fast_3) v(xdut.fast_4) v(xdut.fast_5) v(xdut.fast_6) v(xdut.fast_7) v(xdut.fast_8) v(xdut.fast_9) v(xdut.fast_10) v(xdut.fast_11) v(xdut.fast_12) v(fine_0) v(fine_1) v(fine_2) v(fine_3) v(fine_4) v(fine_5) v(fine_6) v(fine_7) v(fine_8) v(fine_9) v(fine_10) v(fine_11) v(fine_12) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble)
quit
.endc
"}
C {launcher.sym} 0 430 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves fine"}
T {Input edges} 1200 -28 0 0 0.23 0.23 {}
B 2 1200 0 2300 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=4.5e-09
x2=1.2e-08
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
node="slow_in
fast_in"
digital=0
rainbow=0}
T {Slow path} 1200 252 0 0 0.23 0.23 {}
B 2 1200 280 2300 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=4.5e-09
x2=1.2e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12 13 14 15 4"
node="xdut.slow_0
xdut.slow_1
xdut.slow_2
xdut.slow_3
xdut.slow_4
xdut.slow_5
xdut.slow_6
xdut.slow_7
xdut.slow_8
xdut.slow_9
xdut.slow_10
xdut.slow_11
xdut.slow_12"
digital=0
rainbow=0}
T {Fast path} 1200 532 0 0 0.23 0.23 {}
B 2 1200 560 2300 790 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=4.5e-09
x2=1.2e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12 13 14 15 4"
node="xdut.fast_0
xdut.fast_1
xdut.fast_2
xdut.fast_3
xdut.fast_4
xdut.fast_5
xdut.fast_6
xdut.fast_7
xdut.fast_8
xdut.fast_9
xdut.fast_10
xdut.fast_11
xdut.fast_12"
digital=0
rainbow=0}
T {All comparator outputs} 1200 812 0 0 0.23 0.23 {}
B 2 1200 840 2300 1070 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=4.5e-09
x2=1.2e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12 13 14 15 4"
node="fine_0
fine_1
fine_2
fine_3
fine_4
fine_5
fine_6
fine_7
fine_8
fine_9
fine_10
fine_11
fine_12"
digital=1
rainbow=1}
T {Code and validity} 1200 1092 0 0 0.23 0.23 {}
B 2 1200 1120 2300 1350 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=4.5e-09
x2=1.2e-08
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
digital=1
rainbow=1}
