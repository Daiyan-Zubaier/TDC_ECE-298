/** Port-only view for the custom GDS. Use project.v for simulation */
`default_nettype none
module tt_um_daiyan_elisa_tdc (
    inout wire VPWR,
    inout wire VGND,
    input wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    inout wire [7:0] ua,
    input wire ena,
    input wire clk,
    input wire rst_n
);
endmodule
`default_nettype wire
