source [file join [file dirname [info script]] open_checkpoint.tcl]
set block [ord::get_db_block]
set units [$block getDbUnitsPerMicron]
set out [file join $root build/layout_tools]
file mkdir $out
set f [open [file join $out instances.csv] w]
puts $f "instance,master,x_um,y_um,width_um,height_um,orientation,status"
foreach inst [$block getInsts] {
    lassign [$inst getLocation] x y
    set box [$inst getBBox]
    puts $f "[$inst getName],[[$inst getMaster] getName],[expr {$x/double($units)}],[expr {$y/double($units)}],[expr {[$box getDX]/double($units)}],[expr {[$box getDY]/double($units)}],[$inst getOrient],[$inst getPlacementStatus]"
}
close $f
set f [open [file join $out pins.csv] w]
puts $f "instance,pin,net"
foreach inst [$block getInsts] {
    foreach pin [$inst getITerms] {
        set net [$pin getNet]
        set name ""
        if {$net != "NULL"} {set name [$net getName]}
        puts $f "[$inst getName],[[$pin getMTerm] getName],$name"
    }
}
close $f
set f [open [file join $out rows.csv] w]
puts $f "row,x_um,y_um,site_width_um,site_height_um,orientation"
foreach row [$block getRows] {
    lassign [$row getOrigin] x y
    set site [$row getSite]
    puts $f "[$row getName],[expr {$x/double($units)}],[expr {$y/double($units)}],[expr {[$site getWidth]/double($units)}],[expr {[$site getHeight]/double($units)}],[$row getOrient]"
}
close $f
puts "Inventory written to $out. No design changes made."
