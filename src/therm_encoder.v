`default_nettype none

/** Count high medium taps. therm[0] is the first tap */
(* keep_hierarchy = 1 *)
module therm_encoder (
    input wire [15:0] therm,
    output reg [3:0] code,
    output reg overflow,
    output reg bubble
);
    integer i;

    always @* begin
        code = 0;
        bubble = 0;
        for (i = 0; i < 16; i = i + 1) begin
            if (therm[i] == 1) begin
                code = code + 1;
            end
        end

        /** Sixteen high taps do not fit in the four-bit result */
        overflow = &therm;

        /** From tap 0 upward, a valid pattern never changes from 0 to 1 */
        for (i = 0; i < 15; i = i + 1) begin
            if ((therm[i] == 0) & (therm[i + 1] == 1)) begin
                bubble = 1;
            end
        end
    end
endmodule
`default_nettype wire
