/*
 * N x N output-stationary systolic array matrix engine.
 *
 *   C[N][N] = A[N][K] x B[K][N],  1 <= K <= KMAX, 8-bit operands
 *
 * A rows enter from the left, B columns from the top. Row i of A and column j
 * of B are delayed ("skewed") by i and j cycles so that A[i][k] and B[k][j]
 * meet in PE(i,j) on the same clock edge (cycle t = i + j + k). Each PE keeps
 * its own accumulator, so C[i][j] is left in PE(i,j) after
 * K + 2(N-1) cycles.
 *
 * Command interface (one command per clock, cmd = 0 is NOP):
 *   1 WRITE_A   push din into A, row-major (A[0][0], A[0][1], ... A[0][K-1], A[1][0] ...)
 *   2 WRITE_B   push din into B, row-major (B[0][0], B[0][1], ... B[0][N-1], B[1][0] ...)
 *   3 SET_CFG   din = {relu, signed, shift[2:0], k_minus_1[2:0]}
 *   4 START     clear accumulators and run the array
 *   5 READ_NEXT advance the output pointer
 *   6 RESET     reset load/read pointers and the done flag
 *   7 SET_MODE  din[0] = 1: read raw 24-bit accumulators (3 bytes each, LSB first)
 *                    = 0: read requantized 8-bit results (1 byte each)
 *
 * Requantization (what an INT8 neural network layer does after its matmul):
 *   q = acc >>> shift;  if (relu && q < 0) q = 0;  saturate to int8 / uint8
 */
`default_nettype none

module systolic_core #(
    parameter N    = 2,
    parameter KMAX = 8,
    parameter AW   = 21
) (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [2:0] cmd,
    input  wire [7:0] din,
    output wire [7:0] dout,
    output wire       busy,
    output reg        done,
    output wire       sat           // current quantized output was clipped
);
    localparam KW = $clog2(KMAX);
    localparam TW = $clog2(KMAX + 2 * N);
    localparam EW = (N * N > 1) ? $clog2(N * N) : 1;
    localparam IW = (N > 1) ? $clog2(N) : 1;
    localparam integer  LAST_COL_I = N - 1;
    localparam [IW-1:0] LAST_COL = LAST_COL_I[IW-1:0];
    localparam integer  LAST_EL_I = N * N - 1;
    localparam [EW-1:0] LAST_EL = LAST_EL_I[EW-1:0];
    localparam integer  SKEW_I = 2 * (N - 1);
    localparam [TW-1:0] SKEW = SKEW_I[TW-1:0];

    localparam CMD_WRITE_A = 3'd1, CMD_WRITE_B = 3'd2, CMD_SET_CFG = 3'd3, CMD_START = 3'd4,
               CMD_READ    = 3'd5, CMD_RESET   = 3'd6, CMD_SET_MODE = 3'd7;

    // ---------------------------------------------------------------- config
    reg [KW-1:0] k_m1;               // K - 1
    reg [2:0]    shift;
    reg          signed_mode, relu, raw_mode;

    // ---------------------------------------------------------------- operand buffers
    reg [7:0] abuf [0:N*KMAX-1];     // A[i][k] at i*KMAX + k
    reg [7:0] bbuf [0:N*KMAX-1];     // B[k][j] at j*KMAX + k  (stored per column)
    reg [IW-1:0] a_row, b_col;
    reg [KW-1:0] a_col, b_row;

    // ---------------------------------------------------------------- run control
    reg          running;
    reg [TW-1:0] t;
    wire [TW-1:0] t_last = {{(TW - KW){1'b0}}, k_m1} + SKEW;
    assign busy = running;

    // ---------------------------------------------------------------- skewed feeders
    wire [7:0] a_feed [0:N-1];
    wire [7:0] b_feed [0:N-1];
    genvar gi, gj;
    generate
        for (gi = 0; gi < N; gi = gi + 1) begin : g_feed
            wire [TW:0] ka = {1'b0, t} - gi;            // k index for row gi / column gi
            wire started;
            if (gi == 0) begin : g_first
                assign started = 1'b1;
            end else begin : g_rest
                assign started = (t >= gi);
            end
            wire valid = running && started && (ka <= {{(TW + 1 - KW){1'b0}}, k_m1});
            assign a_feed[gi] = valid ? abuf[gi * KMAX + ka[KW-1:0]] : 8'd0;
            assign b_feed[gi] = valid ? bbuf[gi * KMAX + ka[KW-1:0]] : 8'd0;
        end
    endgenerate

    // ---------------------------------------------------------------- PE grid
    wire [7:0]    a_link [0:N-1][0:N];   // a_link[i][j] = A value entering PE(i,j)
    wire [7:0]    b_link [0:N][0:N-1];   // b_link[i][j] = B value entering PE(i,j)
    wire [AW-1:0] acc    [0:N*N-1];
    wire clear_acc = (cmd == CMD_START) && !running;

    generate
        for (gi = 0; gi < N; gi = gi + 1) begin : g_row
            assign a_link[gi][0] = a_feed[gi];
            assign b_link[0][gi] = b_feed[gi];
            for (gj = 0; gj < N; gj = gj + 1) begin : g_col
                pe #(.AW(AW)) u_pe (
                    .clk(clk), .clear(clear_acc || !rst_n), .en(running),
                    .signed_mode(signed_mode),
                    .a_in(a_link[gi][gj]), .b_in(b_link[gi][gj]),
                    .a_out(a_link[gi][gj+1]), .b_out(b_link[gi+1][gj]),
                    .acc(acc[gi * N + gj])
                );
            end
        end
    endgenerate

    // ---------------------------------------------------------------- readout
    reg [EW-1:0] elem;               // which C element
    reg [1:0]    byte_sel;           // which byte in raw mode

    wire signed [AW-1:0] acc_sel = acc[elem];
    wire signed [AW-1:0] shifted = acc_sel >>> shift;
    wire signed [AW-1:0] relu_v  = (relu && shifted < 0) ? {AW{1'b0}} : shifted;
    reg  [7:0] q8;
    reg        q_sat;
    always @(*) begin
        if (signed_mode) begin
            if (relu_v > 127)       begin q8 = 8'd127;  q_sat = 1'b1; end
            else if (relu_v < -128) begin q8 = 8'h80;   q_sat = 1'b1; end
            else                    begin q8 = relu_v[7:0]; q_sat = 1'b0; end
        end else begin
            if (relu_v > 255)       begin q8 = 8'd255;  q_sat = 1'b1; end
            else if (relu_v < 0)    begin q8 = 8'd0;    q_sat = 1'b1; end
            else                    begin q8 = relu_v[7:0]; q_sat = 1'b0; end
        end
    end

    wire [23:0] raw24 = {{(24-AW){acc_sel[AW-1]}}, acc_sel};
    assign dout = raw_mode ? raw24[byte_sel*8 +: 8] : q8;
    assign sat  = !raw_mode && q_sat;

    // ---------------------------------------------------------------- control
    integer n;
    always @(posedge clk) begin
        if (!rst_n) begin
            k_m1 <= 1; shift <= 0; signed_mode <= 1'b1; relu <= 1'b0; raw_mode <= 1'b0;
            a_row <= 0; a_col <= 0; b_row <= 0; b_col <= 0;
            running <= 1'b0; t <= 0; done <= 1'b0;
            elem <= 0; byte_sel <= 0;
            for (n = 0; n < N * KMAX; n = n + 1) begin
                abuf[n] <= 8'd0;
                bbuf[n] <= 8'd0;
            end
        end else if (running) begin
            if (t == t_last) begin
                running <= 1'b0;
                done    <= 1'b1;
            end
            t <= t + 1'b1;
        end else begin
            case (cmd)
                CMD_WRITE_A: begin
                    abuf[a_row * KMAX + a_col] <= din;
                    if (a_col == k_m1) begin a_col <= 0; a_row <= a_row + 1'b1; end
                    else a_col <= a_col + 1'b1;
                end
                CMD_WRITE_B: begin
                    bbuf[b_col * KMAX + b_row] <= din;
                    if (b_col == LAST_COL) begin b_col <= 0; b_row <= b_row + 1'b1; end
                    else b_col <= b_col + 1'b1;
                end
                CMD_SET_CFG: begin
                    k_m1 <= din[KW-1:0]; shift <= din[5:3]; signed_mode <= din[6]; relu <= din[7];
                end
                CMD_START: begin
                    running <= 1'b1; t <= 0; done <= 1'b0; elem <= 0; byte_sel <= 0;
                end
                CMD_READ: begin
                    if (raw_mode && byte_sel != 2'd2) byte_sel <= byte_sel + 1'b1;
                    else begin
                        byte_sel <= 0;
                        elem <= (elem == LAST_EL) ? {EW{1'b0}} : elem + 1'b1;
                    end
                end
                CMD_RESET: begin
                    a_row <= 0; a_col <= 0; b_row <= 0; b_col <= 0;
                    elem <= 0; byte_sel <= 0; done <= 1'b0;
                end
                CMD_SET_MODE: begin
                    raw_mode <= din[0]; elem <= 0; byte_sel <= 0;
                end
                default: ;
            endcase
        end
    end
endmodule
