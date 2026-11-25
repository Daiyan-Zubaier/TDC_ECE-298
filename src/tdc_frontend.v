`default_nettype none

`ifdef USE_POWER_PINS
`define TDC_PG .VDD(VPWR), .VSS(VGND), .VNW(VPWR), .VPW(VGND),
`else
`define TDC_PG
`endif

/** Hold STOP, then capture the coarse count and medium taps on the next clock */
/** Keep the hierarchy and cells: their physical delays set the timing */
(* keep_hierarchy = 1 *)
module tdc_frontend (
`ifdef USE_POWER_PINS
    inout wire VPWR,
    inout wire VGND,
`endif
    input wire event_in,
    input wire accept_event,
    input wire arm_n,
    input wire clk,
    input wire [3:0] coarse,
    output wire launched,
    output wire captured,
    output wire [3:0] coarse_sample,
    output wire [15:0] medium_taps
);
    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dffrnq_4 launch_ff (
        `TDC_PG
        .D(accept_event),
        .RN(arm_n),
        .CLK(event_in),
        .Q(launched)
    );

    (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dffrnq_4 capture_ff (
        `TDC_PG
        .D(launched),
        .RN(arm_n),
        .CLK(clk),
        .Q(captured)
    );

    genvar c;
    for (c = 0; c < 4; c = c + 1) begin : coarse_latches
        (* keep = 1 *) gf180mcu_fd_sc_mcu7t5v0__dffq_1 sample (
            `TDC_PG
            .D(coarse[c]),
            .CLK(captured),
            .Q(coarse_sample[c])
        );
    end

    (* keep_hierarchy = 1 *) tdc_medium \medium (
`ifdef USE_POWER_PINS
        .VPWR(VPWR),
        .VGND(VGND),
`endif
        .launch(launched),
        .capture(captured),
        .therm(medium_taps)
    );
endmodule
`undef TDC_PG
`default_nettype wire
