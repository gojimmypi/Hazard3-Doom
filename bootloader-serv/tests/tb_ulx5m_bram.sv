`timescale 1ns/1ps
`default_nettype none
module tb_ulx5m_bram;
    reg clk = 0, rst = 1, we = 1;
    reg [12:0] addr = 0;
    reg [31:0] wdata = 32'hdeadbeef;
    reg [3:0] wmsk = 15;
    wire [31:0] rdata;
    wire ready, failed;
    localparam IMAGE = "build-ulx5m-gs/maintenance/ulx5m_bootloader.hex";
    reg [31:0] refrom [0:4095];
    soc_bram_gatemate #(.INIT_FILE(IMAGE)) dut(.*);
    wire fw_reset;
    ulx5m_normal_boot_reset release_i (
        .clk(clk), .rst(rst), .mode_valid(ready && !failed), .fw_reset(fw_reset)
    );
    always #5 clk = ~clk;
    always @(negedge clk)
        if ((!ready || failed || rst) && fw_reset !== 1)
            $fatal(1,"premature firmware release");
    initial #4000000 $fatal(1,"timeout");

    task restart;
        begin
            #1 rst = 1;
            @(negedge clk);
            if (ready !== 0 || failed !== 0) $fatal(1,"reset");
            rst = 0;
        end
    endtask

    task expect_failure(input integer bad);
        begin
            restart();
            wait (dut.state == dut.WAIT_RAM && dut.index == 0);
            @(negedge clk);
            dut.mem[bad] = dut.mem[bad] ^ 32'h80000000;
            wait (failed || ready);
            repeat (5) begin
                @(negedge clk);
                if (ready !== 0 || failed !== 1 || dut.ram_wmsk !== 0)
                    $fatal(1,"failed open at %0d",bad);
            end
        end
    endtask

    integer i, j;
    reg [31:0] prior;
    initial begin
        $readmemh(IMAGE,refrom);
        restart();
        repeat (23) @(negedge clk);
        restart();
        // A pending CPU write must not affect either initialization pass.
        wait (ready || failed);
        @(negedge clk);
        if (ready !== 1 || failed !== 0) $fatal(1,"startup");
        we = 0;
        for (i = 0; i < 8192; i = i + 1) begin
            addr = i;
            @(negedge clk);
            if (fw_reset !== 0) $fatal(1,"firmware held after verification");
            if (rdata !== (i < 4096 ? refrom[i] : 32'b0)) $fatal(1,"word %0d",i);
        end
        addr = 0;
        prior = refrom[0];
        for (i = 0; i < 16; i = i + 1) begin
            we = 1;
            wmsk = i;
            wdata = ~prior;
            @(negedge clk);
            if (rdata !== prior) $fatal(1,"read-first");
            we = 0;
            for (j = 0; j < 4; j = j + 1)
                if (wmsk[j]) prior[8*j+:8] = wdata[8*j+:8];
            @(negedge clk);
            if (rdata !== prior) $fatal(1,"mask %0d",i);
        end
        we = 1;
        expect_failure(0);
        expect_failure(4095);
        expect_failure(4096);
        expect_failure(8191);
        restart();
        wait (ready || failed);
        @(negedge clk);
        we = 0;
        @(negedge clk);
        if (!ready || failed || rdata !== refrom[0]) $fatal(1,"recovery");
        $display("PASS 8192 words, all byte masks, reset and fault recovery");
        $finish;
    end
endmodule
`default_nettype wire
