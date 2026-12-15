/* Opt-in primary startup policy: BTN2 or a host claim wins permanently.
 * No normal-mode transition may occur once a DFU session is admitted. */
`default_nettype none
module ulx5m_dfu_entry_window #(
    parameter integer WINDOW_BITS = 29 // 2^29 / 48 MHz = about 11.2 seconds
)(
    input wire clk,
    input wire rst,
    input wire config_reset,
    input wire mode_valid,
    input wire btn2_selected,
    input wire claim,
    output wire dfu_selected,
    output wire claimed
);
    reg [WINDOW_BITS-1:0] count = 0;
    localparam integer COUNT_SPLIT = (WINDOW_BITS + 1) / 2;
    reg hold_dfu = 1'b0;
    // Configuration-lifetime boot inhibit, not a retained write authorization.
    // A recoverable PLL/firmware reset clears the session but must not restart
    // the autonomous boot countdown for a previously admitted DFU session.
    reg stay_dfu = 1'b0;
    reg normal_committed = 1'b0;
    assign claimed = !rst && !config_reset && mode_valid && !normal_committed &&
                     (btn2_selected || hold_dfu);
    assign dfu_selected = mode_valid && !normal_committed;

    always @(posedge clk or posedge config_reset) begin
        if (config_reset)
            stay_dfu <= 1'b0;
        else if (!rst && mode_valid && !normal_committed &&
                 (btn2_selected || claim))
            stay_dfu <= 1'b1;
    end

    always @(posedge clk) begin
        if (rst || config_reset) begin
            count <= 0;
            hold_dfu <= 1'b0;
            normal_committed <= 1'b0;
        end else if (mode_valid && !normal_committed && !hold_dfu) begin
            if (btn2_selected || claim)
                hold_dfu <= 1'b1;
            else if (!stay_dfu) begin
                if (&count)
                    normal_committed <= 1'b1;
                else begin
                    // Parallel carry shortens the 48 MHz timer increment path.
                    count[COUNT_SPLIT-1:0] <= count[COUNT_SPLIT-1:0] + 1'b1;
                    count[WINDOW_BITS-1:COUNT_SPLIT] <= count[WINDOW_BITS-1:COUNT_SPLIT] + (&count[COUNT_SPLIT-1:0]);
                end
            end
        end
    end
endmodule
`default_nettype wire
