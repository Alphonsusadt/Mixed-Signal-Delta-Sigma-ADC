// fpga_top.v - FPGA stage-1 demo on the Tang Nano 20K (GW2AR-18).
//
// ROM (transistor-level SPICE bitstream, run f6, 4096 bits) -> cic3 (Block 7, R = 80)
// -> fir_comp (Block 8, 21 taps) -> compare every output with the golden data of the
// bit-exact models -> LEDs. The analog modulator is NOT in the FPGA: its recorded
// bitstream is replayed. Vectors: python/make_vectors.py.
//
// After power-up or after S1 is released, the 4096 bits are replayed once (one bit every
// BIT_DIV clocks, 27 MHz / 7 = 3.86 Mbit/s, about 1 ms), then the result is held.
//
// LEDs (index = led[i], pin 15 + i, active low on the board, here 1 = on):
//   led[0] heartbeat, about 1.6 Hz (clock alive)
//   led[1] replay running
//   led[2] done (all NOUT outputs received)
//   led[3] PASS: done, NOUT outputs, all equal to golden, no FIR overrun
//   led[4] FAIL: any mismatch, wrong output count or FIR overrun
//   led[5] FIR overrun (sticky)
//
// INJECT_ERR = 1 flips the LSB of golden word 10 inside the comparator, to prove that the
// checker can fail (used by the testbench; never set in the board build).
module fpga_top #(
    parameter NBITS      = 4096,
    parameter NOUT       = 51,
    parameter BIT_DIV    = 7,
    parameter W_CIC      = 20,
    parameter W_OUT      = 21,
    parameter HB_W       = 24,
    parameter INJECT_ERR = 0,
    parameter BS_FILE    = "data/bitstream.mem",
    parameter GOLD_FILE  = "data/golden.mem"
)(
    input  wire       sys_clk,   // 27 MHz, pin 4
    input  wire       sys_rst,   // S1, pin 88, active high (pull-down on the board)
    output wire [5:0] led        // pins 15-20, active low
);
    // ---- reset: power-on counter + synchronized S1 -------------------------------------
    reg [7:0] por = 8'd0;
    reg [1:0] rs  = 2'b00;
    always @(posedge sys_clk) begin
        if (por != 8'hFF) por <= por + 1'b1;
        rs <= {rs[0], sys_rst};
    end
    wire rst = (por != 8'hFF) | rs[1];

    // ---- ROMs --------------------------------------------------------------------------
    reg              rom  [0:NBITS-1];
    reg [W_OUT-1:0]  gold [0:NOUT-1];
    initial begin
        $readmemb(BS_FILE, rom);
        $readmemh(GOLD_FILE, gold);
    end

    // ---- bit replay ----------------------------------------------------------------------
    localparam AW = $clog2(NBITS + 1);
    localparam DW = $clog2(BIT_DIV);
    reg [DW-1:0] div;
    reg [AW-1:0] addr;
    reg          running, bit_valid, bit_val;
    always @(posedge sys_clk) begin
        bit_valid <= 1'b0;
        if (rst) begin
            div <= 0; addr <= 0; running <= 1'b1; bit_val <= 1'b0;
        end else if (running) begin
            if (div == BIT_DIV - 1) begin
                div       <= 0;
                bit_val   <= rom[addr];
                bit_valid <= 1'b1;
                if (addr == NBITS - 1) running <= 1'b0;
                addr <= addr + 1'b1;
            end else begin
                div <= div + 1'b1;
            end
        end
    end

    // ---- decimation chain (Blocks 7 and 8, unchanged) ----------------------------------
    wire                     cic_v;
    wire signed [W_CIC-1:0]  cic_d;
    wire                     fir_v;
    wire signed [W_OUT-1:0]  fir_d;
    wire                     overrun;

    cic3 #(.W(W_CIC), .R(80)) u_cic (
        .clk(sys_clk), .rst(rst), .din_valid(bit_valid), .din(bit_val),
        .dout_valid(cic_v), .dout(cic_d));

    fir_comp #(.W_IN(W_CIC), .W_OUT(W_OUT)) u_fir (
        .clk(sys_clk), .rst(rst), .din_valid(cic_v), .din(cic_d),
        .dout_valid(fir_v), .dout(fir_d), .overrun(overrun));

    // ---- checker -------------------------------------------------------------------------
    localparam IW = $clog2(NOUT + 2);
    reg [IW-1:0] nout;
    reg          mismatch, extra;
    wire [W_OUT-1:0] expect_w = gold[nout[$clog2(NOUT)-1:0]] ^
                                ((INJECT_ERR != 0 && nout == 10) ? {{(W_OUT-1){1'b0}}, 1'b1} : {W_OUT{1'b0}});
    always @(posedge sys_clk) begin
        if (rst) begin
            nout <= 0; mismatch <= 1'b0; extra <= 1'b0;
        end else if (fir_v) begin
            if (nout < NOUT) begin
                // !== : an X/Z output counts as a mismatch in simulation (same as != in hardware)
                if (fir_d !== expect_w) mismatch <= 1'b1;
                nout <= nout + 1'b1;
            end else begin
                extra <= 1'b1;
            end
        end
    end

    // done once the replay has ended and the FIR has had time to deliver the last output
    reg [9:0] tail;
    reg       done;
    always @(posedge sys_clk) begin
        if (rst) begin
            tail <= 0; done <= 1'b0;
        end else if (!running && !done) begin
            if (tail == 10'd1000) done <= 1'b1;
            else tail <= tail + 1'b1;
        end
    end
    wire pass = done & (nout == NOUT) & ~mismatch & ~extra & ~overrun;
    wire fail = (done & ~pass) | mismatch | extra | overrun;

    // ---- LEDs ----------------------------------------------------------------------------
    reg [HB_W-1:0] hb = 0;
    always @(posedge sys_clk) hb <= hb + 1'b1;
    wire [5:0] on = {overrun, fail, pass, done, running, hb[HB_W-1]};
    assign led = ~on;
endmodule
