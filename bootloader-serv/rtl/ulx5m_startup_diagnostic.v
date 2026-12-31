/* Opt-in ULX5M V005 startup witnesses. No feedback into the bootloader. */
`default_nettype none
module ulx5m_startup_diagnostic (
    input  wire clk25,
    input  wire clk48,
    input  wire locked,
    input  wire config_reset,
    input  wire reset,
    input  wire mode_valid,
    output wire [5:0] status
);
    // Divide by two to make clock activity visible at ordinary LA rates.
    // Never gate these witnesses with reset or lock.
    reg tick25 = 1'b0;
    reg tick48 = 1'b0;
    always @(posedge clk25)
        tick25 <= ~tick25;
    always @(posedge clk48)
        tick48 <= ~tick48;

    assign status = {mode_valid, reset, config_reset, locked, tick48, tick25};
endmodule
`default_nettype wire
