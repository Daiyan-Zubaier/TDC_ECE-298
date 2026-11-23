`default_nettype none
// Authoritative supply-island connectivity. VCTRL is an electrical SUPPLY,
// including the n-well, not a digital control input. The output restorer is
// powered from the core. Physical flow uses a GENERATED black-box view of this
// module until the three-cell island has a DRC/LVS-clean layout.
(* keep_hierarchy = 1 *) module tdc_vcd (
`ifdef USE_POWER_PINS
    inout wire VPWR, VGND,
`endif
    input wire I,
    inout wire VCTRL,
    output wire Z
);
    wire delayed_1, delayed_2;
    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_1 (
`ifdef USE_POWER_PINS
        .VDD(VCTRL), .VNW(VCTRL), .VSS(VGND), .VPW(VGND),
`endif
        .I(I), .Z(delayed_1));
    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_2 (
`ifdef USE_POWER_PINS
        .VDD(VCTRL), .VNW(VCTRL), .VSS(VGND), .VPW(VGND),
`endif
        .I(delayed_1), .Z(delayed_2));
    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__buf_4 restore_level (
`ifdef USE_POWER_PINS
        .VDD(VPWR), .VNW(VPWR), .VSS(VGND), .VPW(VGND),
`endif
        .I(delayed_2), .Z(Z));
endmodule
`default_nettype wire
