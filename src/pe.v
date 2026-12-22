/*
 * Processing element (PE) of the systolic array.
 *
 * Every clock while `en` is high:
 *   acc   <= acc + a_in * b_in      (multiply-accumulate)
 *   a_out <= a_in                   (pass A to the PE on the right)
 *   b_out <= b_in                   (pass B to the PE below)
 *
 * Operands are 8 bit, interpreted as signed or unsigned depending on
 * `signed_mode`. They are extended to 9-bit signed values so a single signed
 * multiplier handles both cases (-128..127 or 0..255).
 */
`default_nettype none

module pe #(
    parameter AW = 21                 // accumulator width
) (
    input  wire          clk,
    input  wire          clear,       // synchronous clear of acc and pipeline
    input  wire          en,          // accumulate this cycle
    input  wire          signed_mode,
    input  wire [7:0]    a_in,
    input  wire [7:0]    b_in,
    output reg  [7:0]    a_out,
    output reg  [7:0]    b_out,
    output reg  [AW-1:0] acc
);
    wire signed [8:0]  a_ext = {signed_mode & a_in[7], a_in};
    wire signed [8:0]  b_ext = {signed_mode & b_in[7], b_in};
    wire signed [17:0] prod  = a_ext * b_ext;

    always @(posedge clk) begin
        if (clear) begin
            acc   <= {AW{1'b0}};
            a_out <= 8'd0;
            b_out <= 8'd0;
        end else if (en) begin
            acc   <= acc + {{(AW-18){prod[17]}}, prod};
            a_out <= a_in;
            b_out <= b_in;
        end
    end
endmodule
