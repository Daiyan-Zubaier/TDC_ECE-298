`timescale 1ns / 1ps

/** Test-only delay set by the bench. Use GF180 SPICE to test VCTRL behavior */
module tdc_vcd (
`ifdef USE_POWER_PINS
    inout VPWR,
    inout VGND,
`endif
    input I,
    inout VCTRL,
    output reg Z = 0
);
    always @(I) begin
        if (I && tb.demo_enabled) begin
            Z <= #(tb.demo_delay_ns) 1'b1;
        end else begin
            Z <= #0.05 1'b0;
        end
    end
endmodule
