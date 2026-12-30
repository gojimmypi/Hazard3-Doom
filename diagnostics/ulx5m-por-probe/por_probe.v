// Isolated SRAM-only diagnostic; never include in production FPGA images.
`default_nettype none
module top (
    input wire por_en,
    output wire led0,
    output wire led1
);
    wire por_level;
    CC_IBUF #(
        .PULLUP(1'b0),
        .PULLDOWN(1'b0),
        .KEEPER(1'b0)
    ) por_i (
        .I(por_en),
        .Y(por_level)
    );
    assign led0 = por_level;
    assign led1 = ~por_level;
endmodule
`default_nettype wire
