read_lef {/home/daiyan-zubaier/.local/share/tdc-tools/pdk/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/techlef/gf180mcu_fd_sc_mcu7t5v0__nom.tlef}
read_lef {/home/daiyan-zubaier/code/TDC_ECE-298/layout/tdc_vcd/final/tdc_vcd.lef}
set master [[ord::get_db] findMaster tdc_vcd]
set size [expr {40 * [[[ord::get_db] getTech] getDbUnitsPerMicron]}]
if {$master eq "NULL" || [$master getWidth] != $size || [$master getHeight] != $size} {error "Wrong macro outline"}
if {[llength [$master getMTerms]] != 5} {error "Wrong macro ports"}
puts "OPENROAD_LEF_PASS"
