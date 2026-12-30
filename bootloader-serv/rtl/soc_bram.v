/*
 * bootloader/rtl/soc_bram.v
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

`default_nettype none

module soc_bram #(
	parameter integer AW = 8,
	parameter INIT_FILE = ""
)(
	input  wire [AW-1:0] addr,
	output reg  [31:0] rdata,
	input  wire [31:0] wdata,
	input  wire [ 3:0] wmsk,
	input  wire we,
	input  wire clk
);

	reg [31:0] mem [0:(1<<AW)-1];

	initial
		if (INIT_FILE != "")
			$readmemh(INIT_FILE, mem);

	always @(posedge clk) begin
		rdata <= mem[addr];
		if (we & wmsk[0]) mem[addr][ 7: 0] <= wdata[ 7: 0];
		if (we & wmsk[1]) mem[addr][15: 8] <= wdata[15: 8];
		if (we & wmsk[2]) mem[addr][23:16] <= wdata[23:16];
		if (we & wmsk[3]) mem[addr][31:24] <= wdata[31:24];
	end

endmodule // soc_bram

`default_nettype wire

// Experimental GateMate firmware initialization workaround.
// Keep CPU and bus masters in reset until ready. No flash operations.
`default_nettype none
module soc_bram_gatemate #(
    parameter integer AW = 13,
    parameter INIT_FILE = "",
    parameter integer ROM_AW = (AW > 12 ? 12 : AW)
)(
    input wire [AW-1:0] addr,
    output reg [31:0] rdata,
    input wire [31:0] wdata,
    input wire [3:0] wmsk,
    input wire we,
    input wire clk,
    input wire rst,
    output wire ready,
    output reg failed = 1'b0
);
    (* ram_style = "block" *) reg [31:0] rom [0:(1<<ROM_AW)-1];
    (* ram_style = "block" *) reg [31:0] mem [0:(1<<AW)-1];
    // The boot image contains exactly 2**ROM_AW words including padding.
    // A second initializer can overwrite $readmemh in the synthesized ROM.
    initial $readmemh(INIT_FILE, rom);

    localparam [2:0] WAIT_ROM=0, COPY=1, WAIT_RAM=2, CHECK=3, RUN=4,
                     ERROR=5, SAMPLE=6, COMPARE=7;
    reg [31:0] readback, expected;
    reg mismatch;
    reg [2:0] state = WAIT_ROM;
    reg [AW-1:0] index = 0;
    reg [31:0] rom_q;
    assign ready = (state == RUN) && !rst && !failed;
    wire [AW-1:0] ram_addr = ready ? addr : index;
    wire [31:0] ram_wdata = ready ? wdata : rom_q;
    wire [3:0] ram_wmsk = rst ? 4'b0 : ready ? (we ? wmsk : 4'b0) :
                          state == COPY ? 4'hf : 4'b0;
    // Preserve the original synchronous read-first, byte-write interface.
    always @(posedge clk) begin
        rom_q <= (index < (1<<ROM_AW)) ? rom[index[ROM_AW-1:0]] : 32'b0;
        rdata <= mem[ram_addr];
        // Only the verifier is pipelined. SERV still sees the original read.
        readback <= rdata;
        expected <= rom_q;
        mismatch <= (readback !== expected);
        if (ram_wmsk[0]) mem[ram_addr][7:0] <= ram_wdata[7:0];
        if (ram_wmsk[1]) mem[ram_addr][15:8] <= ram_wdata[15:8];
        if (ram_wmsk[2]) mem[ram_addr][23:16] <= ram_wdata[23:16];
        if (ram_wmsk[3]) mem[ram_addr][31:24] <= ram_wdata[31:24];
    end
    always @(posedge clk) begin
        if (rst) begin
            state <= WAIT_ROM;
            index <= 0;
            failed <= 0;
        end else begin
            case (state)
                WAIT_ROM: state <= COPY;
                // Finish the entire copy before checking, so a later write
                // aliasing an earlier address cannot escape verification.
                COPY: begin
                    index <= index + 1'b1;
                    state <= (&index) ? WAIT_RAM : WAIT_ROM;
                end
                WAIT_RAM: state <= SAMPLE;
                SAMPLE: state <= COMPARE;
                COMPARE: state <= CHECK;
                CHECK: begin
                    if (mismatch !== 1'b0) begin
                        failed <= 1;
                        state <= ERROR;
                    end else if (&index) state <= RUN;
                    else begin
                        index <= index + 1'b1;
                        state <= WAIT_RAM;
                    end
                end
                RUN: state <= RUN;
                ERROR: state <= ERROR;
                default: begin failed <= 1; state <= ERROR; end
            endcase
        end
    end
endmodule
`default_nettype wire
