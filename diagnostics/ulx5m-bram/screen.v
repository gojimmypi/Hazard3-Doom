// ULX5M-GS V005. SRAM only. No CPU, PLL, USB, SPI or configuration controller.
// Never assign POR_EN / IO_WA_A3 (JP1 closed). Never program this into flash.
`default_nettype none
module bram_screen(input wire clk25, output wire [5:0] startup_diag);
    wire clk;
    CC_BUFG clock_i(.I(clk25), .O(clk));
    reader test_i(.clk(clk), .pins(startup_diag));
endmodule

module reader(input wire clk, output wire [5:0] pins);
    reg [15:0] settle = 0;
    reg [2:0] phase = 0;
    reg [11:0] addr = 0;
    reg [5:0] lane = 0;
    reg [3:0] tick = 0;
    reg [4:0] data = 0;
    reg sample = 0;
    wire [319:0] q;
    wire fill = phase == 2 || phase == 4;
    wire write_ram = fill && tick == 3;
    wire [4:0] pattern = addr[4:0] ^ addr[9:5] ^ {addr[11:10],3'b101};
    // Each lane has a distinct initialization signature. Write the same
    // pattern back, then its complement. Only volatile FPGA RAM is written.
    generate
        for (genvar i = 0; i < 64; i = i + 1) begin : bank
            reg [4:0] mem [0:4095];
            initial $readmemh($sformatf("bank%02d.hex", i), mem);
            reg [4:0] r;
            wire [4:0] word_in = pattern ^ i[4:0] ^ {5{i[5] && addr[0]}} ^ {5{phase[2]}};
            always @(posedge clk) begin
                r <= mem[addr];
                if (write_ram) mem[addr] <= word_in;
            end
            assign q[5*i+:5] = r;
        end
    endgenerate
    assign pins = {sample,data};
    // A 32-code preamble and reversed trailer bracket three full scans.
    // The four-stage mux keeps the path from distant blocks short.
    reg [79:0] group;
    reg [19:0] subset;
    reg [4:0] selected;
    always @(posedge clk) begin
        group <= q[80*lane[5:4]+:80];
        subset <= group[20*lane[3:2]+:20];
        selected <= subset[5*lane[1:0]+:5];
        if (!(&settle)) settle <= settle + 1'b1;
        else if (phase != 7) begin
            if (tick == 7)
                data <= phase == 0 ? lane[4:0] : phase == 6 ? ~lane[4:0] : selected;
            if (tick == 10 && !fill) sample <= 1;
            if (tick == 14) sample <= 0;
            if (tick == 15) begin
                if ((phase == 0 || phase == 6) && lane == 31) begin
                    phase <= phase + 1'b1;
                    lane <= 0;
                end else if (fill || &lane) begin
                    lane <= 0;
                    addr <= addr + 1'b1;
                    if (&addr) phase <= phase + 1'b1;
                end else lane <= lane + 1'b1;
            end
            tick <= tick + 1'b1;
        end
    end
endmodule
`default_nettype wire
