`default_nettype none

/** Decode the medium taps and flag overflow or a broken thermometer pattern */
module tdc_decode (
    input wire [15:0] medium_taps,
    output wire [3:0] region,
    output wire invalid
);
    wire overflow, bubble;

    (* keep_hierarchy = 1 *) therm_encoder encoder (
        .therm(medium_taps),
        .code(region),
        .overflow(overflow),
        .bubble(bubble)
    );

    assign invalid = overflow | bubble;
endmodule
`default_nettype wire
