# Run in a fresh output directory through tools/layout (GF180MCU D).
# All geometric coordinates below are micrometres. Never edit library masters.
proc rect {layer x1 y1 x2 y2} {
    box values ${x1}um ${y1}um ${x2}um ${y2}um
    paint $layer
}
proc via1_at {x y {halfwidth 0.2}} {
    # 0.26 cut, >=0.04 side and >=0.06 end enclosure on Metal1.
    rect metal1 [expr {$x-$halfwidth}] [expr {$y-0.2}] [expr {$x+$halfwidth}] [expr {$y+0.2}]
    rect metal2 [expr {$x-0.2}] [expr {$y-0.2}] [expr {$x+0.2}] [expr {$y+0.2}]
    rect via1 [expr {$x-0.13}] [expr {$y-0.13}] [expr {$x+0.13}] [expr {$y+0.13}]
}
proc via2_at {x y} {
    rect metal2 [expr {$x-0.2}] [expr {$y-0.2}] [expr {$x+0.2}] [expr {$y+0.2}]
    rect metal3 [expr {$x-0.2}] [expr {$y-0.2}] [expr {$x+0.2}] [expr {$y+0.2}]
    # Magic's via2 tile includes the 0.01 enclosure around the 0.26 GDS cut.
    rect via2 [expr {$x-0.14}] [expr {$y-0.14}] [expr {$x+0.14}] [expr {$y+0.14}]
}
proc instance {master name x y} {
    box values ${x}um ${y}um ${x}um ${y}um
    getcell $master child 0 0
    identify $name
}
proc pin {name index class use layer x1 y1 x2 y2} {
    rect $layer $x1 $y1 $x2 $y2
    label $name center $layer
    port make $index
    port class $class
    port use $use
}

if {[file exists tdc_vcd.mag]} {error "Use a fresh output directory; tdc_vcd.mag exists"}
drc off
load tdc_vcd
# Original user placement, with explicitly connected VCTRL/core well taps.
instance gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_1 5 5
instance gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_2 11.16 5
instance gf180mcu_fd_sc_mcu7t5v0__buf_4 restore_level 21 5
instance gf180mcu_fd_sc_mcu7t5v0__filltie tap_vctrl 3.88 5
instance gf180mcu_fd_sc_mcu7t5v0__filltie tap_core 28.84 5
select top cell
expand

# I: western boundary -> first delay input.
via1_at 6.25 6.41
rect metal2 1.8 6.21 6.45 6.61
rect metal2 1.8 6.21 2.2 10.7
rect metal2 0 10.3 2.2 10.7

# delayed_1: first output -> second input. The output M1 is only 0.37 wide.
via1_at 10.835 6.41 0.18
via1_at 12.41 6.41
rect metal2 10.635 6.21 12.61 6.61

# delayed_2: cross the well-isolation gap on Metal2 -> core-powered restorer.
via1_at 16.995 6.41 0.18
via1_at 22.5 6.93
rect metal2 16.795 6.21 20.2 6.61
rect metal2 19.8 6.21 20.2 7.13
rect metal2 19.8 6.73 22.7 7.13

# Z: restorer output -> eastern boundary.
via1_at 25.76 7.1
rect metal2 25.56 6.9 32.2 7.3
rect metal2 31.8 6.9 32.2 10.7
rect metal2 31.8 10.3 40 10.7

# Common ground rail, including the gap between supply domains.
# No VDD metal or well is painted across that gap.
rect metal1 3.88 4.7 29.96 5.3
foreach x {18.72 19.28} {via1_at $x 5}
rect metal2 18.5 1 19.5 5.2
foreach x {18.72 19.28} {via2_at $x 1.5}

# VCTRL taps the shared delay-cell rail; VPWR taps only the restorer rail.
foreach x {4.16 4.72} {via1_at $x 8.92}
rect metal2 3.94 8.72 4.94 29
rect metal2 0 28 4.94 29
foreach x {29.12 29.68} {via1_at $x 8.92}
rect metal2 28.9 8.72 29.9 39
foreach x {29.12 29.68} {via2_at $x 38.5}

# Port order matches synth/tdc_vcd.spice. Positions match the 40x40 reservation.
pin I 1 input signal metal2 0 10 1 11
pin VCTRL 2 inout analog metal2 0 28 1 29
pin Z 3 output signal metal2 39 10 40 11
pin VPWR 4 inout power metal3 2 38 38 39
pin VGND 5 inout ground metal3 2 1 38 2
box values 0um 0um 40um 40um
units internal
property FIXED_BBOX [box values]
property LEFclass BLOCK
save tdc_vcd
select top cell
drc on
drc style drc(full)
drc check
drc catchup
puts "MACRO_DRC_COUNT=[drc list count total]"
puts "MACRO_DRC_RULES=[drc listall why]"
if {[drc list count total] != 0} {error "Macro has DRC errors; export stopped"}
gds write tdc_vcd.gds
lef write tdc_vcd.lef -hide
extract path .
extract all
ext2spice lvs
ext2spice -o tdc_vcd_lvs.spice
