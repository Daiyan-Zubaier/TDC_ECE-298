`timescale 1ns/1ps
module tb_controller;
    reg clk=0; always #10 clk=~clk;
    reg rst_n=0, ena=1, start_launched=0, stop_captured=0;
    reg [3:0] stop_coarse=0;
    reg [15:0] stop_medium=16'hffff;
    reg mode_req=0;
    wire mode_active;
    reg [8:0] demo_fine=9'h1ff;
    wire arm_n,done,busy,error;
    wire [7:0] result;
    tdc_controller dut(.*);
    integer cases=0,c,m,cycles;
    reg [7:0] previous;
    task tick;
        begin
            @(posedge clk); #1;
            if(!arm_n) begin start_launched=0;stop_captured=0;end
        end
    endtask
    task ready; begin while(!arm_n) tick; tick; end endtask
    task complete;
        begin
            cycles=0;
            while(!done && cycles<80) begin tick;cycles=cycles+1;end
            if(!done || busy) $fatal(1,"completion/watchdog failed state=%d",dut.state);
        end
    endtask
    task transaction;
        input integer delta,med,corrupt;
        begin
            ready;
            stop_coarse=delta;stop_medium=(1<<med)-1;
            if(corrupt==1) stop_medium=16'h000a;
            if(corrupt==2) stop_medium=16'hffff;
            previous=result;start_launched=1;
            repeat(delta) tick;
            if(arm_n) stop_captured=1;
            repeat(4) tick;
            complete;
            if(corrupt || delta>=16) begin
                if(!error || result!==previous) $fatal(1,"bad raw transaction accepted delta=%d corrupt=%d",delta,corrupt);
            end else if(error || result!==((delta<<4)|med))
                $fatal(1,"raw delta=%d medium=%d result=%h error=%b",delta,med,result,error);
            cases=cases+1;
        end
    endtask
    initial begin
        #1; rst_n=0; repeat(3) tick; rst_n=1;
        // Every representable raw field, including all values of bit C[3].
        for(c=1;c<16;c=c+1)
            for(m=0;m<16;m=m+1) transaction(c,m,0);
        for(c=16;c<=33;c=c+1) transaction(c,3,0);
        transaction(3,2,1);transaction(3,2,2);
        ready;start_launched=1;repeat(5)tick;complete;
        if(!error) $fatal(1,"missing STOP did not time out");
        ready;start_launched=1;repeat(5)tick;
        ena=0;tick;
        if(arm_n || busy || done || error || result) $fatal(1,"disable did not abort");
        start_launched=0;stop_captured=0;ena=1;ready;
        $display("PASS: %0d raw controller transactions, all fields, wrap rejection, corruption, timeout and disable",cases);
        $finish;
    end
    initial begin #1000000; $fatal(1,"test watchdog");end
endmodule
