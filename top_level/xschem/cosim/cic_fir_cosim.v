// cic_fir_cosim.v - Blocks 7 and 8 (unchanged RTL) as one digital element for ngspice d_cosim.
//
// clk : bit clock, one rising edge per modulator bit (the testbench samples q at the same
//       instant as the SNDR analysis, 80 ns + k * 250 ns)
// rst : synchronous, active high
// din : modulator bit, 1 -> +1, 0 -> -1
// Outputs hold their value between updates (registered in cic3 / fir_comp).
// Built into cic_fir.so by build_cosim.sh; port order for d_cosim = declaration order below.
module cic_fir_cosim (
    input  wire        clk,
    input  wire        rst,
    input  wire        din,
    output wire        cic_v,
    output wire [19:0] cic,
    output wire        fir_v,
    output wire [20:0] fir,
    output wire        ovr
);
    cic3 #(.W(20), .R(80)) u_cic (
        .clk(clk), .rst(rst), .din_valid(1'b1), .din(din),
        .dout_valid(cic_v), .dout(cic));

    fir_comp #(.W_IN(20), .W_OUT(21)) u_fir (
        .clk(clk), .rst(rst), .din_valid(cic_v), .din(cic),
        .dout_valid(fir_v), .dout(fir), .overrun(ovr));
endmodule
