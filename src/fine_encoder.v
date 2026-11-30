`default_nettype none

/** Count zeros before the fast edge catches up. therm[0] is the first tap */
(* keep_hierarchy = 1 *)
module fine_encoder #(
    parameter integer STAGES = 13
) (
    input wire [STAGES - 1:0] therm,
    output reg [3:0] code,
    output wire overflow,
    output reg bubble
);
    integer i;

    always @* begin
        code = 0;
        bubble = 0;
        for (i = 0; i < STAGES; i = i + 1) begin
            code = code + {3'b000, ~therm[i]};
        end

        /** From tap 0 upward, a valid pattern never changes from 1 to 0 */
        for (i = 0; i < STAGES - 1; i = i + 1) begin
            if (therm[i] && !therm[i + 1]) begin
                bubble = 1;
            end
        end
    end

    /** All zeros means the fast edge never caught up */
    assign overflow = ~|therm;
endmodule
`default_nettype wire
