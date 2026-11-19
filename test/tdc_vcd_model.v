`timescale 1ns/1ps
// PROTOCOL TEST ONLY. Delay comes from the testbench, not a simulated voltage.
// The actual bias-to-delay transfer is tested with GF180 transistor SPICE.
module tdc_vcd (
`ifdef USE_POWER_PINS
    inout VPWR, VGND,
`endif
    input I, inout VCTRL, output reg Z=0
);
    always @(I) begin
        if(I && tb.demo_enabled) Z <= #(tb.demo_delay_ns) 1'b1;
        else Z <= #0.05 1'b0;
    end
endmodule
