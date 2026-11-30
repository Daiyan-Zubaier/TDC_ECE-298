v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {4-bit falling-edge counter: reset, hold, rollover} -300 -150 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -300 -45 0 0 0.2 0.2 {}
C {generated/tdc_coarse_counter.sym} 0 0 0 0 {name=Xdut}
C {ipin.sym} -180 0 0 0 {name=L_Xdut_0 lab=clk}
C {ipin.sym} -180 24 0 0 {name=L_Xdut_1 lab=arm_n}
C {ipin.sym} -180 48 0 0 {name=L_Xdut_2 lab=enable}
C {opin.sym} 180 0 0 0 {name=L_Xdut_3 lab=count_0}
C {opin.sym} 180 24 0 0 {name=L_Xdut_4 lab=count_1}
C {opin.sym} 180 48 0 0 {name=L_Xdut_5 lab=count_2}
C {opin.sym} 180 72 0 0 {name=L_Xdut_6 lab=count_3}
C {ipin.sym} -180 72 0 0 {name=L_Xdut_7 lab=VDD}
C {ipin.sym} -180 96 0 0 {name=L_Xdut_8 lab=VSS}
C {code.sym} -300 660 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vclk clk 0 PULSE(0 3.3 5n 20p 20p 9.98n 20n)
Varm arm_n 0 PWL(0 0 12n 0 12.02n 3.3 362n 3.3 362.02n 0)
Ven enable 0 PWL(0 3.3 337n 3.3 337.02n 0)
.tran 0.1n 405n 0 0.1n
.save v(clk) v(arm_n) v(enable) v(count_0) v(count_1) v(count_2) v(count_3)
.meas tran reset_0 FIND v(count_0) AT=10n
.meas tran reset_1 FIND v(count_1) AT=10n
.meas tran reset_2 FIND v(count_2) AT=10n
.meas tran reset_3 FIND v(count_3) AT=10n
.meas tran fall_1_0 FIND v(count_0) AT=19n
.meas tran fall_1_1 FIND v(count_1) AT=19n
.meas tran fall_1_2 FIND v(count_2) AT=19n
.meas tran fall_1_3 FIND v(count_3) AT=19n
.meas tran rise_hold_1_0 FIND v(count_0) AT=29n
.meas tran rise_hold_1_1 FIND v(count_1) AT=29n
.meas tran rise_hold_1_2 FIND v(count_2) AT=29n
.meas tran rise_hold_1_3 FIND v(count_3) AT=29n
.meas tran fall_2_0 FIND v(count_0) AT=39n
.meas tran fall_2_1 FIND v(count_1) AT=39n
.meas tran fall_2_2 FIND v(count_2) AT=39n
.meas tran fall_2_3 FIND v(count_3) AT=39n
.meas tran rise_hold_2_0 FIND v(count_0) AT=49n
.meas tran rise_hold_2_1 FIND v(count_1) AT=49n
.meas tran rise_hold_2_2 FIND v(count_2) AT=49n
.meas tran rise_hold_2_3 FIND v(count_3) AT=49n
.meas tran fall_3_0 FIND v(count_0) AT=59n
.meas tran fall_3_1 FIND v(count_1) AT=59n
.meas tran fall_3_2 FIND v(count_2) AT=59n
.meas tran fall_3_3 FIND v(count_3) AT=59n
.meas tran rise_hold_3_0 FIND v(count_0) AT=69n
.meas tran rise_hold_3_1 FIND v(count_1) AT=69n
.meas tran rise_hold_3_2 FIND v(count_2) AT=69n
.meas tran rise_hold_3_3 FIND v(count_3) AT=69n
.meas tran fall_4_0 FIND v(count_0) AT=79n
.meas tran fall_4_1 FIND v(count_1) AT=79n
.meas tran fall_4_2 FIND v(count_2) AT=79n
.meas tran fall_4_3 FIND v(count_3) AT=79n
.meas tran rise_hold_4_0 FIND v(count_0) AT=89n
.meas tran rise_hold_4_1 FIND v(count_1) AT=89n
.meas tran rise_hold_4_2 FIND v(count_2) AT=89n
.meas tran rise_hold_4_3 FIND v(count_3) AT=89n
.meas tran fall_5_0 FIND v(count_0) AT=99n
.meas tran fall_5_1 FIND v(count_1) AT=99n
.meas tran fall_5_2 FIND v(count_2) AT=99n
.meas tran fall_5_3 FIND v(count_3) AT=99n
.meas tran rise_hold_5_0 FIND v(count_0) AT=109n
.meas tran rise_hold_5_1 FIND v(count_1) AT=109n
.meas tran rise_hold_5_2 FIND v(count_2) AT=109n
.meas tran rise_hold_5_3 FIND v(count_3) AT=109n
.meas tran fall_6_0 FIND v(count_0) AT=119n
.meas tran fall_6_1 FIND v(count_1) AT=119n
.meas tran fall_6_2 FIND v(count_2) AT=119n
.meas tran fall_6_3 FIND v(count_3) AT=119n
.meas tran rise_hold_6_0 FIND v(count_0) AT=129n
.meas tran rise_hold_6_1 FIND v(count_1) AT=129n
.meas tran rise_hold_6_2 FIND v(count_2) AT=129n
.meas tran rise_hold_6_3 FIND v(count_3) AT=129n
.meas tran fall_7_0 FIND v(count_0) AT=139n
.meas tran fall_7_1 FIND v(count_1) AT=139n
.meas tran fall_7_2 FIND v(count_2) AT=139n
.meas tran fall_7_3 FIND v(count_3) AT=139n
.meas tran rise_hold_7_0 FIND v(count_0) AT=149n
.meas tran rise_hold_7_1 FIND v(count_1) AT=149n
.meas tran rise_hold_7_2 FIND v(count_2) AT=149n
.meas tran rise_hold_7_3 FIND v(count_3) AT=149n
.meas tran fall_8_0 FIND v(count_0) AT=159n
.meas tran fall_8_1 FIND v(count_1) AT=159n
.meas tran fall_8_2 FIND v(count_2) AT=159n
.meas tran fall_8_3 FIND v(count_3) AT=159n
.meas tran rise_hold_8_0 FIND v(count_0) AT=169n
.meas tran rise_hold_8_1 FIND v(count_1) AT=169n
.meas tran rise_hold_8_2 FIND v(count_2) AT=169n
.meas tran rise_hold_8_3 FIND v(count_3) AT=169n
.meas tran fall_9_0 FIND v(count_0) AT=179n
.meas tran fall_9_1 FIND v(count_1) AT=179n
.meas tran fall_9_2 FIND v(count_2) AT=179n
.meas tran fall_9_3 FIND v(count_3) AT=179n
.meas tran rise_hold_9_0 FIND v(count_0) AT=189n
.meas tran rise_hold_9_1 FIND v(count_1) AT=189n
.meas tran rise_hold_9_2 FIND v(count_2) AT=189n
.meas tran rise_hold_9_3 FIND v(count_3) AT=189n
.meas tran fall_10_0 FIND v(count_0) AT=199n
.meas tran fall_10_1 FIND v(count_1) AT=199n
.meas tran fall_10_2 FIND v(count_2) AT=199n
.meas tran fall_10_3 FIND v(count_3) AT=199n
.meas tran rise_hold_10_0 FIND v(count_0) AT=209n
.meas tran rise_hold_10_1 FIND v(count_1) AT=209n
.meas tran rise_hold_10_2 FIND v(count_2) AT=209n
.meas tran rise_hold_10_3 FIND v(count_3) AT=209n
.meas tran fall_11_0 FIND v(count_0) AT=219n
.meas tran fall_11_1 FIND v(count_1) AT=219n
.meas tran fall_11_2 FIND v(count_2) AT=219n
.meas tran fall_11_3 FIND v(count_3) AT=219n
.meas tran rise_hold_11_0 FIND v(count_0) AT=229n
.meas tran rise_hold_11_1 FIND v(count_1) AT=229n
.meas tran rise_hold_11_2 FIND v(count_2) AT=229n
.meas tran rise_hold_11_3 FIND v(count_3) AT=229n
.meas tran fall_12_0 FIND v(count_0) AT=239n
.meas tran fall_12_1 FIND v(count_1) AT=239n
.meas tran fall_12_2 FIND v(count_2) AT=239n
.meas tran fall_12_3 FIND v(count_3) AT=239n
.meas tran rise_hold_12_0 FIND v(count_0) AT=249n
.meas tran rise_hold_12_1 FIND v(count_1) AT=249n
.meas tran rise_hold_12_2 FIND v(count_2) AT=249n
.meas tran rise_hold_12_3 FIND v(count_3) AT=249n
.meas tran fall_13_0 FIND v(count_0) AT=259n
.meas tran fall_13_1 FIND v(count_1) AT=259n
.meas tran fall_13_2 FIND v(count_2) AT=259n
.meas tran fall_13_3 FIND v(count_3) AT=259n
.meas tran rise_hold_13_0 FIND v(count_0) AT=269n
.meas tran rise_hold_13_1 FIND v(count_1) AT=269n
.meas tran rise_hold_13_2 FIND v(count_2) AT=269n
.meas tran rise_hold_13_3 FIND v(count_3) AT=269n
.meas tran fall_14_0 FIND v(count_0) AT=279n
.meas tran fall_14_1 FIND v(count_1) AT=279n
.meas tran fall_14_2 FIND v(count_2) AT=279n
.meas tran fall_14_3 FIND v(count_3) AT=279n
.meas tran rise_hold_14_0 FIND v(count_0) AT=289n
.meas tran rise_hold_14_1 FIND v(count_1) AT=289n
.meas tran rise_hold_14_2 FIND v(count_2) AT=289n
.meas tran rise_hold_14_3 FIND v(count_3) AT=289n
.meas tran fall_15_0 FIND v(count_0) AT=299n
.meas tran fall_15_1 FIND v(count_1) AT=299n
.meas tran fall_15_2 FIND v(count_2) AT=299n
.meas tran fall_15_3 FIND v(count_3) AT=299n
.meas tran rise_hold_15_0 FIND v(count_0) AT=309n
.meas tran rise_hold_15_1 FIND v(count_1) AT=309n
.meas tran rise_hold_15_2 FIND v(count_2) AT=309n
.meas tran rise_hold_15_3 FIND v(count_3) AT=309n
.meas tran fall_16_0 FIND v(count_0) AT=319n
.meas tran fall_16_1 FIND v(count_1) AT=319n
.meas tran fall_16_2 FIND v(count_2) AT=319n
.meas tran fall_16_3 FIND v(count_3) AT=319n
.meas tran rise_hold_16_0 FIND v(count_0) AT=329n
.meas tran rise_hold_16_1 FIND v(count_1) AT=329n
.meas tran rise_hold_16_2 FIND v(count_2) AT=329n
.meas tran rise_hold_16_3 FIND v(count_3) AT=329n
.meas tran disabled_0 FIND v(count_0) AT=359n
.meas tran disabled_1 FIND v(count_1) AT=359n
.meas tran disabled_2 FIND v(count_2) AT=359n
.meas tran disabled_3 FIND v(count_3) AT=359n
.meas tran asynchronous_reset_0 FIND v(count_0) AT=369n
.meas tran asynchronous_reset_1 FIND v(count_1) AT=369n
.meas tran asynchronous_reset_2 FIND v(count_2) AT=369n
.meas tran asynchronous_reset_3 FIND v(count_3) AT=369n
.control
set filetype=binary
set numdgt=15
run
write coarse_counter.raw
set wr_singlescale
set wr_vecnames
wrdata coarse_counter.dat v(clk) v(arm_n) v(enable) v(count_0) v(count_1) v(count_2) v(count_3)
quit
.endc
"}
C {launcher.sym} 0 190 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves coarse_counter"}
T {Clock, reset and enable} 600 -28 0 0 0.23 0.23 {}
B 2 600 0 1700 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=4.05e-07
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
node="clk
arm_n
enable"
digital=0
rainbow=0}
T {Counter bits, least significant first} 600 252 0 0 0.23 0.23 {}
B 2 600 280 1700 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=4.05e-07
divx=8
divy=4
subdivx=2
subdivy=1
unitx=1
unity=1
xlabmag=1
ylabmag=1
dataset=-1
color="4 5 6 7"
node="count_0
count_1
count_2
count_3"
digital=1
rainbow=1}
