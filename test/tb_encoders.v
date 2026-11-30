`timescale 1ns / 1ps

/** Check both encoders and the decoder against every input pattern */
module tb_encoders;
    reg [15:0] therm;
    wire [3:0] medium_code, fine_code;
    wire medium_overflow, medium_bubble;
    wire fine_overflow, fine_bubble;
    wire [3:0] raw;
    wire invalid;
    integer pattern, bit_index;
    integer high_taps, low_taps;
    integer expected_medium_bubble, expected_fine_bubble;

    tdc_decode decoder (
        .medium_taps(therm),
        .region(raw),
        .invalid(invalid)
    );

    therm_encoder med (
        .therm(therm),
        .code(medium_code),
        .overflow(medium_overflow),
        .bubble(medium_bubble)
    );

    fine_encoder fin (
        .therm(therm[12:0]),
        .code(fine_code),
        .overflow(fine_overflow),
        .bubble(fine_bubble)
    );

    initial begin
        for (pattern = 0; pattern < 65536; pattern = pattern + 1) begin
            therm = pattern;
            #1;
            high_taps = 0;
            low_taps = 0;
            expected_medium_bubble = 0;
            expected_fine_bubble = 0;

            /** Medium code counts ones; a 0-to-1 step is a bubble */
            for (bit_index = 0; bit_index < 16; bit_index = bit_index + 1) begin
                high_taps = high_taps + ((pattern >> bit_index) & 1);
            end
            for (bit_index = 0; bit_index < 15; bit_index = bit_index + 1) begin
                if (!((pattern >> bit_index) & 1) && ((pattern >> (bit_index + 1)) & 1)) begin
                    expected_medium_bubble = 1;
                end
            end

            /** Fine code counts zeros; a 1-to-0 step is a bubble */
            for (bit_index = 0; bit_index < 13; bit_index = bit_index + 1) begin
                if (!((pattern >> bit_index) & 1)) begin
                    low_taps = low_taps + 1;
                end
            end
            for (bit_index = 0; bit_index < 12; bit_index = bit_index + 1) begin
                if (((pattern >> bit_index) & 1) && !((pattern >> (bit_index + 1)) & 1)) begin
                    expected_fine_bubble = 1;
                end
            end

            if (raw !== (high_taps & 15) ||
                invalid !== ((high_taps == 16) || (expected_medium_bubble != 0))) begin
                $fatal(1, "raw medium pattern %h", therm);
            end
            if (medium_code !== (high_taps & 15) ||
                medium_overflow !== (high_taps == 16) ||
                medium_bubble !== (expected_medium_bubble != 0)) begin
                $fatal(1, "medium pattern %h", therm);
            end
            if (fine_code !== low_taps ||
                fine_overflow !== (low_taps == 13) ||
                fine_bubble !== (expected_fine_bubble != 0)) begin
                $fatal(1, "fine pattern %h", therm[12:0]);
            end
        end
        $display("PASS: exhaustive 16-bit medium and 13-bit fine encoders");
        $finish;
    end
endmodule
