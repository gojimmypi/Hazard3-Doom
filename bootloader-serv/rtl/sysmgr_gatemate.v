/* GateMate 25 MHz to 48 MHz clock/reset for ULX5M-GS.
 * CC_PLL ports and timing follow Cologne Chip UG1001, section 7.3.
 * No ECP5 primitives are used here.
 */
`default_nettype none

module sysmgr_gatemate (
    input  wire clk_in,
    input  wire rst_in,
    output wire clk_25m,
    output wire clk_48m,
    output wire rst_out,
    output wire locked,
    output wire config_reset
);
    wire clk_ref;
    wire clk_pll;
    wire pll_locked;
    wire usr_rstn;

    CC_IBUF #(
        .PIN_NAME("IO_SB_A8"),
        .V_IO("1.8")
    ) clk_buf_i (
        .I(clk_in),
        .Y(clk_ref)
    );

    // GateMate clock inputs must be buffered once, then split to the PLL
    // reference and an independent global fabric clock. A raw clk_in net
    // feeding CC_CFG_CTRL can fail routing as a GPIO clock sink.
    CC_BUFG cfg_clock_i (
        .I(clk_ref),
        .O(clk_25m)
    );

    // nextpnr ff473630 selected 47.5 MHz for CC_PLL (including
    // LOW_JITTER=0). Pin the revised 48 MHz internal-feedback configuration
    // exercised in the December 18 startup diagnostic. Bit numbering below
    // is the CC_PLL_ADV parameter vector (LSB = bit 0), as unpacked by
    // GateMatePacker::pack_pll() in nextpnr ff473630, not a bare PLL_SETUP
    // schematic. Source:
    // https://github.com/YosysHQ/nextpnr/blob/ff473630/himbaechel/uarch/gatemate/pack_clocking.cc
    //
    // Bits     Field             Dec  Binary       Reason
    // [4:0]    CI_FILTER_CONST     2  00010        Keep tool-default integral filter.
    // [9:5]    CP_FILTER_CONST     4  00100        Keep tool-default proportional filter.
    // [15:10]  N1                 24  011000       First feedback factor 24 (was 12).
    // [25:16]  N2                 32  0000100000   Second feedback factor 32 (was 16).
    // [31:26]  M1                  2  000010       First output factor 2 (unchanged).
    // [41:32]  M2                  4  0000000100   Second output factor 4 (was 5).
    // [53:42]  K                  25  000000011001  Divide 25 MHz reference to 1 MHz (was /5).
    // [54]     FB_PATH             0  0            Internal feedback, no fabric loop.
    // [65:55]  FINE_TUNE         200  00011001000  Keep tool-default fine tuning.
    // [68:66]  COARSE_TUNE         4  100          Keep tool-default coarse tuning.
    // [73:69]  AO_SW               8  01000        Keep tool-default analog switch setting.
    // [74]     OPEN_LOOP           0  0            Retain closed-loop operation.
    // [75]     ENFORCE_LOCK        0  0            Retain tool-default lock enforcement setting.
    // [76]     PFD_SEL             0  0            Keep tool-default PFD selection.
    // [77]     LOCK_DETECT_WIN     0  0            Keep tool-default lock detection window.
    // [78]     SYNC_BYPASS         0  0            Keep tool-default synchronizer setting.
    // [80:79]  FILTER_SHIFT        2  10           Keep tool-default filter scaling.
    // [81]     FAST_LOCK           1  1            Retain tool-default fast-lock setting.
    // [84:82]  SAR_LIMIT           2  010          Keep tool-default SAR limit.
    // [85]     OP_LOCK             0  0            Keep tool-default operating-lock setting.
    // [86]     PDIV1_SEL           1  1            Select divide-by-two (PDIV1=2).
    // [87]     PDIV0_MUX           1  1            Select divided output in this packer.
    // [88]     EN_COARSE_TUNE      1  1            Retain tool-default coarse tuning enable.
    // [89]     EN_USR_CFG          0  0            No user reconfiguration.
    // [90]     PLL_EN_SEL          0  0            Retain tool-default enable selection.
    // [95:91]  NOT_UNPACKED       0  00000        Keep zero; no meaning inferred.
    //
    // Reference/PFD = 25/25 = 1 MHz (previously 5 MHz).
    // DCO  = 25*N1*N2*PDIV1/K = 25*24*32*2/25 = 1536 MHz.
    // CLK0 = DCO/(2*PDIV1*M1*M2) = 1536/(2*2*2*4) = 48 MHz.
    // N1*N2=768 and M1*M2=8 give the desired DCO and output division.
    // The revised /2 prescale feeds N1/M1 at 768 MHz; N2 sees 32 MHz
    // and M2 sees 384 MHz, below their respective divider limits in
    // GateMate DS1001 Table 2.60 (economy mode). This is nominal math,
    // not a measurement of board voltage or clock behavior.
    // The old 1920 MHz DCO candidate showed intermittent clock/lock loss.
    // Only N1, N2, M2 and K changed; all other bits are inherited from the
    // prior configuration and the packer's CC_PLL defaults. Their individual
    // analog effects have not been characterized. The lower DCO is a candidate,
    // not proof of better lock, jitter, or cold-start SPI configuration.
    // Both banks identical; no dynamic configuration or external feedback.
    CC_PLL_ADV #(
        .PLL_CFG_A(96'h01cb01106400640408206082),
        .PLL_CFG_B(96'h01cb01106400640408206082)
    ) pll_i (
        .CLK_REF(clk_ref),
        .USR_CLK_REF(1'b0),
        .USR_SEL_A_B(1'b0),
        .CLK_FEEDBACK(1'b0),
        .USR_LOCKED_STDY_RST(1'b1),
        .USR_PLL_LOCKED_STDY(),
        .USR_PLL_LOCKED(pll_locked),
        .CLK0(clk_pll),
        .CLK90(),
        .CLK180(),
        .CLK270(),
        .CLK_REF_OUT()
    );

    CC_BUFG bufg_i (
        .I(clk_pll),
        .O(clk_48m)
    );

    CC_USR_RSTN config_reset_i (
        .USR_RSTN(usr_rstn)
    );

    // Hold reset for 256 clocks after the FPGA has configured and PLL locks.
    // Output resets asserted HIGH, as in the original ECP5 sysmgr module.
    reg [7:0] release_count = 8'd0;
    reg ready = 1'b0;
    always @(posedge clk_48m or negedge usr_rstn) begin
        if (!usr_rstn) begin
            release_count <= 8'd0;
            ready <= 1'b0;
        end else if (rst_in || !pll_locked) begin
            release_count <= 8'd0;
            ready <= 1'b0;
        end else if (!ready) begin
            release_count <= release_count + 8'd1;
            if (&release_count)
                ready <= 1'b1;
        end
    end

    // Separate configuration reset from the recoverable clock/firmware reset.
    assign config_reset = !usr_rstn;
    assign locked = pll_locked;
    assign rst_out = !ready;
endmodule

`default_nettype wire
