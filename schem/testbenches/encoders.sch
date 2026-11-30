v {xschem version=3.4.4 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {Shared medium/fine encoders: valid codes, saturation and bubbles} -300 -150 0 0 0.4 0.4 {}
T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}
T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}
T {Input arrows mark sources in SIM code; output arrows mark observed outputs.} -300 -45 0 0 0.2 0.2 {}
C {generated/therm_encoder.sym} 0 0 0 0 {name=Xm}
C {ipin.sym} -180 0 0 0 {name=L_Xm_0 lab=m_therm_0}
C {ipin.sym} -180 24 0 0 {name=L_Xm_1 lab=m_therm_1}
C {ipin.sym} -180 48 0 0 {name=L_Xm_2 lab=m_therm_2}
C {ipin.sym} -180 72 0 0 {name=L_Xm_3 lab=m_therm_3}
C {ipin.sym} -180 96 0 0 {name=L_Xm_4 lab=m_therm_4}
C {ipin.sym} -180 120 0 0 {name=L_Xm_5 lab=m_therm_5}
C {ipin.sym} -180 144 0 0 {name=L_Xm_6 lab=m_therm_6}
C {ipin.sym} -180 168 0 0 {name=L_Xm_7 lab=m_therm_7}
C {ipin.sym} -180 192 0 0 {name=L_Xm_8 lab=m_therm_8}
C {ipin.sym} -180 216 0 0 {name=L_Xm_9 lab=m_therm_9}
C {ipin.sym} -180 240 0 0 {name=L_Xm_10 lab=m_therm_10}
C {ipin.sym} -180 264 0 0 {name=L_Xm_11 lab=m_therm_11}
C {ipin.sym} -180 288 0 0 {name=L_Xm_12 lab=m_therm_12}
C {ipin.sym} -180 312 0 0 {name=L_Xm_13 lab=m_therm_13}
C {ipin.sym} -180 336 0 0 {name=L_Xm_14 lab=m_therm_14}
C {ipin.sym} -180 360 0 0 {name=L_Xm_15 lab=m_therm_15}
C {opin.sym} 180 0 0 0 {name=L_Xm_16 lab=m_code_0}
C {opin.sym} 180 24 0 0 {name=L_Xm_17 lab=m_code_1}
C {opin.sym} 180 48 0 0 {name=L_Xm_18 lab=m_code_2}
C {opin.sym} 180 72 0 0 {name=L_Xm_19 lab=m_code_3}
C {opin.sym} 180 96 0 0 {name=L_Xm_20 lab=m_overflow}
C {opin.sym} 180 120 0 0 {name=L_Xm_21 lab=m_bubble}
C {ipin.sym} -180 384 0 0 {name=L_Xm_22 lab=VDD}
C {ipin.sym} -180 408 0 0 {name=L_Xm_23 lab=VSS}
C {generated/fine_encoder.sym} 600 0 0 0 {name=Xf}
C {ipin.sym} 420 0 0 0 {name=L_Xf_0 lab=f_therm_0}
C {ipin.sym} 420 24 0 0 {name=L_Xf_1 lab=f_therm_1}
C {ipin.sym} 420 48 0 0 {name=L_Xf_2 lab=f_therm_2}
C {ipin.sym} 420 72 0 0 {name=L_Xf_3 lab=f_therm_3}
C {ipin.sym} 420 96 0 0 {name=L_Xf_4 lab=f_therm_4}
C {ipin.sym} 420 120 0 0 {name=L_Xf_5 lab=f_therm_5}
C {ipin.sym} 420 144 0 0 {name=L_Xf_6 lab=f_therm_6}
C {ipin.sym} 420 168 0 0 {name=L_Xf_7 lab=f_therm_7}
C {ipin.sym} 420 192 0 0 {name=L_Xf_8 lab=f_therm_8}
C {ipin.sym} 420 216 0 0 {name=L_Xf_9 lab=f_therm_9}
C {ipin.sym} 420 240 0 0 {name=L_Xf_10 lab=f_therm_10}
C {ipin.sym} 420 264 0 0 {name=L_Xf_11 lab=f_therm_11}
C {ipin.sym} 420 288 0 0 {name=L_Xf_12 lab=f_therm_12}
C {opin.sym} 780 0 0 0 {name=L_Xf_13 lab=f_code_0}
C {opin.sym} 780 24 0 0 {name=L_Xf_14 lab=f_code_1}
C {opin.sym} 780 48 0 0 {name=L_Xf_15 lab=f_code_2}
C {opin.sym} 780 72 0 0 {name=L_Xf_16 lab=f_code_3}
C {opin.sym} 780 96 0 0 {name=L_Xf_17 lab=f_overflow}
C {opin.sym} 780 120 0 0 {name=L_Xf_18 lab=f_bubble}
C {lab_pin.sym} 420 312 0 0 {name=L_Xf_19 lab=VDD}
C {lab_pin.sym} 420 336 0 0 {name=L_Xf_20 lab=VSS}
C {code.sym} -300 660 0 0 {name=SIM only_toplevel=true value=".include pdk_models.spice
.include circuit_models.spice
VDD VDD 0 3.3
VSS VSS 0 0
.temp 25
.option numdgt=15 measdgt=12
Vm0 m_therm_0 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm1 m_therm_1 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 3.3 365n 3.3 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm2 m_therm_2 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm3 m_therm_3 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 3.3 365n 3.3 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm4 m_therm_4 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm5 m_therm_5 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm6 m_therm_6 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm7 m_therm_7 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm8 m_therm_8 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm9 m_therm_9 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm10 m_therm_10 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm11 m_therm_11 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 3.3 265n 3.3 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm12 m_therm_12 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 3.3 285n 3.3 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm13 m_therm_13 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 3.3 305n 3.3 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm14 m_therm_14 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 3.3 325n 3.3 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 3.3 405n 3.3 405.02n 0.0)
Vm15 m_therm_15 0 PWL(0 0 5n 0.0 5.02n 0.0 25n 0.0 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 3.3 345n 3.3 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 3.3 405n 3.3 405.02n 0.0)
Vf0 f_therm_0 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 0.0 45n 0.0 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf1 f_therm_1 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 0.0 65n 0.0 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf2 f_therm_2 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 0.0 85n 0.0 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 3.3 365n 3.3 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf3 f_therm_3 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 0.0 105n 0.0 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf4 f_therm_4 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 0.0 125n 0.0 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 3.3 365n 3.3 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf5 f_therm_5 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 0.0 145n 0.0 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf6 f_therm_6 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 0.0 165n 0.0 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf7 f_therm_7 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 0.0 185n 0.0 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf8 f_therm_8 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 0.0 205n 0.0 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 3.3 365n 3.3 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf9 f_therm_9 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 0.0 225n 0.0 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf10 f_therm_10 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 0.0 245n 0.0 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 3.3 365n 3.3 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf11 f_therm_11 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 0.0 265n 0.0 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 0.0 365n 0.0 365.02n 0.0 385n 0.0 385.02n 0.0 405n 0.0 405.02n 3.3)
Vf12 f_therm_12 0 PWL(0 0 5n 0.0 5.02n 3.3 25n 3.3 25.02n 3.3 45n 3.3 45.019999999999996n 3.3 65n 3.3 65.02n 3.3 85n 3.3 85.02n 3.3 105n 3.3 105.02n 3.3 125n 3.3 125.02n 3.3 145n 3.3 145.02n 3.3 165n 3.3 165.02n 3.3 185n 3.3 185.02n 3.3 205n 3.3 205.02n 3.3 225n 3.3 225.02n 3.3 245n 3.3 245.02n 3.3 265n 3.3 265.02n 0.0 285n 0.0 285.02n 0.0 305n 0.0 305.02n 0.0 325n 0.0 325.02n 0.0 345n 0.0 345.02n 3.3 365n 3.3 365.02n 3.3 385n 3.3 385.02n 0.0 405n 0.0 405.02n 3.3)
.tran 0.1n 440n 0 0.1n
.save v(m_code_0) v(m_code_1) v(m_code_2) v(m_code_3) v(m_overflow) v(m_bubble) v(f_code_0) v(f_code_1) v(f_code_2) v(f_code_3) v(f_overflow) v(f_bubble)
.meas tran m_pattern0_0 FIND v(m_code_0) AT=19n
.meas tran m_pattern0_1 FIND v(m_code_1) AT=19n
.meas tran m_pattern0_2 FIND v(m_code_2) AT=19n
.meas tran m_pattern0_3 FIND v(m_code_3) AT=19n
.meas tran m_pattern0_4 FIND v(m_overflow) AT=19n
.meas tran m_pattern0_5 FIND v(m_bubble) AT=19n
.meas tran f_pattern0_0 FIND v(f_code_0) AT=19n
.meas tran f_pattern0_1 FIND v(f_code_1) AT=19n
.meas tran f_pattern0_2 FIND v(f_code_2) AT=19n
.meas tran f_pattern0_3 FIND v(f_code_3) AT=19n
.meas tran f_pattern0_4 FIND v(f_overflow) AT=19n
.meas tran f_pattern0_5 FIND v(f_bubble) AT=19n
.meas tran m_pattern1_0 FIND v(m_code_0) AT=39n
.meas tran m_pattern1_1 FIND v(m_code_1) AT=39n
.meas tran m_pattern1_2 FIND v(m_code_2) AT=39n
.meas tran m_pattern1_3 FIND v(m_code_3) AT=39n
.meas tran m_pattern1_4 FIND v(m_overflow) AT=39n
.meas tran m_pattern1_5 FIND v(m_bubble) AT=39n
.meas tran f_pattern1_0 FIND v(f_code_0) AT=39n
.meas tran f_pattern1_1 FIND v(f_code_1) AT=39n
.meas tran f_pattern1_2 FIND v(f_code_2) AT=39n
.meas tran f_pattern1_3 FIND v(f_code_3) AT=39n
.meas tran f_pattern1_4 FIND v(f_overflow) AT=39n
.meas tran f_pattern1_5 FIND v(f_bubble) AT=39n
.meas tran m_pattern2_0 FIND v(m_code_0) AT=59n
.meas tran m_pattern2_1 FIND v(m_code_1) AT=59n
.meas tran m_pattern2_2 FIND v(m_code_2) AT=59n
.meas tran m_pattern2_3 FIND v(m_code_3) AT=59n
.meas tran m_pattern2_4 FIND v(m_overflow) AT=59n
.meas tran m_pattern2_5 FIND v(m_bubble) AT=59n
.meas tran f_pattern2_0 FIND v(f_code_0) AT=59n
.meas tran f_pattern2_1 FIND v(f_code_1) AT=59n
.meas tran f_pattern2_2 FIND v(f_code_2) AT=59n
.meas tran f_pattern2_3 FIND v(f_code_3) AT=59n
.meas tran f_pattern2_4 FIND v(f_overflow) AT=59n
.meas tran f_pattern2_5 FIND v(f_bubble) AT=59n
.meas tran m_pattern3_0 FIND v(m_code_0) AT=79n
.meas tran m_pattern3_1 FIND v(m_code_1) AT=79n
.meas tran m_pattern3_2 FIND v(m_code_2) AT=79n
.meas tran m_pattern3_3 FIND v(m_code_3) AT=79n
.meas tran m_pattern3_4 FIND v(m_overflow) AT=79n
.meas tran m_pattern3_5 FIND v(m_bubble) AT=79n
.meas tran f_pattern3_0 FIND v(f_code_0) AT=79n
.meas tran f_pattern3_1 FIND v(f_code_1) AT=79n
.meas tran f_pattern3_2 FIND v(f_code_2) AT=79n
.meas tran f_pattern3_3 FIND v(f_code_3) AT=79n
.meas tran f_pattern3_4 FIND v(f_overflow) AT=79n
.meas tran f_pattern3_5 FIND v(f_bubble) AT=79n
.meas tran m_pattern4_0 FIND v(m_code_0) AT=99n
.meas tran m_pattern4_1 FIND v(m_code_1) AT=99n
.meas tran m_pattern4_2 FIND v(m_code_2) AT=99n
.meas tran m_pattern4_3 FIND v(m_code_3) AT=99n
.meas tran m_pattern4_4 FIND v(m_overflow) AT=99n
.meas tran m_pattern4_5 FIND v(m_bubble) AT=99n
.meas tran f_pattern4_0 FIND v(f_code_0) AT=99n
.meas tran f_pattern4_1 FIND v(f_code_1) AT=99n
.meas tran f_pattern4_2 FIND v(f_code_2) AT=99n
.meas tran f_pattern4_3 FIND v(f_code_3) AT=99n
.meas tran f_pattern4_4 FIND v(f_overflow) AT=99n
.meas tran f_pattern4_5 FIND v(f_bubble) AT=99n
.meas tran m_pattern5_0 FIND v(m_code_0) AT=119n
.meas tran m_pattern5_1 FIND v(m_code_1) AT=119n
.meas tran m_pattern5_2 FIND v(m_code_2) AT=119n
.meas tran m_pattern5_3 FIND v(m_code_3) AT=119n
.meas tran m_pattern5_4 FIND v(m_overflow) AT=119n
.meas tran m_pattern5_5 FIND v(m_bubble) AT=119n
.meas tran f_pattern5_0 FIND v(f_code_0) AT=119n
.meas tran f_pattern5_1 FIND v(f_code_1) AT=119n
.meas tran f_pattern5_2 FIND v(f_code_2) AT=119n
.meas tran f_pattern5_3 FIND v(f_code_3) AT=119n
.meas tran f_pattern5_4 FIND v(f_overflow) AT=119n
.meas tran f_pattern5_5 FIND v(f_bubble) AT=119n
.meas tran m_pattern6_0 FIND v(m_code_0) AT=139n
.meas tran m_pattern6_1 FIND v(m_code_1) AT=139n
.meas tran m_pattern6_2 FIND v(m_code_2) AT=139n
.meas tran m_pattern6_3 FIND v(m_code_3) AT=139n
.meas tran m_pattern6_4 FIND v(m_overflow) AT=139n
.meas tran m_pattern6_5 FIND v(m_bubble) AT=139n
.meas tran f_pattern6_0 FIND v(f_code_0) AT=139n
.meas tran f_pattern6_1 FIND v(f_code_1) AT=139n
.meas tran f_pattern6_2 FIND v(f_code_2) AT=139n
.meas tran f_pattern6_3 FIND v(f_code_3) AT=139n
.meas tran f_pattern6_4 FIND v(f_overflow) AT=139n
.meas tran f_pattern6_5 FIND v(f_bubble) AT=139n
.meas tran m_pattern7_0 FIND v(m_code_0) AT=159n
.meas tran m_pattern7_1 FIND v(m_code_1) AT=159n
.meas tran m_pattern7_2 FIND v(m_code_2) AT=159n
.meas tran m_pattern7_3 FIND v(m_code_3) AT=159n
.meas tran m_pattern7_4 FIND v(m_overflow) AT=159n
.meas tran m_pattern7_5 FIND v(m_bubble) AT=159n
.meas tran f_pattern7_0 FIND v(f_code_0) AT=159n
.meas tran f_pattern7_1 FIND v(f_code_1) AT=159n
.meas tran f_pattern7_2 FIND v(f_code_2) AT=159n
.meas tran f_pattern7_3 FIND v(f_code_3) AT=159n
.meas tran f_pattern7_4 FIND v(f_overflow) AT=159n
.meas tran f_pattern7_5 FIND v(f_bubble) AT=159n
.meas tran m_pattern8_0 FIND v(m_code_0) AT=179n
.meas tran m_pattern8_1 FIND v(m_code_1) AT=179n
.meas tran m_pattern8_2 FIND v(m_code_2) AT=179n
.meas tran m_pattern8_3 FIND v(m_code_3) AT=179n
.meas tran m_pattern8_4 FIND v(m_overflow) AT=179n
.meas tran m_pattern8_5 FIND v(m_bubble) AT=179n
.meas tran f_pattern8_0 FIND v(f_code_0) AT=179n
.meas tran f_pattern8_1 FIND v(f_code_1) AT=179n
.meas tran f_pattern8_2 FIND v(f_code_2) AT=179n
.meas tran f_pattern8_3 FIND v(f_code_3) AT=179n
.meas tran f_pattern8_4 FIND v(f_overflow) AT=179n
.meas tran f_pattern8_5 FIND v(f_bubble) AT=179n
.meas tran m_pattern9_0 FIND v(m_code_0) AT=199n
.meas tran m_pattern9_1 FIND v(m_code_1) AT=199n
.meas tran m_pattern9_2 FIND v(m_code_2) AT=199n
.meas tran m_pattern9_3 FIND v(m_code_3) AT=199n
.meas tran m_pattern9_4 FIND v(m_overflow) AT=199n
.meas tran m_pattern9_5 FIND v(m_bubble) AT=199n
.meas tran f_pattern9_0 FIND v(f_code_0) AT=199n
.meas tran f_pattern9_1 FIND v(f_code_1) AT=199n
.meas tran f_pattern9_2 FIND v(f_code_2) AT=199n
.meas tran f_pattern9_3 FIND v(f_code_3) AT=199n
.meas tran f_pattern9_4 FIND v(f_overflow) AT=199n
.meas tran f_pattern9_5 FIND v(f_bubble) AT=199n
.meas tran m_pattern10_0 FIND v(m_code_0) AT=219n
.meas tran m_pattern10_1 FIND v(m_code_1) AT=219n
.meas tran m_pattern10_2 FIND v(m_code_2) AT=219n
.meas tran m_pattern10_3 FIND v(m_code_3) AT=219n
.meas tran m_pattern10_4 FIND v(m_overflow) AT=219n
.meas tran m_pattern10_5 FIND v(m_bubble) AT=219n
.meas tran f_pattern10_0 FIND v(f_code_0) AT=219n
.meas tran f_pattern10_1 FIND v(f_code_1) AT=219n
.meas tran f_pattern10_2 FIND v(f_code_2) AT=219n
.meas tran f_pattern10_3 FIND v(f_code_3) AT=219n
.meas tran f_pattern10_4 FIND v(f_overflow) AT=219n
.meas tran f_pattern10_5 FIND v(f_bubble) AT=219n
.meas tran m_pattern11_0 FIND v(m_code_0) AT=239n
.meas tran m_pattern11_1 FIND v(m_code_1) AT=239n
.meas tran m_pattern11_2 FIND v(m_code_2) AT=239n
.meas tran m_pattern11_3 FIND v(m_code_3) AT=239n
.meas tran m_pattern11_4 FIND v(m_overflow) AT=239n
.meas tran m_pattern11_5 FIND v(m_bubble) AT=239n
.meas tran f_pattern11_0 FIND v(f_code_0) AT=239n
.meas tran f_pattern11_1 FIND v(f_code_1) AT=239n
.meas tran f_pattern11_2 FIND v(f_code_2) AT=239n
.meas tran f_pattern11_3 FIND v(f_code_3) AT=239n
.meas tran f_pattern11_4 FIND v(f_overflow) AT=239n
.meas tran f_pattern11_5 FIND v(f_bubble) AT=239n
.meas tran m_pattern12_0 FIND v(m_code_0) AT=259n
.meas tran m_pattern12_1 FIND v(m_code_1) AT=259n
.meas tran m_pattern12_2 FIND v(m_code_2) AT=259n
.meas tran m_pattern12_3 FIND v(m_code_3) AT=259n
.meas tran m_pattern12_4 FIND v(m_overflow) AT=259n
.meas tran m_pattern12_5 FIND v(m_bubble) AT=259n
.meas tran f_pattern12_0 FIND v(f_code_0) AT=259n
.meas tran f_pattern12_1 FIND v(f_code_1) AT=259n
.meas tran f_pattern12_2 FIND v(f_code_2) AT=259n
.meas tran f_pattern12_3 FIND v(f_code_3) AT=259n
.meas tran f_pattern12_4 FIND v(f_overflow) AT=259n
.meas tran f_pattern12_5 FIND v(f_bubble) AT=259n
.meas tran m_pattern13_0 FIND v(m_code_0) AT=279n
.meas tran m_pattern13_1 FIND v(m_code_1) AT=279n
.meas tran m_pattern13_2 FIND v(m_code_2) AT=279n
.meas tran m_pattern13_3 FIND v(m_code_3) AT=279n
.meas tran m_pattern13_4 FIND v(m_overflow) AT=279n
.meas tran m_pattern13_5 FIND v(m_bubble) AT=279n
.meas tran f_pattern13_0 FIND v(f_code_0) AT=279n
.meas tran f_pattern13_1 FIND v(f_code_1) AT=279n
.meas tran f_pattern13_2 FIND v(f_code_2) AT=279n
.meas tran f_pattern13_3 FIND v(f_code_3) AT=279n
.meas tran f_pattern13_4 FIND v(f_overflow) AT=279n
.meas tran f_pattern13_5 FIND v(f_bubble) AT=279n
.meas tran m_pattern14_0 FIND v(m_code_0) AT=299n
.meas tran m_pattern14_1 FIND v(m_code_1) AT=299n
.meas tran m_pattern14_2 FIND v(m_code_2) AT=299n
.meas tran m_pattern14_3 FIND v(m_code_3) AT=299n
.meas tran m_pattern14_4 FIND v(m_overflow) AT=299n
.meas tran m_pattern14_5 FIND v(m_bubble) AT=299n
.meas tran f_pattern14_0 FIND v(f_code_0) AT=299n
.meas tran f_pattern14_1 FIND v(f_code_1) AT=299n
.meas tran f_pattern14_2 FIND v(f_code_2) AT=299n
.meas tran f_pattern14_3 FIND v(f_code_3) AT=299n
.meas tran f_pattern14_4 FIND v(f_overflow) AT=299n
.meas tran f_pattern14_5 FIND v(f_bubble) AT=299n
.meas tran m_pattern15_0 FIND v(m_code_0) AT=319n
.meas tran m_pattern15_1 FIND v(m_code_1) AT=319n
.meas tran m_pattern15_2 FIND v(m_code_2) AT=319n
.meas tran m_pattern15_3 FIND v(m_code_3) AT=319n
.meas tran m_pattern15_4 FIND v(m_overflow) AT=319n
.meas tran m_pattern15_5 FIND v(m_bubble) AT=319n
.meas tran f_pattern15_0 FIND v(f_code_0) AT=319n
.meas tran f_pattern15_1 FIND v(f_code_1) AT=319n
.meas tran f_pattern15_2 FIND v(f_code_2) AT=319n
.meas tran f_pattern15_3 FIND v(f_code_3) AT=319n
.meas tran f_pattern15_4 FIND v(f_overflow) AT=319n
.meas tran f_pattern15_5 FIND v(f_bubble) AT=319n
.meas tran m_pattern16_0 FIND v(m_code_0) AT=339n
.meas tran m_pattern16_1 FIND v(m_code_1) AT=339n
.meas tran m_pattern16_2 FIND v(m_code_2) AT=339n
.meas tran m_pattern16_3 FIND v(m_code_3) AT=339n
.meas tran m_pattern16_4 FIND v(m_overflow) AT=339n
.meas tran m_pattern16_5 FIND v(m_bubble) AT=339n
.meas tran f_pattern16_0 FIND v(f_code_0) AT=339n
.meas tran f_pattern16_1 FIND v(f_code_1) AT=339n
.meas tran f_pattern16_2 FIND v(f_code_2) AT=339n
.meas tran f_pattern16_3 FIND v(f_code_3) AT=339n
.meas tran f_pattern16_4 FIND v(f_overflow) AT=339n
.meas tran f_pattern16_5 FIND v(f_bubble) AT=339n
.meas tran m_pattern17_0 FIND v(m_code_0) AT=359n
.meas tran m_pattern17_1 FIND v(m_code_1) AT=359n
.meas tran m_pattern17_2 FIND v(m_code_2) AT=359n
.meas tran m_pattern17_3 FIND v(m_code_3) AT=359n
.meas tran m_pattern17_4 FIND v(m_overflow) AT=359n
.meas tran m_pattern17_5 FIND v(m_bubble) AT=359n
.meas tran f_pattern17_0 FIND v(f_code_0) AT=359n
.meas tran f_pattern17_1 FIND v(f_code_1) AT=359n
.meas tran f_pattern17_2 FIND v(f_code_2) AT=359n
.meas tran f_pattern17_3 FIND v(f_code_3) AT=359n
.meas tran f_pattern17_4 FIND v(f_overflow) AT=359n
.meas tran f_pattern17_5 FIND v(f_bubble) AT=359n
.meas tran m_pattern18_0 FIND v(m_code_0) AT=379n
.meas tran m_pattern18_1 FIND v(m_code_1) AT=379n
.meas tran m_pattern18_2 FIND v(m_code_2) AT=379n
.meas tran m_pattern18_3 FIND v(m_code_3) AT=379n
.meas tran m_pattern18_4 FIND v(m_overflow) AT=379n
.meas tran m_pattern18_5 FIND v(m_bubble) AT=379n
.meas tran f_pattern18_0 FIND v(f_code_0) AT=379n
.meas tran f_pattern18_1 FIND v(f_code_1) AT=379n
.meas tran f_pattern18_2 FIND v(f_code_2) AT=379n
.meas tran f_pattern18_3 FIND v(f_code_3) AT=379n
.meas tran f_pattern18_4 FIND v(f_overflow) AT=379n
.meas tran f_pattern18_5 FIND v(f_bubble) AT=379n
.meas tran m_pattern19_0 FIND v(m_code_0) AT=399n
.meas tran m_pattern19_1 FIND v(m_code_1) AT=399n
.meas tran m_pattern19_2 FIND v(m_code_2) AT=399n
.meas tran m_pattern19_3 FIND v(m_code_3) AT=399n
.meas tran m_pattern19_4 FIND v(m_overflow) AT=399n
.meas tran m_pattern19_5 FIND v(m_bubble) AT=399n
.meas tran f_pattern19_0 FIND v(f_code_0) AT=399n
.meas tran f_pattern19_1 FIND v(f_code_1) AT=399n
.meas tran f_pattern19_2 FIND v(f_code_2) AT=399n
.meas tran f_pattern19_3 FIND v(f_code_3) AT=399n
.meas tran f_pattern19_4 FIND v(f_overflow) AT=399n
.meas tran f_pattern19_5 FIND v(f_bubble) AT=399n
.meas tran m_pattern20_0 FIND v(m_code_0) AT=419n
.meas tran m_pattern20_1 FIND v(m_code_1) AT=419n
.meas tran m_pattern20_2 FIND v(m_code_2) AT=419n
.meas tran m_pattern20_3 FIND v(m_code_3) AT=419n
.meas tran m_pattern20_4 FIND v(m_overflow) AT=419n
.meas tran m_pattern20_5 FIND v(m_bubble) AT=419n
.meas tran f_pattern20_0 FIND v(f_code_0) AT=419n
.meas tran f_pattern20_1 FIND v(f_code_1) AT=419n
.meas tran f_pattern20_2 FIND v(f_code_2) AT=419n
.meas tran f_pattern20_3 FIND v(f_code_3) AT=419n
.meas tran f_pattern20_4 FIND v(f_overflow) AT=419n
.meas tran f_pattern20_5 FIND v(f_bubble) AT=419n
.control
set filetype=binary
set numdgt=15
run
write encoders.raw
set wr_singlescale
set wr_vecnames
wrdata encoders.dat v(m_code_0) v(m_code_1) v(m_code_2) v(m_code_3) v(m_overflow) v(m_bubble) v(f_code_0) v(f_code_1) v(f_code_2) v(f_code_3) v(f_overflow) v(f_bubble)
quit
.endc
"}
C {launcher.sym} 0 502 0 0 {name=LOAD descr="LOAD WAVES" tclcommand="tdc_load_waves encoders"}
T {m encoder outputs} 1200 -28 0 0 0.23 0.23 {}
B 2 1200 0 2300 230 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=4.4e-07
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
node="m_code_0
m_code_1
m_code_2
m_code_3
m_overflow
m_bubble"
digital=0
rainbow=0}
T {f encoder outputs} 1200 252 0 0 0.23 0.23 {}
B 2 1200 280 2300 510 {flags=graph
y1=0
y2=3.63
ypos1=0
ypos2=3.63
x1=0
x2=4.4e-07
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
node="f_code_0
f_code_1
f_code_2
f_code_3
f_overflow
f_bubble"
digital=0
rainbow=0}
