###############################################################################
# Created by write_sdc
###############################################################################
current_design tt_um_daiyan_elisa_tdc
###############################################################################
# Timing Constraints
###############################################################################
create_clock -name clk -period 20.0000 [get_ports {clk}]
set_clock_transition 0.1500 [get_clocks {clk}]
set_clock_uncertainty 0.2500 clk
set_propagated_clock [get_clocks {clk}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ena}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {rst_n}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[0]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[1]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[2]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[3]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[4]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[5]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[6]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {ui_in[7]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[0]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[1]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[2]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[3]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[4]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[5]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[6]}]
set_input_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_in[7]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[0]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[1]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[2]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[3]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[4]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[5]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[6]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_oe[7]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[0]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[1]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[2]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[3]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[4]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[5]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[6]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uio_out[7]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[0]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[1]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[2]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[3]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[4]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[5]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[6]}]
set_output_delay 4.0000 -clock [get_clocks {clk}] -add_delay [get_ports {uo_out[7]}]
set_min_delay -ignore_clock_latency\
    -from [list [get_cells {demo_vernier/stages[0].compare}]\
           [get_cells {demo_vernier/stages[1].compare}]\
           [get_cells {demo_vernier/stages[2].compare}]\
           [get_cells {demo_vernier/stages[3].compare}]\
           [get_cells {demo_vernier/stages[4].compare}]\
           [get_cells {demo_vernier/stages[5].compare}]\
           [get_cells {demo_vernier/stages[6].compare}]\
           [get_cells {demo_vernier/stages[7].compare}]\
           [get_cells {demo_vernier/stages[8].compare}]\
           [get_cells {stop_endpoint/coarse_latches[0].sample}]\
           [get_cells {stop_endpoint/coarse_latches[1].sample}]\
           [get_cells {stop_endpoint/coarse_latches[2].sample}]\
           [get_cells {stop_endpoint/coarse_latches[3].sample}]\
           [get_cells {stop_endpoint/medium/banks[0].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[10].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[11].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[12].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[13].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[14].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[15].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[1].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[2].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[3].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[4].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[5].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[6].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[7].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[8].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[9].medium_sample}]]\
    -to [list [get_pins {controller/_267_/D}]\
           [get_pins {controller/_268_/D}]\
           [get_pins {controller/_269_/D}]\
           [get_pins {controller/_270_/D}]\
           [get_pins {controller/_271_/D}]\
           [get_pins {controller/_272_/D}]\
           [get_pins {controller/_273_/D}]\
           [get_pins {controller/_274_/D}]\
           [get_pins {controller/_278_/D}]] 0.0000
set_max_delay -ignore_clock_latency\
    -from [list [get_cells {demo_vernier/stages[0].compare}]\
           [get_cells {demo_vernier/stages[1].compare}]\
           [get_cells {demo_vernier/stages[2].compare}]\
           [get_cells {demo_vernier/stages[3].compare}]\
           [get_cells {demo_vernier/stages[4].compare}]\
           [get_cells {demo_vernier/stages[5].compare}]\
           [get_cells {demo_vernier/stages[6].compare}]\
           [get_cells {demo_vernier/stages[7].compare}]\
           [get_cells {demo_vernier/stages[8].compare}]\
           [get_cells {stop_endpoint/coarse_latches[0].sample}]\
           [get_cells {stop_endpoint/coarse_latches[1].sample}]\
           [get_cells {stop_endpoint/coarse_latches[2].sample}]\
           [get_cells {stop_endpoint/coarse_latches[3].sample}]\
           [get_cells {stop_endpoint/medium/banks[0].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[10].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[11].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[12].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[13].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[14].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[15].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[1].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[2].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[3].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[4].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[5].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[6].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[7].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[8].medium_sample}]\
           [get_cells {stop_endpoint/medium/banks[9].medium_sample}]]\
    -to [list [get_pins {controller/_267_/D}]\
           [get_pins {controller/_268_/D}]\
           [get_pins {controller/_269_/D}]\
           [get_pins {controller/_270_/D}]\
           [get_pins {controller/_271_/D}]\
           [get_pins {controller/_272_/D}]\
           [get_pins {controller/_273_/D}]\
           [get_pins {controller/_274_/D}]\
           [get_pins {controller/_278_/D}]] 100.0000
set_false_path\
    -from [list [get_ports {rst_n}]\
           [get_ports {ua[0]}]\
           [get_ports {ua[1]}]\
           [get_ports {ua[2]}]\
           [get_ports {ua[3]}]\
           [get_ports {ua[4]}]\
           [get_ports {ua[5]}]\
           [get_ports {ua[6]}]\
           [get_ports {ua[7]}]\
           [get_ports {ui_in[6]}]]
set_false_path\
    -to [list [get_pins {controller/_293_/D}]\
           [get_pins {controller/_295_/D}]\
           [get_pins {controller/_297_/D}]\
           [get_pins {demo_vernier/stages[0].compare/D}]\
           [get_pins {demo_vernier/stages[1].compare/D}]\
           [get_pins {demo_vernier/stages[2].compare/D}]\
           [get_pins {demo_vernier/stages[3].compare/D}]\
           [get_pins {demo_vernier/stages[4].compare/D}]\
           [get_pins {demo_vernier/stages[5].compare/D}]\
           [get_pins {demo_vernier/stages[6].compare/D}]\
           [get_pins {demo_vernier/stages[7].compare/D}]\
           [get_pins {demo_vernier/stages[8].compare/D}]\
           [get_pins {stop_endpoint/capture_ff/D}]\
           [get_pins {stop_endpoint/launch_ff/D}]\
           [get_pins {stop_endpoint/launch_ff/RN}]\
           [get_pins {stop_endpoint/medium/banks[0].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[10].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[11].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[12].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[13].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[14].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[15].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[1].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[2].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[3].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[4].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[5].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[6].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[7].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[8].medium_sample/D}]\
           [get_pins {stop_endpoint/medium/banks[9].medium_sample/D}]]
set_false_path\
    -through [get_pins {_10_/A2}]
###############################################################################
# Environment
###############################################################################
set_load -pin_load 0.0729 [get_ports {uio_oe[7]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[6]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[5]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[4]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[3]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[2]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[1]}]
set_load -pin_load 0.0729 [get_ports {uio_oe[0]}]
set_load -pin_load 0.0729 [get_ports {uio_out[7]}]
set_load -pin_load 0.0729 [get_ports {uio_out[6]}]
set_load -pin_load 0.0729 [get_ports {uio_out[5]}]
set_load -pin_load 0.0729 [get_ports {uio_out[4]}]
set_load -pin_load 0.0729 [get_ports {uio_out[3]}]
set_load -pin_load 0.0729 [get_ports {uio_out[2]}]
set_load -pin_load 0.0729 [get_ports {uio_out[1]}]
set_load -pin_load 0.0729 [get_ports {uio_out[0]}]
set_load -pin_load 0.0729 [get_ports {uo_out[7]}]
set_load -pin_load 0.0729 [get_ports {uo_out[6]}]
set_load -pin_load 0.0729 [get_ports {uo_out[5]}]
set_load -pin_load 0.0729 [get_ports {uo_out[4]}]
set_load -pin_load 0.0729 [get_ports {uo_out[3]}]
set_load -pin_load 0.0729 [get_ports {uo_out[2]}]
set_load -pin_load 0.0729 [get_ports {uo_out[1]}]
set_load -pin_load 0.0729 [get_ports {uo_out[0]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_4 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {clk}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ena}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {rst_n}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[7]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[6]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[5]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[4]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[3]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[2]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[1]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {ui_in[0]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[7]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[6]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[5]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[4]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[3]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[2]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[1]}]
set_driving_cell -lib_cell gf180mcu_fd_sc_mcu7t5v0__inv_1 -pin {ZN} -input_transition_rise 0.0000 -input_transition_fall 0.0000 [get_ports {uio_in[0]}]
set_case_analysis 1 [get_ports {ena}]
set_timing_derate -early 0.9500
set_timing_derate -late 1.0500
###############################################################################
# Design Rules
###############################################################################
set_max_transition 3.0000 [current_design]
set_max_capacitance 0.2000 [current_design]
set_max_fanout 10.0000 [current_design]
