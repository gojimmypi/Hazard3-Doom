`timescale 1ns/1ps
`default_nettype none
module tb_ulx5m_startup_diagnostic;
    reg clk25 = 0, clk48 = 0;
    reg running = 1;
    reg locked = 0, config_reset = 1, reset = 1, mode_valid = 0;
    wire [5:0] status;
    ulx5m_startup_diagnostic dut (
        .clk25(clk25), .clk48(clk48), .locked(locked),
        .config_reset(config_reset), .reset(reset), .mode_valid(mode_valid),
        .status(status)
    );
    always #20 clk25 = ~clk25;
    always #10 if (running) clk48 = ~clk48;

    reg previous;
    initial begin
        #1;
        if (status !== 6'b011000) $fatal(1, "initial state");
        #20;
        if (status[1:0] !== 2'b11) $fatal(1, "clocks under reset");
        locked = 1; config_reset = 0; reset = 0; mode_valid = 1;
        #1;
        if (status[5:2] !== 4'b1001) $fatal(1, "running state");
        locked = 0; reset = 1; mode_valid = 0;
        #1;
        if (status[5:2] !== 4'b0100) $fatal(1, "lock loss/reset");
        running = 0;
        previous = status[1];
        repeat (4) begin
            @(posedge clk25); #1;
            if (status[1] !== previous) $fatal(1, "stopped PLL not visible");
        end
        previous = status[0];
        @(posedge clk25); #1;
        if (status[0] === previous) $fatal(1, "reference witness stopped");
        running = 1;
        previous = status[1];
        @(posedge clk48); #1;
        if (status[1] === previous) $fatal(1, "PLL did not resume");
        $display("[PASS] startup status, lock loss, reset and independent clocks");
        $finish;
    end
    initial begin
        #1000; $fatal(1, "timeout");
    end
endmodule
`default_nettype wire
