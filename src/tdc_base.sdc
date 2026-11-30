# Digital board interface, using the LibreLane configuration values.
# UA is analog: its voltage source, impedance and loading belong in SPICE.
# Applying a digital driving cell/output load to UA creates fictitious slew
# violations and misrepresents the VCTRL supply connection.
set clock_port $::env(CLOCK_PORT)
set clk_input [get_ports $clock_port]
create_clock -name $clock_port -period $::env(CLOCK_PERIOD) $clk_input
set clocks [get_clocks $clock_port]
set digital_inputs {}
foreach port [all_inputs] {
    set name [get_property $port full_name]
    if {$name ne $clock_port && ![regexp {^ua\[} $name]} {
        lappend digital_inputs $port
    }
}
set digital_outputs {}
foreach port [all_outputs] {
    if {![regexp {^ua\[} [get_property $port full_name]]} {
        lappend digital_outputs $port
    }
}
set io_delay [expr {$::env(CLOCK_PERIOD) * $::env(IO_DELAY_CONSTRAINT) / 100.0}]
set_input_delay $io_delay -clock $clocks $digital_inputs
set_output_delay $io_delay -clock $clocks $digital_outputs
set_max_fanout $::env(MAX_FANOUT_CONSTRAINT) [current_design]
foreach {variable command} {
    MAX_TRANSITION_CONSTRAINT set_max_transition
    MAX_CAPACITANCE_CONSTRAINT set_max_capacitance
} {
    if {[info exists ::env($variable)]} {$command $::env($variable) [current_design]}
}
set driver [split $::env(SYNTH_DRIVING_CELL) /]
set_driving_cell -lib_cell [lindex $driver 0] -pin [lindex $driver 1] $digital_inputs
set clock_driver $driver
if {[info exists ::env(SYNTH_CLK_DRIVING_CELL)]} {
    set clock_driver [split $::env(SYNTH_CLK_DRIVING_CELL) /]
}
set_driving_cell -lib_cell [lindex $clock_driver 0] -pin [lindex $clock_driver 1] $clk_input
set_load [expr {$::env(OUTPUT_CAP_LOAD) / 1000.0}] $digital_outputs
set_clock_uncertainty $::env(CLOCK_UNCERTAINTY_CONSTRAINT) $clocks
set_clock_transition $::env(CLOCK_TRANSITION_CONSTRAINT) $clocks
set_timing_derate -early [expr {1 - $::env(TIME_DERATING_CONSTRAINT) / 100.0}]
set_timing_derate -late [expr {1 + $::env(TIME_DERATING_CONSTRAINT) / 100.0}]
if {[info exists ::env(OPENLANE_SDC_IDEAL_CLOCKS)] && $::env(OPENLANE_SDC_IDEAL_CLOCKS)} {
    unset_propagated_clock [all_clocks]
} else {
    set_propagated_clock [all_clocks]
}
