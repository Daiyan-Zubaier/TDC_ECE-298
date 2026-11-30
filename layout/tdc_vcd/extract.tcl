# The caller sets gds_file; run through tools/layout in a fresh directory.
drc off
gds read $gds_file
load tdc_vcd
select top cell
drc style drc(full)
drc on
drc check
drc catchup
puts "GDS_DRC_COUNT=[drc list count total]"
puts "GDS_DRC_RULES=[drc listall why]"
if {[drc list count total] != 0} {error "Streamed GDS has DRC errors"}
drc off

# Magic 8.3.623 crashes in extresist on this macro's inherited child aliases.
# Discard labels in the extraction COPY only and restore its five real ports.
# The geometry is untouched; LVS below independently checks port assignments.
flatten -nolabels tdc_vcd_lvs
load tdc_vcd_lvs
select top cell
foreach {name index class use layer coords} {
    I     1 input  signal metal2 {0 10 1 11}
    VCTRL 2 inout  analog metal2 {0 28 1 29}
    Z     3 output signal metal2 {39 10 40 11}
    VPWR  4 inout  power  metal3 {2 38 38 39}
    VGND  5 inout  ground metal3 {2 1 38 2}
} {
    lassign $coords x1 y1 x2 y2
    box values ${x1}um ${y1}um ${x2}um ${y2}um
    label $name center $layer
    port make $index
    port class $class
    port use $use
}
extract path .
extract all
ext2spice lvs
ext2spice -o tdc_vcd_lvs.spice

select top cell
flatten tdc_vcd_pex
load tdc_vcd_pex
select top cell
extract all
ext2sim labels on
ext2sim
extresist silent off
extresist tolerance 10
# Force every net, including internal signals and the three supply networks.
extresist all
ext2spice lvs
ext2spice cthresh 0
ext2spice extresist on
ext2spice -o tdc_vcd_pex.spice
puts "MACRO_EXTRACTION_COMPLETE"
