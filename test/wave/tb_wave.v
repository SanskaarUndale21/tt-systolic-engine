// Directed testbench used only to capture a clean waveform of one matrix multiply:
//   A = [[1 2 3]; [4 5 6]],  B = [[7 8]; [9 10]; [11 12]]  ->  C = [[58 64]; [139 154]]
`timescale 1ns / 1ps
`default_nettype none
module tb_wave;
    reg clk = 0, rst_n = 0;
    reg [7:0] ui_in = 0, uio_in = 0;
    wire [7:0] uo_out, uio_out, uio_oe;
    always #10 clk = ~clk;                       // 50 MHz

    tt_um_systolic_engine dut (.ui_in(ui_in), .uo_out(uo_out), .uio_in(uio_in),
        .uio_out(uio_out), .uio_oe(uio_oe), .ena(1'b1), .clk(clk), .rst_n(rst_n));

    // internal signals made visible for the waveform
    wire [3:0]  t       = dut.core.t;
    wire        busy    = uio_out[3];
    wire        done    = uio_out[4];
    wire [2:0]  cmd     = uio_in[2:0];
    wire [7:0]  a_row0  = dut.core.a_link[0][0];
    wire [7:0]  a_row1  = dut.core.a_link[1][0];
    wire [7:0]  b_col0  = dut.core.b_link[0][0];
    wire [7:0]  b_col1  = dut.core.b_link[0][1];
    wire [20:0] c00 = dut.core.acc[0];
    wire [20:0] c01 = dut.core.acc[1];
    wire [20:0] c10 = dut.core.acc[2];
    wire [20:0] c11 = dut.core.acc[3];

    task cmd_(input [2:0] c, input [7:0] d);
        begin
            @(negedge clk); uio_in = {5'b0, c}; ui_in = d;
            @(negedge clk); uio_in = 0; ui_in = 0;
        end
    endtask

    integer i;
    initial begin
        $dumpfile("wave.vcd");
        $dumpvars(0, tb_wave.clk, tb_wave.cmd, tb_wave.ui_in, tb_wave.busy, tb_wave.done, tb_wave.t,
                  tb_wave.a_row0, tb_wave.a_row1, tb_wave.b_col0, tb_wave.b_col1,
                  tb_wave.c00, tb_wave.c01, tb_wave.c10, tb_wave.c11, tb_wave.uo_out);
        repeat (3) @(negedge clk);
        rst_n = 1;
        cmd_(3, 8'h02);                           // unsigned, K = 3
        cmd_(6, 0);
        for (i = 1; i <= 6; i = i + 1) cmd_(1, i);            // A
        for (i = 7; i <= 12; i = i + 1) cmd_(2, i);           // B
        cmd_(4, 0);                                           // START
        wait (done);
        @(negedge clk);
        cmd_(7, 0);                                           // quantized readout
        for (i = 0; i < 4; i = i + 1) begin
            $display("C[%0d] = %0d", i, uo_out);
            cmd_(5, 0);
        end
        repeat (2) @(negedge clk);
        $finish;
    end
endmodule
