# Source in a fresh Magic working directory, then call tdc_extract_block.
# Use a full .mag or merged .gds file, never a LEF abstract.
proc tdc_extract_block {source_file top} {
    set source_file [file normalize $source_file]
    if {![file isfile $source_file]} {error "Missing geometry: $source_file"}
    if {![regexp {^[A-Za-z_][A-Za-z0-9_]*$} $top]} {error "Use a simple top-cell name"}
    foreach name [list ${top}_lvs.ext ${top}_pex.ext ${top}_lvs.spice ${top}_pex.spice] {
        if {[file exists $name]} {error "Use a new extraction directory; $name already exists"}
    }
    switch -- [string tolower [file extension $source_file]] {
        .gds {gds read $source_file}
        .mag {
            if {[file rootname [file tail $source_file]] ne $top} {
                error "The .mag filename must match the top-cell name"
            }
            path search +[file dirname $source_file]
            load $source_file
        }
        default {error "Expected .mag or .gds geometry"}
    }
    load $top
    select top cell
    flatten ${top}_lvs
    load ${top}_lvs
    select top cell
    extract path .
    extract all
    ext2spice lvs
    ext2spice -o ${top}_lvs.spice

    load $top
    select top cell
    flatten ${top}_pex
    load ${top}_pex
    select top cell
    extract all
    ext2sim labels on
    ext2sim
    # This recipe targets the installed Magic 8.3.623.
    extresist tolerance 10
    extresist
    ext2spice lvs
    ext2spice cthresh 0
    ext2spice extresist on
    ext2spice -o ${top}_pex.spice
    puts "Wrote ${top}_lvs.spice and ${top}_pex.spice. Review extraction warnings and ports."
}
