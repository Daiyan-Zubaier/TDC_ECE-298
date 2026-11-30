set odb_file [expr {[info exists env(TDC_CHECK_ODB)] ? $env(TDC_CHECK_ODB) : "build/layout/latest/tt_um_daiyan_elisa_tdc.odb"}]
read_db $odb_file
set block [ord::get_db_block]
foreach name {VPWR VGND} {
    set net [$block findNet $name]
    if {$net == "NULL"} {error "Missing supply net $name"}
    set expected_type [expr {$name eq "VPWR" ? "POWER" : "GROUND"}]
    if {[$net getSigType] ne $expected_type || [llength [$net getBTerms]] == 0} {
        error "Supply net $name has the wrong type or no boundary connection"
    }
    puts "POWER_CHECK $name type=[$net getSigType] instance_pins=[llength [$net getITerms]] boundary_pins=[llength [$net getBTerms]]"
}
set missing 0
set wrong 0
set counted 0
foreach inst [$block getInsts] {
    foreach term [$inst getITerms] {
        set type [[$term getMTerm] getSigType]
        if {$type in {POWER GROUND}} {
            incr counted
            if {[$term getNet] == "NULL"} {
                incr missing
                puts "UNCONNECTED_POWER [$inst getName]/[[$term getMTerm] getName]"
            } else {
                set expected_net [expr {$type eq "POWER" ? "VPWR" : "VGND"}]
                if {[[$term getNet] getName] ne $expected_net} {
                    incr wrong
                    puts "INCORRECT_POWER [$inst getName]/[[$term getMTerm] getName] expected=$expected_net actual=[[$term getNet] getName]"
                }
            }
        }
    }
}
puts "POWER_CHECK total_pg_pins=$counted unconnected=$missing incorrect=$wrong"
if {$missing || $wrong || !$counted} {error "Missing or incorrectly connected physical supply pins"}

set report [open build/layout_audit/power.json w]
puts $report "{\"status\":\"PASS\",\"pg_pins\":$counted,\"unconnected\":$missing,\"incorrect\":$wrong}"
close $report
