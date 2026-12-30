`timescale 1ns/1ps
`default_nettype none
module tb;
    reg clk = 0;
    always #20 clk = ~clk;
    wire [5:0] pins;
    reader dut(.clk(clk), .pins(pins));
    integer n = 0;
    integer idx, addr, bank, expected;
    always @(posedge pins[5]) begin
        if (n < 32) expected = n;
        else if (n >= 786464) expected = 786495-n;
        else begin
            idx = (n-32) % 262144;
            addr = idx / 64;
            bank = idx % 64;
            expected = (addr ^ (addr >> 5) ^ ((addr >> 10) << 3) ^ 5 ^ bank) & 31;
            if (bank >= 32 && (addr & 1)) expected = expected ^ 31;
        end
        if (pins[4:0] !== expected[4:0]) $fatal(1,"sample %0d expected %0d got %0d",n,expected,pins[4:0]);
        n = n+1;
    end
    initial begin
        wait(dut.phase == 7);
        if (n != 786496) $fatal(1,"count %0d",n);
        $display("PASS: %0d samples",n);
        $finish;
    end
    initial begin
        #600000000; $fatal(1,"timeout");
    end
endmodule
`default_nettype wire
