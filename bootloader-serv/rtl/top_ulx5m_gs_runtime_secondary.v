// Opt-in USB runtime variant of the existing native LED example.
module top_ulx5m_gs_runtime_secondary (
    input wire clk25,
    output wire [7:0] led_n,
    inout wire usb_dp,
    inout wire usb_dn,
    inout wire usb_pull_p
);
    wire clk_app;
    ulx5m_usb_dfu_runtime runtime_i (
        .clk25(clk25), .clk_app(clk_app), .usb_dp(usb_dp),
        .usb_dn(usb_dn), .usb_pull_p(usb_pull_p)
    );
    top_ulx5m_gs_secondary blinky_i (.clk25(clk_app), .led_n(led_n));
endmodule
