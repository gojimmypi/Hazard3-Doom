`timescale 1ns/1ps
module tb_ulx5m_dfu_entry_window;
    reg clk = 0, rst = 1, mode_valid = 0, btn2_selected = 0, claim = 0;
    wire dfu_selected, claimed;
    always #5 clk = ~clk;
    ulx5m_dfu_entry_window #(.WINDOW_BITS(4)) dut (.*);

    task tick;
        begin @(posedge clk); #1; end
    endtask
    task reset_window;
        begin
            rst = 1; mode_valid = 0; btn2_selected = 0; claim = 0;
            tick(); rst = 0; tick();
            if (dfu_selected || claimed) $fatal(1, "DFU before selection");
        end
    endtask
    initial begin
        reset_window();
        mode_valid = 1;
        repeat (15) begin
            tick();
            if (!dfu_selected || claimed) $fatal(1, "premature autoboot or claim");
        end
        tick();
        if (dfu_selected || claimed) $fatal(1, "unclaimed window did not expire");
        claim = 1; tick();
        if (dfu_selected || claimed) $fatal(1, "late claim cancelled committed boot");
        reset_window();
        mode_valid = 1; repeat (15) tick();
        claim = 1; tick(); claim = 0;
        repeat (30) tick();
        if (!dfu_selected || !claimed) $fatal(1, "last-cycle claim lost");
        reset_window();
        btn2_selected = 1; mode_valid = 1; tick();
        repeat (30) tick();
        if (!dfu_selected || !claimed) $fatal(1, "BTN2 recovery lost");
        $display("[PASS] DFU window timeout, late-claim rejection, claim priority and BTN2 recovery");
        $finish;
    end
endmodule
