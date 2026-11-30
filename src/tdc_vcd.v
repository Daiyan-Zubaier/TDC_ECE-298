`default_nettype none

/** VCTRL powers both delay cells and their wells. It is an analog supply */
/** The output buffer uses the core supply to restore the logic level */
(* keep_hierarchy = 1 *)
module tdc_vcd (
`ifdef USE_POWER_PINS
    inout wire VPWR,
    inout wire VGND,
`endif
    input wire I,
    inout wire VCTRL,
    output wire Z
);
    wire delayed_1, delayed_2;

    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_1 (
`ifdef USE_POWER_PINS
        .VDD(VCTRL),
        .VNW(VCTRL),
        .VSS(VGND),
        .VPW(VGND),
`endif
        .I(I),
        .Z(delayed_1)
    );

    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlya_1 delay_2 (
`ifdef USE_POWER_PINS
        .VDD(VCTRL),
        .VNW(VCTRL),
        .VSS(VGND),
        .VPW(VGND),
`endif
        .I(delayed_1),
        .Z(delayed_2)
    );

    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__buf_4 restore_level (
`ifdef USE_POWER_PINS
        .VDD(VPWR),
        .VNW(VPWR),
        .VSS(VGND),
        .VPW(VGND),
`endif
        .I(delayed_2),
        .Z(Z)
    );
endmodule
`default_nettype wire
