`timescale 1ns/1ps
`default_nettype none
module tb;
    reg clk = 0;
    always #20 clk = ~clk;
    wire [5:0] pins;
    reader dut(.clk(clk), .pins(pins));
    integer n = 0;
    integer fd;
    initial begin
        fd = $fopen("sim.bin","wb");
        #520000000;
        if (dut.phase !== 7 || n != 786496 || pins[5] !== 0)
            $fatal(1,"incomplete scan");
        $fclose(fd);
        $finish;
    end
    always @(posedge pins[5]) begin
        if (^pins[4:0] === 1'bx) $fatal(1,"unknown data");
        $fwrite(fd,"%c", {3'b000,pins[4:0]});
        n = n + 1;
    end
endmodule
`default_nettype wire
