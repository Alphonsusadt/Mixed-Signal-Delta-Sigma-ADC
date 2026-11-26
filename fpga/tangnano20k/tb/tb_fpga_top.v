// tb_fpga_top.v - self-checking testbench for fpga_top.v (Icarus Verilog).
//
// Runs two instances side by side from the same clock and S1 input:
//   dut  : board configuration (INJECT_ERR = 0)  -> must end with PASS on, FAIL off
//   mut  : INJECT_ERR = 1 (one golden LSB flipped) -> must end with FAIL on, PASS off
// Besides the LEDs, the testbench compares every FIR output of dut against data/golden.mem
// by itself (independent of the checker inside the design) and counts the outputs.
// Then S1 is pressed and released and the run must repeat with the same result.
// Prints TB PASS / TB FAIL. Status: SIMULATED_NOT_FINAL_PASS.
`timescale 1ns/1ps
module tb_fpga_top;
    localparam NOUT = 51, W_OUT = 21;
    reg clk = 0, s1 = 0;
    always #18.518 clk = ~clk;   // 27 MHz

    wire [5:0] led_dut, led_mut;
    fpga_top #(.HB_W(8))                 dut (.sys_clk(clk), .sys_rst(s1), .led(led_dut));
    fpga_top #(.HB_W(8), .INJECT_ERR(1)) mut (.sys_clk(clk), .sys_rst(s1), .led(led_mut));

    wire [5:0] on_d = ~led_dut, on_m = ~led_mut;   // 1 = LED on
    reg [W_OUT-1:0] gold [0:NOUT-1];
    integer n, errs, total_errs, run;
    initial $readmemh("data/golden.mem", gold);

    always @(posedge clk) begin
        if (dut.fir_v) begin
            if (n < NOUT) begin
                if (dut.fir_d !== gold[n]) begin
                    errs = errs + 1;
                    $display("  mismatch at output %0d: rtl %0d golden %0d", n, $signed(dut.fir_d), $signed(gold[n]));
                end
            end
            n = n + 1;
        end
    end

    task check_run;
        begin
            n = 0; errs = 0;
            wait (on_d[2] && on_m[2]);           // both done
            repeat (20) @(posedge clk);
            $display("run %0d: outputs %0d (expect %0d), tb mismatches %0d, dut LEDs pass=%b fail=%b ovr=%b, mut LEDs pass=%b fail=%b",
                     run, n, NOUT, errs, on_d[3], on_d[4], on_d[5], on_m[3], on_m[4]);
            if (n != NOUT || errs != 0 || !on_d[3] || on_d[4] || on_d[5] || on_m[3] || !on_m[4])
                total_errs = total_errs + 1;
        end
    endtask

    initial begin
        total_errs = 0;
        run = 1; check_run;
        // press and release S1: the replay must start again and give the same result
        @(posedge clk); s1 = 1;
        repeat (50) @(posedge clk);
        if (on_d[2] || on_d[3]) begin
            $display("S1 held: done/pass not cleared"); total_errs = total_errs + 1;
        end
        s1 = 0;
        run = 2; check_run;
        if (total_errs == 0) $display("TB PASS");
        else $display("TB FAIL (%0d failing checks)", total_errs);
        $finish;
    end

    initial begin
        #20_000_000;
        $display("TB FAIL (timeout)");
        $finish;
    end
endmodule
