`timescale 1ns/1ps
`default_nettype none

// pi-loop filter, turns PFD's 1 bit EARLY input to a 7-bit DAC code (dac7)
// clamped to 0..127.
// nudge_up / nudge_dn (from freq_acq) on top of the normal PI update, to pull in large frequency errors.
//
// ONE_SIDED_KP = 1: proportional kick only when late (early -> integrator + 0, late -> integrator + Kp),
// so the locked code zigzags over Kp codes instead of 2 x Kp. Equivalent to a half-size symmetric kick
// plus a +Kp/2 offset, which the integrator absorbs by settling Kp/2 codes lower.
// ONE_SIDED_KP = 0: symmetric kick (early -> integrator - Kp, late -> integrator + Kp).
//
// The DAC takes whole codes only. The fraction that is dropped in one cycle is kept in sd and
// added back in the next cycle, so the average code equals integrator + Kp to 1/32 code.
module pi_filter #(
    parameter ONE_SIDED_KP = 1
) (
    input  wire clk,   // 10 MHz reference
    input  wire rst_n, // active-low reset
    input  wire early, // straight from the PFD flip-flop: 1 = VCO too fast, 0 = too slow
    input  wire [1:0] kp_sel, // ui_in[5:4]: Kp = 1/2, 1, 2, 4 codes (1 code = ~15.5 mV)
    input  wire [1:0] ki_sel, // ui_in[7:6]: Ki = 1/32, 1/16, 1/8, 1/4 code
    input  wire nudge_up,     // from freq_acq: integrator + 2 codes this cycle
    input  wire nudge_dn,     // from freq_acq: integrator - 2 codes this cycle
    output reg  [6:0] code,   // output 7 bit digital to DAC, unsigned, bit 6 = MSB
    output wire [6:0] integ   // integrator top 7 bits, for lock detector / testbenches
);

    // Integrator: 12 bits = 7 whole-code bits + 5 fraction bits.
    // Same accumulator as the 6-bit version; the code is read one bit lower (acc[11:5]),
    // so each accumulator LSB is the same voltage as before. Constants are in accumulator units.
    localparam [11:0] MID  = 12'd2048;   // code 64 (mid-scale)
    localparam [11:0] IMAX = 12'd4095;
    localparam [11:0] NUDGE = 12'd64;    // two codes (= one old 6-bit code, same MHz)

    reg  [11:0] acc; // integrator register
    reg  [11:0] acc_pi;   // integrator after the normal PI step
    reg  [11:0] acc_next; // integrator value for next cycle (PI step + nudge)
    reg  [12:0] pi_sum;   // integrator + Kp, in 1/32 code. 13 bits: 4095 + 128 does not fit in 12
    reg  [6:0]  code_next; // output code for next cycle
    reg  [5:0]  sd;       // part of pi_sum that the DAC has not received yet, in 1/32 code (0..38)
    reg  [15:0] lfsr;     // random-bit generator for the dither (must never be 0)

    wire [11:0] ki_step = 12'd1 << ki_sel; // 1, 2, 4, 8 thirty-seconds of a code
    wire [12:0] kp_frac = 13'd16 << kp_sel; // 16, 32, 64, 128 thirty-seconds = 1/2, 1, 2, 4 codes

     // Integral path: step down if early, up if late, stop at the ends
    always @(*) begin
        if (early)
            acc_pi = (acc >= ki_step) ? acc - ki_step : 12'd0;
        else
            acc_pi = (acc <= IMAX - ki_step) ? acc + ki_step : IMAX;
    end

    // Frequency-acquisition nudge: one old code (two new codes), also clamped at the ends
    always @(*) begin
        if (nudge_up && !nudge_dn)
            acc_next = (acc_pi <= IMAX - NUDGE) ? acc_pi + NUDGE : IMAX;
        else if (nudge_dn && !nudge_up)
            acc_next = (acc_pi >= NUDGE) ? acc_pi - NUDGE : 12'd0;
        else
            acc_next = acc_pi;
    end

    // Proportional path, in 1/32 code
    always @(*) begin
        if (!early) //late
            pi_sum = {1'b0, acc_next} + kp_frac;
        else if (ONE_SIDED_KP != 0) //early AND one sided
            pi_sum = {1'b0, acc_next};
        else //early AND symmetric
            // Symmetric kick: stop at 0
            pi_sum = ({1'b0, acc_next} >= kp_frac) ? {1'b0, acc_next} - kp_frac : 13'd0;
    end


    wire [12:0] tot  = pi_sum + {7'd0, sd};                           // current true total, pre-dither
    wire [2:0]  dith = (tot < {10'd0, lfsr[2:0]}) ? 3'd0 : lfsr[2:0]; // 0..7 random dither values
    wire [12:0] totd = tot - {10'd0, dith};                           // subtract the dither value from the current total to get total after dither
    wire [5:0]  sd_next = {1'b0, totd[4:0]} + {3'd0, dith};           // add back what was lost on dither last cycle to current cycle, as well as dropped bits

    always @(*) begin
        //totd[12:5]: we only rounda t the last step
        code_next = (totd[12:5] > 8'd127) ? 7'd127 : totd[11:5];
    end

    // 16-bit LFSR with taps 16, 14, 13, 11 (maximum length), three shifts per cycle,
    // so lfsr[2:0] holds three new bits in each cycle
    wire [15:0] lfsr_next = {lfsr[2] ^ lfsr[4] ^ lfsr[5] ^ lfsr[7],
                             lfsr[1] ^ lfsr[3] ^ lfsr[4] ^ lfsr[6],
                             lfsr[0] ^ lfsr[2] ^ lfsr[3] ^ lfsr[5],
                             lfsr[15:3]};

    // Registers: update once per reference cycle, on the FALLING edge.
    // The PFD samples on the rising edge, so early has had half a cycle to settle,
    // and the new code reaches the DAC half a cycle after the sample, not one cycle after.
    always @(negedge clk or negedge rst_n) begin
        if (!rst_n) begin
            acc  <= MID;
            code <= 7'd64;
            sd   <= 6'd0;
            lfsr <= 16'hACE4;
        end else begin
            acc  <= acc_next;
            code <= code_next;
            sd   <= sd_next;
            lfsr <= lfsr_next;
        end
    end

    assign integ = acc[11:5];

endmodule

`default_nettype wire
