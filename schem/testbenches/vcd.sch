v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {VCTRL supply island with 5 fF output load} -300 -150 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -300 -45 0 0 0.2 0.2 {}
C {generated/tdc_vcd.sym} 0 0 0 0 {name=Xdelay}
C {ipin.sym} -180 0 0 0 {name=L_Xdelay_0 lab=launch}
C {ipin.sym} -180 24 0 0 {name=L_Xdelay_1 lab=VCTRL}
C {opin.sym} 180 0 0 0 {name=L_Xdelay_2 lab=delayed}
C {ipin.sym} -180 48 0 0 {name=L_Xdelay_3 lab=VDD}
C {ipin.sym} -180 72 0 0 {name=L_Xdelay_4 lab=VSS}
C {code.sym} -300 940 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vinput input 0 PULSE(0 3.3 5n 20p 20p 60n 200n)
VCTRL VCTRL 0 2.8
Xdriver input launch VDD VDD VSS VSS gf180mcu_fd_sc_mcu7t5v0__buf_4
Cload delayed 0 5f
.option method=gear maxord=2
.tran 0.005n 100n 0 0.005n
.save v(launch) v(delayed) v(VCTRL) v(xdelay.delayed_1) v(xdelay.delayed_2) i(VDD) i(VCTRL)
.meas tran delay TRIG v(launch) VAL=1.65 RISE=1 TARG v(delayed) VAL=1.65 RISE=1
.meas tran rise TRIG v(delayed) VAL=0.33 RISE=1 TARG v(delayed) VAL=2.9699999999999998 RISE=1
.meas tran fall TRIG v(delayed) VAL=2.9699999999999998 FALL=1 TARG v(delayed) VAL=0.33 FALL=1
.meas tran high FIND v(delayed) AT=50n
.meas tran low FIND v(delayed) AT=90n
.control
set filetype=binary
set numdgt=15
run
write vcd.raw
set wr_singlescale
set wr_vecnames
wrdata vcd.dat v(launch) v(delayed) v(VCTRL) v(xdelay.delayed_1) v(xdelay.delayed_2) i(VDD) i(VCTRL)
quit
.endc
"}
C {launcher.sym} 0 166 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves vcd"}
T {Launch, delayed output and control supply} 600 -28 0 0 0.23 0.23 {}
B 2 600 0 1700 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=1e-07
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
T {Internal supply-island nodes} 600 252 0 0 0.23 0.23 {}
B 2 600 280 1700 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=1e-07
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
T {Core and control source currents} 600 532 0 0 0.23 0.23 {}
B 2 600 560 1700 790 {flags=graph
y1=-0.001
y2=0.001
ypos1=-0.001
ypos2=0.001
x1=0
x2=1e-07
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
