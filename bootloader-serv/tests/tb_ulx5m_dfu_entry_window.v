`timescale 1ns/1ps
module tb_ulx5m_dfu_entry_window;
    reg clk = 0, rst = 1, config_reset = 1, mode_valid = 0, btn2_selected = 0, claim = 0;
    wire dfu_selected, claimed;
    always #5 clk = ~clk;
    ulx5m_dfu_entry_window #(.WINDOW_BITS(4)) dut (.*);

    task tick;
        begin @(posedge clk); #1; end
    endtask
    task reset_window;
        begin
            config_reset = 1; rst = 1; mode_valid = 0; btn2_selected = 0; claim = 0;
            tick(); config_reset = 0; rst = 0; tick();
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
        // Reproduce loss of firmware/PLL reset state after a successful claim.
        rst = 1; mode_valid = 0; tick(); rst = 0; tick();
        mode_valid = 1;
        repeat (40) begin
            tick();
            if (!dfu_selected || claimed) $fatal(1, "boot inhibit lost or stale claim restored");
        end
        claim = 1; tick(); claim = 0;
        if (!dfu_selected || !claimed) $fatal(1, "fresh claim rejected after reset");
        // A genuine new configuration starts a fresh unclaimed countdown.
        reset_window(); mode_valid = 1; repeat (16) tick();
        if (dfu_selected || claimed) $fatal(1, "configuration did not clear boot inhibit");
        reset_window();
        btn2_selected = 1; mode_valid = 1; tick();
        repeat (30) tick();
        if (!dfu_selected || !claimed) $fatal(1, "BTN2 recovery lost");
        rst = 1; mode_valid = 0; btn2_selected = 0; tick();
        rst = 0; tick(); mode_valid = 1; repeat (40) tick();
        if (!dfu_selected || claimed) $fatal(1, "BTN2 boot inhibit lost or stale claim restored");
        $display("[PASS] DFU timeout, late-claim rejection, claim priority, reset retention, fresh claim and BTN2 recovery");
        $finish;
    end
endmodule
