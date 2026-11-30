v {xschem version=3.4.4 file_version=1.2
}
G {}
K {}
V {}
S {}
E {}
B 2 1800 0 2900 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6"
node="launch
delayed
VCTRL"
digital=0
rainbow=0}
B 2 1800 280 2900 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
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
node="xdelay.delayed_1
xdelay.delayed_2"
digital=0
rainbow=0}
B 2 1800 560 2900 790 {flags=graph
y1=-0.001
y2=0.001
ypos1=-0.001
ypos2=0.001
x1=1.06757e-09
x2=1.78449e-08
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
node="i(vdd)
i(vctrl)"
digital=0
rainbow=0}
B 2 1800 840 2900 1070 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12"
node="fine_0
fine_1
fine_2
fine_3
fine_4
fine_5
fine_6
fine_7
fine_8"
digital=0
rainbow=0}
B 2 1800 1120 2900 1350 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12"
node="xdut.slow_0
xdut.slow_1
xdut.slow_2
xdut.slow_3
xdut.slow_4
xdut.slow_5
xdut.slow_6
xdut.slow_7
xdut.slow_8"
digital=0
rainbow=0}
B 2 1800 1400 2900 1630 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7 8 9 10 11 12"
node="xdut.fast_0
xdut.fast_1
xdut.fast_2
xdut.fast_3
xdut.fast_4
xdut.fast_5
xdut.fast_6
xdut.fast_7
xdut.fast_8"
digital=0
rainbow=0}
B 2 1800 1680 2900 1910 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=1.06757e-09
x2=1.78449e-08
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
T {VCTRL supply island with loaded Vernier} -290 -280 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -290 -235 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -290 -205 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -290 -175 0 0 0.2 0.2 {}
T {Launch, delayed output and control supply} 1800 -28 0 0 0.23 0.23 {}
T {Internal supply-island nodes} 1800 252 0 0 0.23 0.23 {}
T {Core and control source currents} 1800 532 0 0 0.23 0.23 {}
T {All nine comparisons} 1800 812 0 0 0.23 0.23 {}
T {Slow chain} 1800 1092 0 0 0.23 0.23 {}
T {Fast chain} 1800 1372 0 0 0.23 0.23 {}
T {Code and status} 1800 1652 0 0 0.23 0.23 {}
C {generated/tdc_vcd.sym} 0 0 0 0 {name=Xdelay}
C {ipin.sym} -180 0 0 0 {name=L_Xdelay_0 lab=launch}
C {ipin.sym} -180 24 0 0 {name=L_Xdelay_1 lab=VCTRL}
C {lab_pin.sym} 180 0 2 0 {name=L_Xdelay_2 lab=delayed}
C {ipin.sym} -180 48 0 0 {name=L_Xdelay_3 lab=VDD}
C {ipin.sym} -180 72 0 0 {name=L_Xdelay_4 lab=VSS}
C {generated/tdc_vernier.sym} 600 0 0 0 {name=Xdut}
C {lab_pin.sym} 420 0 0 0 {name=L_Xdut_0 lab=launch}
C {lab_pin.sym} 420 24 0 0 {name=L_Xdut_1 lab=delayed}
C {lab_pin.sym} 780 0 2 0 {name=L_Xdut_2 lab=fine_0}
C {lab_pin.sym} 780 24 2 0 {name=L_Xdut_3 lab=fine_1}
C {lab_pin.sym} 780 48 2 0 {name=L_Xdut_4 lab=fine_2}
C {lab_pin.sym} 780 72 2 0 {name=L_Xdut_5 lab=fine_3}
C {lab_pin.sym} 780 96 2 0 {name=L_Xdut_6 lab=fine_4}
C {lab_pin.sym} 780 120 2 0 {name=L_Xdut_7 lab=fine_5}
C {lab_pin.sym} 780 144 2 0 {name=L_Xdut_8 lab=fine_6}
C {lab_pin.sym} 780 168 2 0 {name=L_Xdut_9 lab=fine_7}
C {lab_pin.sym} 780 192 2 0 {name=L_Xdut_10 lab=fine_8}
C {lab_pin.sym} 420 48 0 0 {name=L_Xdut_11 lab=VDD}
C {lab_pin.sym} 420 72 0 0 {name=L_Xdut_12 lab=VSS}
C {generated/fine_encoder.sym} 1200 0 0 0 {name=Xencoder}
C {lab_pin.sym} 1020 0 0 0 {name=L_Xencoder_0 lab=fine_0}
C {lab_pin.sym} 1020 24 0 0 {name=L_Xencoder_1 lab=fine_1}
C {lab_pin.sym} 1020 48 0 0 {name=L_Xencoder_2 lab=fine_2}
C {lab_pin.sym} 1020 72 0 0 {name=L_Xencoder_3 lab=fine_3}
C {lab_pin.sym} 1020 96 0 0 {name=L_Xencoder_4 lab=fine_4}
C {lab_pin.sym} 1020 120 0 0 {name=L_Xencoder_5 lab=fine_5}
C {lab_pin.sym} 1020 144 0 0 {name=L_Xencoder_6 lab=fine_6}
C {lab_pin.sym} 1020 168 0 0 {name=L_Xencoder_7 lab=fine_7}
C {lab_pin.sym} 1020 192 0 0 {name=L_Xencoder_8 lab=fine_8}
C {opin.sym} 1380 0 0 0 {name=L_Xencoder_9 lab=code_0}
C {opin.sym} 1380 24 0 0 {name=L_Xencoder_10 lab=code_1}
C {opin.sym} 1380 48 0 0 {name=L_Xencoder_11 lab=code_2}
C {opin.sym} 1380 72 0 0 {name=L_Xencoder_12 lab=code_3}
C {opin.sym} 1380 96 0 0 {name=L_Xencoder_13 lab=overflow}
C {opin.sym} 1380 120 0 0 {name=L_Xencoder_14 lab=bubble}
C {lab_pin.sym} 1020 216 0 0 {name=L_Xencoder_15 lab=VDD}
C {lab_pin.sym} 1020 240 0 0 {name=L_Xencoder_16 lab=VSS}
C {code.sym} -300 2060 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vinput input 0 PULSE(0 3.3 5n 20p 20p 60n 200n)
VCTRL VCTRL 0 2.8
Xdriver input launch VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__buf_4
Xstatus delayed status VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__buf_4
.option method=gear maxord=2
.tran 0.005n 100n 0 0.005n
.save v(launch) v(delayed) v(VCTRL) v(xdelay.delayed_1) v(xdelay.delayed_2) i(VDD) i(VCTRL) v(fine_0) v(fine_1) v(fine_2) v(fine_3) v(fine_4) v(fine_5) v(fine_6) v(fine_7) v(fine_8) v(xdut.slow_0) v(xdut.slow_1) v(xdut.slow_2) v(xdut.slow_3) v(xdut.slow_4) v(xdut.slow_5) v(xdut.slow_6) v(xdut.slow_7) v(xdut.slow_8) v(xdut.fast_0) v(xdut.fast_1) v(xdut.fast_2) v(xdut.fast_3) v(xdut.fast_4) v(xdut.fast_5) v(xdut.fast_6) v(xdut.fast_7) v(xdut.fast_8) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble)
.meas tran fine_0 FIND v(fine_0) AT=50n
.meas tran fine_1 FIND v(fine_1) AT=50n
.meas tran fine_2 FIND v(fine_2) AT=50n
.meas tran fine_3 FIND v(fine_3) AT=50n
.meas tran fine_4 FIND v(fine_4) AT=50n
.meas tran fine_5 FIND v(fine_5) AT=50n
.meas tran fine_6 FIND v(fine_6) AT=50n
.meas tran fine_7 FIND v(fine_7) AT=50n
.meas tran fine_8 FIND v(fine_8) AT=50n
.meas tran code_0 FIND v(code_0) AT=50n
.meas tran code_1 FIND v(code_1) AT=50n
.meas tran code_2 FIND v(code_2) AT=50n
.meas tran code_3 FIND v(code_3) AT=50n
.meas tran overflow FIND v(overflow) AT=50n
.meas tran bubble FIND v(bubble) AT=50n
.meas tran delay TRIG v(launch) VAL=1.65 RISE=1 TARG v(delayed) VAL=1.65 RISE=1
.meas tran rise TRIG v(delayed) VAL=0.33 RISE=1 TARG v(delayed) VAL=2.9699999999999998 RISE=1
.meas tran fall TRIG v(delayed) VAL=2.9699999999999998 FALL=1 TARG v(delayed) VAL=0.33 FALL=1
.meas tran high FIND v(delayed) AT=50n
.meas tran low FIND v(delayed) AT=90n
.control
set filetype=binary
set numdgt=15
run
write demo.raw
set wr_singlescale
set wr_vecnames
wrdata demo.dat v(launch) v(delayed) v(VCTRL) v(xdelay.delayed_1) v(xdelay.delayed_2) i(VDD) i(VCTRL) v(fine_0) v(fine_1) v(fine_2) v(fine_3) v(fine_4) v(fine_5) v(fine_6) v(fine_7) v(fine_8) v(xdut.slow_0) v(xdut.slow_1) v(xdut.slow_2) v(xdut.slow_3) v(xdut.slow_4) v(xdut.slow_5) v(xdut.slow_6) v(xdut.slow_7) v(xdut.slow_8) v(xdut.fast_0) v(xdut.fast_1) v(xdut.fast_2) v(xdut.fast_3) v(xdut.fast_4) v(xdut.fast_5) v(xdut.fast_6) v(xdut.fast_7) v(xdut.fast_8) v(code_0) v(code_1) v(code_2) v(code_3) v(overflow) v(bubble)
quit
.endc
"}
C {launcher.sym} 0 334 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves demo"}
