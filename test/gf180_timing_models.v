`timescale 1ns / 1ps

`ifdef USE_POWER_PINS
`define SIM_PG inout VDD, VSS, VNW, VPW,
`else
`define SIM_PG
`endif

/** Test-only delay models. Use foundry SPICE models for circuit timing */
module gf180mcu_fd_sc_mcu7t5v0__dlya_4 (
    `SIM_PG
    input I,
    output Z
);
    assign #(0.445) Z = I;
endmodule

module gf180mcu_fd_sc_mcu7t5v0__dlya_1 (
    `SIM_PG
    input I,
    output Z
);
    assign #(0.293) Z = I;
endmodule

module gf180mcu_fd_sc_mcu7t5v0__dlyc_1 (
    `SIM_PG
    input I,
    output Z
);
    assign #(1.0975) Z = I;
endmodule

module gf180mcu_fd_sc_mcu7t5v0__dffq_1 (
    `SIM_PG
    input D,
    input CLK,
    output reg Q
);
    always @(posedge CLK) begin
        Q <= #(0.2) D;
    end
endmodule

module gf180mcu_fd_sc_mcu7t5v0__dffrnq_4 (
    `SIM_PG
    input D,
    input RN,
    input CLK,
    output reg Q
);
    always @(posedge CLK or negedge RN) begin
        if (!RN) begin
            Q <= #(0.1) 0;
        end else begin
            Q <= #(0.8) D;
        end
    end
endmodule

`undef SIM_PG

`ifndef FUNCTIONAL
/** RTL buffer model. Mapped tests use the foundry buffer */
module gf180mcu_fd_sc_mcu7t5v0__buf_4 (
    input I,
    output Z
);
    assign #0.1 Z = I;
endmodule
`endif
