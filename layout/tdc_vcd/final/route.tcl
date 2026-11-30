if {[catch {
source {/home/daiyan-zubaier/code/TDC_ECE-298/layout/tdc_vcd/route.tcl}
} message]} {puts stderr "BUILD_ERROR: $message"}
quit -noprompt
