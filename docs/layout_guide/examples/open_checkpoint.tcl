# Viewing only: no write_db/write_def command is issued.
set root [file normalize [file join [file dirname [info script]] ../../..]]
set odbfile [file join $root build/layout/latest/tt_um_daiyan_elisa_tdc.odb]
if {![file exists $odbfile]} {error "No checkpoint: run make layout-start first"}
read_db $odbfile
puts "Loaded the preliminary placement. The VCTRL block is still an abstract."
puts "This viewer has no Liberty/SDC setup; use make layout-audit for timing."
