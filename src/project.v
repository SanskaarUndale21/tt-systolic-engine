/*
 * Tiny Tapeout wrapper: 2x2 INT8 systolic array matrix engine.
 *
 *   ui_in[7:0]   data byte (operands, config)
 *   uio_in[2:0]  command (see systolic_core.v)
 *   uo_out[7:0]  result byte at the read pointer
 *   uio_out[3]   busy
 *   uio_out[4]   done
 *   uio_out[5]   saturated (current quantized result was clipped)
 */
`default_nettype none

/* verilator lint_off DECLFILENAME */
module tt_um_systolic_engine (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    wire busy, done, sat;

    systolic_core #(.N(2), .KMAX(8), .AW(21)) core (
        .clk(clk), .rst_n(rst_n),
        .cmd(uio_in[2:0]), .din(ui_in),
        .dout(uo_out), .busy(busy), .done(done), .sat(sat)
    );

    assign uio_out = {2'b00, sat, done, busy, 3'b000};
    assign uio_oe  = 8'b0011_1000;

    wire _unused = &{ena, uio_in[7:3], 1'b0};
endmodule
