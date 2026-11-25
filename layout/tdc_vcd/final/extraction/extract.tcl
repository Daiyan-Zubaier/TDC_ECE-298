if {[catch {
set gds_file {/home/daiyan-zubaier/code/TDC_ECE-298/layout/tdc_vcd/final/tdc_vcd.gds}
source {/home/daiyan-zubaier/code/TDC_ECE-298/layout/tdc_vcd/extract.tcl}
} message]} {puts stderr "BUILD_ERROR: $message"}
quit -noprompt
