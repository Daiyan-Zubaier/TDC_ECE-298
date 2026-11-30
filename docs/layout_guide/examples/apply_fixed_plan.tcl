# Source in OpenROAD after reading a database. Call the procedure explicitly.
# CSV header: instance,x_um,y_um,orientation. Coordinates are bbox lower-left.
proc tdc_apply_fixed_plan {csv prefix} {
    foreach suffix {odb def} {
        if {[file exists ${prefix}.${suffix}]} {error "Refusing to overwrite ${prefix}.${suffix}"}
    }
    set block [ord::get_db_block]
    set units [$block getDbUnitsPerMicron]
    set f [open $csv r]
    set lines [split [read $f] \n]
    close $f
    if {[string trim [lindex $lines 0]] != "instance,x_um,y_um,orientation"} {error "Unexpected placement CSV header"}
    set plan {}
    set seen [dict create]
    foreach line [lrange $lines 1 end] {
        if {[string trim $line] == ""} {continue}
        if {[llength [split $line ,]] != 4} {error "Expected four CSV fields: $line"}
        lassign [split $line ,] name x y orient
        set inst [$block findInst $name]
        if {$inst == "NULL"} {error "Unknown instance: $name; copy its exact inventory name"}
        if {[dict exists $seen $name]} {error "Duplicate instance: $name"}
        dict set seen $name 1
        if {![string is double -strict $x] || ![string is double -strict $y]} {error "Coordinates must be numeric micrometers"}
        if {$orient ni {R0 MX MY R180}} {error "Unsupported standard-cell orientation $orient"}
        lappend plan [list $inst [expr {round($x*$units)}] [expr {round($y*$units)}] $orient]
    }
    if {[llength $plan] == 0} {error "Empty placement plan"}
    foreach item $plan {
        lassign $item inst x y orient
        $inst setOrient $orient
        $inst setLocation $x $y
        $inst setPlacementStatus FIRM
    }
    # This checks legality, not matching, connectivity, or analog performance.
    check_placement -verbose
    file mkdir [file dirname $prefix]
    write_db ${prefix}.odb
    write_def ${prefix}.def
    puts "Wrote candidate $prefix with [llength $plan] fixed instances. Review placement diagnostics before continuing."
}
