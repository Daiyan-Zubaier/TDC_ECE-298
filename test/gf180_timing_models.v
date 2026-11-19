`timescale 1ns/1ps
`ifdef USE_POWER_PINS
`define SIM_PG inout VDD,VSS,VNW,VPW,
`else
`define SIM_PG
`endif
// Regression-only digital timing models. They are NOT foundry models and are
// never included in source_files or synthesis. SPICE remains the timing oracle.
module gf180mcu_fd_sc_mcu7t5v0__dlya_4(`SIM_PG input I, output Z);
    assign #(0.445) Z = I;
endmodule
module gf180mcu_fd_sc_mcu7t5v0__dlya_1(`SIM_PG input I, output Z);
    assign #(0.293) Z = I;
endmodule
module gf180mcu_fd_sc_mcu7t5v0__dlyc_1(`SIM_PG input I, output Z);
    assign #(1.0975) Z = I;
endmodule
module gf180mcu_fd_sc_mcu7t5v0__dffq_1(`SIM_PG input D, CLK, output reg Q);
    always @(posedge CLK) Q <= #(0.2) D;
endmodule
module gf180mcu_fd_sc_mcu7t5v0__dffrnq_4(`SIM_PG input D, RN, CLK, output reg Q);
    always @(posedge CLK or negedge RN)
        if(!RN) Q <= #(0.1) 0;
        else Q <= #(0.8) D;
endmodule

`undef SIM_PG

`ifndef FUNCTIONAL
// RTL-only boundary buffer. Mapped tests use the foundry functional model.
module gf180mcu_fd_sc_mcu7t5v0__buf_4(input I, output Z);
    assign #0.1 Z=I;
endmodule
`endif
