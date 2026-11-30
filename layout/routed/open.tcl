set repo_root [file normalize [file join [file dirname [file normalize [info script]]] ../..]]
set tdc_final [file join $repo_root layout routed final tt_um_daiyan_elisa_tdc.odb]
read_db $tdc_final
