`default_nettype none
// Shared by the system and authoritative component bench. Four bits, falling
// edge, asynchronous arm/reset; count is stable at rising reference capture.
(* keep_hierarchy = 1 *) module tdc_coarse_counter (
    input wire clk, arm_n, enable,
    output reg [3:0] count
);
    always @(negedge clk or negedge arm_n)
        if (!arm_n) count <= 0;
        else if (enable) count <= count + 1'b1;
endmodule
`default_nettype wire
