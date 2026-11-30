`timescale 1ns / 1ps

/** Check raw results, invalid captures, timeouts, and disabling the TDC */
module tb_controller;
    reg clk = 0;
    reg rst_n = 0;
    reg ena = 1;
    reg start_launched = 0;
    reg stop_captured = 0;
    reg [3:0] stop_coarse = 0;
    reg [15:0] stop_medium = 16'hffff;
    reg mode_req = 0;
    wire mode_active;
    reg [12:0] demo_fine = 13'h1fff;
    wire arm_n, done, busy, error;
    wire [7:0] result;
    integer cases = 0;
    integer coarse, medium_value, cycles;
    reg [7:0] previous;

    tdc_controller dut (.*);

    always #10 clk = ~clk;

    task tick;
        begin
            @(posedge clk);
            #1;
            if (!arm_n) begin
                start_launched = 0;
                stop_captured = 0;
            end
        end
    endtask

    task ready;
        begin
            while (!arm_n) begin
                tick;
            end
            tick;
        end
    endtask

    task complete;
        begin
            cycles = 0;
            while (!done && cycles < 80) begin
                tick;
                cycles = cycles + 1;
            end
            if (!done || busy) begin
                $fatal(1, "completion/watchdog failed state=%d", dut.state);
            end
        end
    endtask

    task transaction;
        input integer delta, medium_region, corruption;
        begin
            ready;
            stop_coarse = delta;
            stop_medium = (1 << medium_region) - 1;

            /** Corruption 1 adds a bubble; corruption 2 fills every tap */
            if (corruption == 1) begin
                stop_medium = 16'h000a;
            end
            if (corruption == 2) begin
                stop_medium = 16'hffff;
            end

            previous = result;
            start_launched = 1;
            repeat (delta) tick;
            if (arm_n) begin
                stop_captured = 1;
            end
            repeat (4) tick;
            complete;

            if (corruption || delta >= 16) begin
                if (!error || result !== previous) begin
                    $fatal(1, "bad raw transaction accepted delta=%d corrupt=%d",
                           delta, corruption);
                end
            end else if (error || result !== ((delta << 4) | medium_region)) begin
                $fatal(1, "raw delta=%d medium=%d result=%h error=%b",
                       delta, medium_region, result, error);
            end
            cases = cases + 1;
        end
    endtask

    initial begin
        #1;
        rst_n = 0;
        repeat (3) tick;
        rst_n = 1;

        /** Check every valid coarse and medium value */
        for (coarse = 1; coarse < 16; coarse = coarse + 1) begin
            for (medium_value = 0; medium_value < 16; medium_value = medium_value + 1) begin
                transaction(coarse, medium_value, 0);
            end
        end

        /** Wrapped counts and invalid taps must preserve the previous result */
        for (coarse = 16; coarse <= 33; coarse = coarse + 1) begin
            transaction(coarse, 3, 0);
        end
        transaction(3, 2, 1);
        transaction(3, 2, 2);

        /** Missing STOP must time out */
        ready;
        start_launched = 1;
        repeat (5) tick;
        complete;
        if (!error) begin
            $fatal(1, "missing STOP did not time out");
        end

        /** Disabling the TDC must abort the active measurement */
        ready;
        start_launched = 1;
        repeat (5) tick;
        ena = 0;
        tick;
        if (arm_n || busy || done || error || result) begin
            $fatal(1, "disable did not abort");
        end
        start_launched = 0;
        stop_captured = 0;
        ena = 1;
        ready;

        $display("PASS: %0d raw controller transactions, all fields, wrap rejection, corruption, timeout and disable", cases);
        $finish;
    end

    initial begin
        #1000000;
        $fatal(1, "test watchdog");
    end
endmodule
