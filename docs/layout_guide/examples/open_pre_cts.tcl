# Use the same run as latest, but BEFORE clock-tree synthesis.
set root [file normalize [file join [file dirname [info script]] ../../..]]
set checkpoint [file dirname [file normalize [file join $root build/layout/latest/state_out.json]]]
set stages [glob -nocomplain [file join [file dirname $checkpoint] *-openroad-detailedplacement]]
if {[llength $stages] != 1} {error "Expected one detailed-placement stage in the current run"}
read_db [file join [lindex $stages 0] tt_um_daiyan_elisa_tdc.odb]
puts "Loaded pre-CTS placement for a new fixed-cell candidate."
