# layout-smoke fixture: library-cell extraction for the Netgen LVS check; not TDC or VCTRL signoff.
drc off
load gf180mcu_fd_sc_mcu7t5v0__dlya_1
select top cell
extract path .
extract all
ext2spice lvs
ext2spice -o dlya_extracted.spice
gds write dlya_inspection.gds
quit -noprompt
