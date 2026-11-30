`default_nettype none

`ifdef USE_POWER_PINS
`define TDC_PG .VDD(VPWR), .VSS(VGND), .VNW(VPWR), .VPW(VGND),
`else
`define TDC_PG
`endif

/** Two delay cells per tap. therm[0] is the first captured tap */
(* keep_hierarchy = 1 *)
module tdc_medium (
`ifdef USE_POWER_PINS
    inout wire VPWR,
    inout wire VGND,
`endif
    input wire launch,
    input wire capture,
    output wire [15:0] therm
);
    wire [31:0] taps;
    genvar b;

    for (b = 0; b < 16; b = b + 1) begin : banks
        (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlyc_1 medium_a (
            `TDC_PG
            .I(b == 0 ? launch : taps[2*b - 1]),
            .Z(taps[2*b])
        );

        (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dlyc_1 medium_b (
            `TDC_PG
            .I(taps[2*b]),
            .Z(taps[2*b + 1])
        );

        (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dffq_1 medium_sample (
            `TDC_PG
            .D(taps[2*b + 1]),
            .CLK(capture),
            .Q(therm[b])
        );
    end
endmodule
`undef TDC_PG
`default_nettype wire
