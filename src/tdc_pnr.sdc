# Placement/CTS entry point (PNR_SDC_FILE).
#
# Reuse tdc.sdc, but omit the STOP event and generated measurement clocks.
# Only clk is a CTS clock: measurement delay lines must never be balanced.
# All board-interface constraints and timing exceptions still apply.
set tdc_pnr_only 1
source [file join [file dirname [info script]] tdc.sdc]
