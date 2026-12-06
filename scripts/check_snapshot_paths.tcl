# Run after corner loading, constraints and placement parasitic estimation.
# Audit that the bundled-data exception creates actual paths from every capture.
puts "%OL_CREATE_REPORT snapshot_paths.rpt"
set audit_snapshots [tdc_pins {.*(endpoint/.*(medium_sample|sample)|demo_vernier/.*compare)/Q$}]
set audit_destinations [tdc_data_pins [tdc_registers {(^|/)(result|error)(\[|$)}]]
set audit_missing 0
set audit_violations 0
foreach pin $audit_snapshots {
    set paths [find_timing_paths -from [get_cells -of_objects $pin] -to $audit_destinations -path_delay max -group_path_count 9]
    if {[llength $paths] == 0} {
        incr audit_missing
        puts "SNAPSHOT_PATH_MISSING [get_property $pin full_name]"
    } else {
        set slack 1e30
        foreach path $paths {
            set slack [expr {min($slack,[get_property $path slack])}]
        }
        set minimum_paths [find_timing_paths -from [get_cells -of_objects $pin] -to $audit_destinations -path_delay min -group_path_count 9]
        if {[llength $minimum_paths] == 0} {
            incr audit_missing
        }
        set minimum_slack 1e30
        foreach path $minimum_paths {
            set minimum_slack [expr {min($minimum_slack,[get_property $path slack])}]
        }
        if {$slack < 0 || $minimum_slack < 0} {
            incr audit_violations
        }
        puts "SNAPSHOT_PATH [get_property $pin full_name] paths=[llength $paths] max_slack_ns=$slack min_slack_ns=$minimum_slack"
    }
}
puts "SNAPSHOT_PATH_SUMMARY captures=[llength $audit_snapshots] destinations=[llength $audit_destinations] missing=$audit_missing violations=$audit_violations"
puts "%OL_END_REPORT"

if {[llength $audit_snapshots] != 33 || [llength $audit_destinations] != 9 || $audit_missing || $audit_violations} {
    error "Bundled-data path audit failed; inspect snapshot_paths.rpt"
}
