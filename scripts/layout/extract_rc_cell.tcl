# layout-smoke fixture: library-cell RC extraction, tested with Magic 8.3.623. Not a signoff calibration.
drc off
load gf180mcu_fd_sc_mcu7t5v0__dlya_1
flatten dlya_rc_exercise
load dlya_rc_exercise
select top cell
extract path .
extract all
ext2sim labels on
ext2sim
extresist tolerance 10
extresist
ext2spice lvs
ext2spice cthresh 0
ext2spice extresist on
ext2spice -o dlya_rc.spice
quit -noprompt
