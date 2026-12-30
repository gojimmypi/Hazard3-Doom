/*
 * ULX5M-GS SERV USB runtime with independent configuration handoff
 *
 * vim: ts=4 sw=4
 *
 * Copyright (C) 2019  Sylvain Munaut <tnt@246tNt.com>
 * All rights reserved.
 *
 * BSD 3-clause, see LICENSE.bsd
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions are met:
 *     * Redistributions of source code must retain the above copyright
 *       notice, this list of conditions and the following disclaimer.
 *     * Redistributions in binary form must reproduce the above copyright
 *       notice, this list of conditions and the following disclaimer in the
 *       documentation and/or other materials provided with the distribution.
 *     * Neither the name of the <organization> nor the
 *       names of its contributors may be used to endorse or promote products
 *       derived from this software without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
 * ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
 * WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
 * DISCLAIMED. IN NO EVENT SHALL <COPYRIGHT HOLDER> BE LIABLE FOR ANY
 * DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
 * (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
 * LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
 * ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
 * (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
 * SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 */

/* Application-side USB runtime. No SPI pins or flash writer exist here.
 * clk_app is the buffered 25 MHz clock for the surrounding application.
 */
`default_nettype none
module ulx5m_usb_dfu_runtime #(
    parameter FW_IMAGE = "build-ulx5m-gs/runtime-secondary/ulx5m_runtime.hex",
    parameter RETURN_CMD_FILE = "build-ulx5m-gs/runtime-secondary/return.hex",
    parameter integer DISCONNECT_BITS = 19
) (
    input wire clk25,
    output wire clk_app,
    inout wire usb_dp,
    inout wire usb_dn,
    inout wire usb_pull_p
);
    localparam integer RAM_AW = 13;
    localparam integer WB_N = 5;
    localparam integer WB_DW = 32;
    localparam integer WB_AW = 16;
    wire clk48, reset, fw_reset;
    wire bram_init_ready, bram_init_failed;
    sysmgr_gatemate clocks (
        .clk_in(clk25), .rst_in(1'b0), .clk_25m(clk_app),
        .clk_48m(clk48), .rst_out(reset), .locked()
    );

    // Restart the copy on clock reset. Keep SERV, USB attach and the return
    // request in reset until the entire RAM has passed readback.
    ulx5m_normal_boot_reset runtime_reset_i (
        .clk(clk48), .rst(reset),
        .mode_valid(bram_init_ready && !bram_init_failed),
        .fw_reset(fw_reset)
    );

    wire mem_valid, mem_instr, mem_ready;
    wire bridge_valid, bridge_ready;
    wire [31:0] bridge_rdata;
    wire [31:0] mem_addr, mem_rdata, mem_wdata;
    wire [3:0] mem_wstrb;
    wire [RAM_AW-1:0] bram_addr;
    wire [31:0] bram_rdata, bram_wdata;
    wire [3:0] bram_wmsk;
    wire bram_we;

    wire [WB_AW-1:0] wb_addr;
    wire [WB_DW-1:0] wb_wdata;
    wire [WB_DW/8-1:0] wb_wmsk;
    wire [WB_DW*WB_N-1:0] wb_rdata_flat;
    wire [WB_DW-1:0] wb_rdata [0:WB_N-1];
    wire [WB_N-1:0] wb_cyc, wb_ack;
    wire wb_we;
    genvar i;
    generate for (i = 0; i < WB_N; i = i + 1) begin : gen_rdata
        assign wb_rdata_flat[i*WB_DW+:WB_DW] = wb_rdata[i];
    end endgenerate

    // SERV RV32I processor, clocked from the 48 MHz PLL.
    soc_serv_cpu serv_i (
        .clk(clk48), .rst(fw_reset),
        .mem_valid(mem_valid), .mem_instr(mem_instr),
        .mem_ready(mem_ready), .mem_addr(mem_addr),
        .mem_wdata(mem_wdata), .mem_wstrb(mem_wstrb),
        .mem_rdata(mem_rdata)
    );

    // GateMate-specific response staging: isolate the synchronous BRAM output
    // from CPU instruction decode. Stall the bridge after it acknowledges
    // a request until the CPU has observed the registered response. This also
    // prevents repeated writes while the CPU is consuming that response.
    // USB and CPU still run from the same 48 MHz clock (no clock-domain crossing).
    soc_mem_response_reg response_i (
        .clk(clk48), .rst(fw_reset),
        .cpu_valid(mem_valid), .cpu_ready(mem_ready), .cpu_rdata(mem_rdata),
        .bridge_valid(bridge_valid), .bridge_ready(bridge_ready),
        .bridge_rdata(bridge_rdata)
    );

    // Register Wishbone acknowledgements and read data before returning them
    // to SERV. Register BRAM requests and delay their acknowledgement to
    // match synchronous BRAM reads; this shortens the BRAM write timing path.
    soc_bridge #(
        .RAM_AW(RAM_AW), .WB_N(WB_N),
        .WB_DW(WB_DW), .WB_AW(WB_AW), .WB_AI(2),
        .WB_REG(4), .BRAM_REG(1)
        // The misc mode register retains 0x3 after a BTN2 DFU read.
        // Mask inactive peripherals so stale data cannot alter USB CSR bits.
        , .WB_DECODE_RDATA(1)
    ) bridge_i (
        .pb_addr(mem_addr), .pb_rdata(bridge_rdata),
        .pb_wdata(mem_wdata), .pb_wstrb(mem_wstrb),
        .pb_valid(bridge_valid), .pb_ready(bridge_ready),
        .bram_addr(bram_addr), .bram_rdata(bram_rdata),
        .bram_wdata(bram_wdata), .bram_wmsk(bram_wmsk),
        .bram_we(bram_we), .wb_addr(wb_addr),
        .wb_wdata(wb_wdata), .wb_wmsk(wb_wmsk),
        .wb_rdata(wb_rdata_flat), .wb_cyc(wb_cyc),
        .wb_we(wb_we), .wb_ack(wb_ack),
        .clk(clk48), .rst(fw_reset)
    );

    // Firmware is compiled into a read-only initialization ROM before
    // GateMate synthesis. No ECP5 ecpbram patching is needed.
    soc_bram_gatemate #(.AW(RAM_AW), .INIT_FILE(FW_IMAGE)) bram_i (
        .addr(bram_addr), .rdata(bram_rdata),
        .wdata(bram_wdata), .wmsk(bram_wmsk),
        .we(bram_we), .clk(clk48), .rst(reset),
        .ready(bram_init_ready), .failed(bram_init_failed)
    );

    // Startup assembly writes LED witnesses here; the application owns LEDs.
    reg misc_ack = 1'b0;
    always @(posedge clk48) begin
        if (fw_reset)
            misc_ack <= 1'b0;
        else
            misc_ack <= wb_cyc[0] && !misc_ack;
    end
    assign wb_ack[0] = misc_ack;
    assign wb_rdata[0] = 32'd0;

    // Peripheral 1: console UART (TX unconnected; RX idle).
    wire unused_uart_tx;
    uart_wb #(.DIV_WIDTH(16), .DW(WB_DW)) uart_i (
        .uart_tx(unused_uart_tx), .uart_rx(1'b1),
        .bus_addr(wb_addr[1:0]), .bus_wdata(wb_wdata),
        .bus_rdata(wb_rdata[1]), .bus_cyc(wb_cyc[1]),
        .bus_ack(wb_ack[1]), .bus_we(wb_we),
        .clk(clk48), .rst(fw_reset)
    );

    wire [8:0] ep_tx_addr, ep_rx_addr;
    wire [31:0] ep_tx_data, ep_rx_data;
    wire ep_tx_we, ep_rx_re;
    wire usb_attach;
    wire usb_core_reset = fw_reset;

    // Peripheral 2: USB controller using the same GateMate PHY as the primary.
    usb #(.TARGET("GATEMATE"), .EPDW(32),
           .EP0_RAW_FREE_READ(1),
           .EP0_TRACE(1), .RX_TX_GUARD(1),
           .MC_INIT_FILE("build-ulx5m-gs/usb_trans_mc.hex")) usb_i (
        .pad_dp(usb_dp), .pad_dn(usb_dn), .pad_pu(usb_attach),
        .ep_tx_addr_0(ep_tx_addr), .ep_tx_data_0(ep_tx_data),
        .ep_tx_we_0(ep_tx_we), .ep_rx_addr_0(ep_rx_addr),
        .ep_rx_data_1(ep_rx_data), .ep_rx_re_0(ep_rx_re),
        .ep_clk(clk48),
        .bus_addr(wb_addr[11:0]), .bus_din(wb_wdata[15:0]),
        .bus_dout(wb_rdata[2][15:0]),
        .bus_cyc(wb_cyc[2]), .bus_we(wb_we),
        .bus_ack(wb_ack[2]), .irq(), .sof(),
        .clk(clk48), .rst(usb_core_reset)
    );
    assign wb_rdata[2][31:16] = 16'h0000;

    // USB full-speed D+ attach uses the board diode/1k resistor circuit.
    // High -> pull D+ up; disabled -> high-Z (never drive low).
    // USB_PULL_N is not used and must remain unconstrained/high-Z.
    CC_IOBUF #(.V_IO("3.3"), .PULLUP(1'b0), .PULLDOWN(1'b0)) attach_i (
        .IO(usb_pull_p), .A(1'b1), .T(~usb_attach | usb_core_reset), .Y()
    );

    // Peripheral 3: endpoint RAM window shared with the USB controller.
    reg wb_ack_ep;
    always @(posedge clk48) begin
        if (fw_reset)
            wb_ack_ep <= 1'b0;
        else
            wb_ack_ep <= wb_cyc[3] & ~wb_ack_ep;
    end
    assign wb_ack[3] = wb_ack_ep;
    assign ep_tx_addr = wb_addr[8:0];
    assign ep_tx_data = wb_wdata;
    assign ep_tx_we = wb_cyc[3] & ~wb_ack_ep & wb_we;
    assign ep_rx_addr = wb_addr[8:0];
    assign ep_rx_re = 1'b1;
    assign wb_rdata[3] = wb_cyc[3] ? ep_rx_data : 32'h00000000;

    // Fixed, one-way return request. No flash address can be supplied by USB.
    reg return_ack = 1'b0;
    reg return_requested = 1'b0;
    always @(posedge clk48) begin
        if (fw_reset) begin
            return_ack <= 1'b0;
            return_requested <= 1'b0;
        end else begin
            return_ack <= wb_cyc[4] && !return_ack;
            if (wb_cyc[4] && !return_ack && wb_we && wb_addr == 0 &&
                wb_wmsk == 4'hf && wb_wdata == 32'h44554652)
                return_requested <= 1'b1;
        end
    end
    assign wb_ack[4] = return_ack;
    assign wb_rdata[4] = {31'd0, return_requested};

    // Once synchronized, the independent board clock finishes the sequence
    // even if reconfiguration stops the USB PLL. 2^19 / 25 MHz is about 21 ms.
    ulx5m_cfg_autoboot_25 #(
        .STARTUP_BITS(DISCONNECT_BITS),
        .CMD_FILE(RETURN_CMD_FILE)
    ) cfg25_i (
        .clk25(clk_app), .normal_mode(return_requested), .release_spi()
    );
endmodule
`default_nettype wire
