`default_nettype none

/** Count on falling edges so the value is stable at rising-edge capture */
(* keep_hierarchy = 1 *)
module tdc_coarse_counter (
    input wire clk,
    input wire arm_n,
    input wire enable,
    output reg [3:0] count
);
    always @(negedge clk or negedge arm_n) begin
        if (!arm_n) begin
            count <= 0;
        end else if (enable) begin
            count <= count + 1'b1;
        end
    end
endmodule
`default_nettype wire
