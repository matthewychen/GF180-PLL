`timescale 1ns/1ps
`default_nettype none

// Testbench for pi_filter (7-bit code, 12-bit accumulator, keep-and-add output stage with dither).
// Two DUTs share the inputs: dut_os has the one-sided kick (ONE_SIDED_KP = 1, the default),
// dut_sym the symmetric +/-Kp kick. Both have the same integrator; only the early-cycle code differs.
// Inputs change on rising clock edges; outputs are checked on the
// next rising edge, after the filter has updated on the falling edge.
//
// The code is not one fixed value per cycle any more. The output stage keeps the fraction it drops
// and adds it back in the next cycle, and it subtracts a random number 0..7 before the drop.
// So the testbench keeps its own copy of the integrator and of pi_sum = integrator + Kp kick
// (both in 1/32 code) and checks three things every cycle:
//   1. integ equals the integrator copy exactly
//   2. the code is between (pi_sum - 7) / 32 and (pi_sum + 38) / 32, both rounded down
//   3. sum of pi_sum minus 32 * sum of code stays between 0 and 38: no fraction of a code is lost
module tb_pi_filter;

    reg        clk    = 1'b0;
    reg        rst_n  = 1'b0;
    reg        early  = 1'b0;
    reg  [1:0] kp_sel = 2'd0;
    reg  [1:0] ki_sel = 2'd0;
    reg        nudge_up = 1'b0;
    reg        nudge_dn = 1'b0;
    wire [6:0] code, code_sym;
    wire [6:0] integ, integ_sym;

    pi_filter #(.ONE_SIDED_KP(1)) dut_os (
        .clk   (clk),
        .rst_n (rst_n),
        .early (early),
        .kp_sel(kp_sel),
        .ki_sel(ki_sel),
        .nudge_up(nudge_up),
        .nudge_dn(nudge_dn),
        .code  (code),
        .integ (integ)
    );

    pi_filter #(.ONE_SIDED_KP(0)) dut_sym (
        .clk   (clk),
        .rst_n (rst_n),
        .early (early),
        .kp_sel(kp_sel),
        .ki_sel(ki_sel),
        .nudge_up(nudge_up),
        .nudge_dn(nudge_dn),
        .code  (code_sym),
        .integ (integ_sym)
    );

    // 10 MHz reference: 100 ns period
    always #50 clk = ~clk;

    integer   errors = 0;
    integer   i, k;

    // Testbench copy of the filter, in 1/32 code
    integer   acc_ref;            // integrator, 0..4095
    integer   pi_sum_os, pi_sum_sym;        // integrator + Kp kick
    integer   owed_os, owed_sym;  // sum of pi_sum - 32 * sum of code since reset
    reg       track;              // 0 after the output hit the 127 clamp: check 3 is off until the next reset
    integer   sum_os, sum_sym;    // sum of codes, for the average checks

    // Hold reset for 2 cycles, release on a rising edge
    task do_reset;
        begin
            @(posedge clk) rst_n = 1'b0;
            @(posedge clk);
            @(posedge clk) rst_n = 1'b1;
            acc_ref  = 2048;
            owed_os  = 0;
            owed_sym = 0;
            track    = 1'b1;
            sum_os   = 0;
            sum_sym  = 0;
        end
    endtask

    // Checks 2 and 3 for one DUT
    task check_code(input [6:0] c, input integer pi_sum, inout integer owed, input [8*9-1:0] name);
        integer lo, hi;
        begin
            lo = (pi_sum < 7) ? 0 : (pi_sum - 7) / 32;
            hi = (pi_sum + 38) / 32;
            if (lo > 127) lo = 127;
            if (hi > 127) hi = 127;
            if (c < lo || c > hi) begin
                $display("FAIL at %0t ns: %0s code = %0d, expected %0d..%0d (pi_sum = %0d)", $time / 1000, name, c, lo, hi, pi_sum);
                errors = errors + 1;
            end
            owed = owed + pi_sum - 32 * c;
            if (track && (owed < 0 || owed > 38)) begin
                $display("FAIL at %0t ns: %0s sum of pi_sum - 32 * sum of code = %0d, expected 0..38", $time / 1000, name, owed);
                errors = errors + 1;
            end
        end
    endtask

    // One reference cycle with the present inputs, then all checks
    task cycle;
        integer ki, kp;
        begin
            ki = 1 << ki_sel;
            kp = 16 << kp_sel;
            // integral step, then nudge, both clamped at the ends
            if (early) acc_ref = (acc_ref >= ki) ? acc_ref - ki : 0;
            else       acc_ref = (acc_ref <= 4095 - ki) ? acc_ref + ki : 4095;
            if (nudge_up && !nudge_dn)      acc_ref = (acc_ref <= 4095 - 64) ? acc_ref + 64 : 4095;
            else if (nudge_dn && !nudge_up) acc_ref = (acc_ref >= 64) ? acc_ref - 64 : 0;
            // proportional kick
            pi_sum_os  = early ? acc_ref : acc_ref + kp;
            pi_sum_sym = early ? ((acc_ref >= kp) ? acc_ref - kp : 0) : acc_ref + kp;
            if (pi_sum_os + 38 >= 4096) track = 1'b0;

            @(posedge clk);
            if (integ !== acc_ref[11:5] || integ_sym !== acc_ref[11:5]) begin
                $display("FAIL at %0t ns: integrator %0d / %0d, expected %0d", $time / 1000, integ, integ_sym, acc_ref[11:5]);
                errors = errors + 1;
            end
            check_code(code,     pi_sum_os,  owed_os,  "one-sided");
            check_code(code_sym, pi_sum_sym, owed_sym, "symmetric");
            sum_os  = sum_os  + code;
            sum_sym = sum_sym + code_sym;
        end
    endtask

    // want_os: one-sided DUT, want_sym: symmetric DUT
    task expect_code(input [6:0] want_os, input [6:0] want_sym);
        begin
            if (code !== want_os) begin
                $display("FAIL at %0t ns: one-sided code = %0d, expected %0d", $time / 1000, code, want_os);
                errors = errors + 1;
            end
            if (code_sym !== want_sym) begin
                $display("FAIL at %0t ns: symmetric code = %0d, expected %0d", $time / 1000, code_sym, want_sym);
                errors = errors + 1;
            end
        end
    endtask

    task expect_integ(input [6:0] want, input [8*40-1:0] what);
        begin
            if (integ !== want || integ_sym !== want) begin
                $display("FAIL: %0s: integrator %0d / %0d, expected %0d", what, integ, integ_sym, want);
                errors = errors + 1;
            end
        end
    endtask

    // Sum of the codes over the cycles since reset: lo..hi allowed
    task expect_sum(input integer got, input integer lo, input integer hi, input [8*40-1:0] what);
        begin
            if (got < lo || got > hi) begin
                $display("FAIL: %0s: sum of codes = %0d, expected %0d..%0d", what, got, lo, hi);
                errors = errors + 1;
            end
        end
    endtask

    initial begin
        $dumpfile("dump.vcd");
        $dumpvars(0, tb_pi_filter);

        // Test 1: reset loads mid-code (accumulator 2048 = code 64, same voltage as 6-bit code 32)
        do_reset;
        expect_code(7'd64, 7'd64);
        expect_integ(7'd64, "reset");

        // Test 2: alternating decisions, like a locked loop, for each Kp setting. 256 cycles.
        // The accumulator bounces 2049 / 2048, so the integrator is 64 + 0.5/32 code on average.
        // One-sided: the average code is that plus Kp/2. Kp = 1/2, 1, 2, 4 codes -> + 1/4, 1/2, 1, 2 codes.
        //   Sum of 256 codes = 256 * 64 + 4 + 64 * (1, 2, 4, 8) = 16388 + (64 << i).
        // Symmetric: the average code is the integrator. Sum = 16388.
        // The sum may be 1 below these numbers: one code can still be owed at the end.
        for (i = 0; i < 4; i = i + 1) begin
            kp_sel = i;
            ki_sel = 2'd0;
            do_reset;
            for (k = 0; k < 256; k = k + 1) begin
                early = k[0];
                cycle;
            end
            expect_sum(sum_os,  16388 + (64 << i) - 1, 16388 + (64 << i), "one-sided average");
            expect_sum(sum_sym, 16388 - 1,             16388,             "symmetric average");
        end

        // Test 3: always late, fastest Ki. Code must rise to 127 and never wrap to 0.
        // (A wrap fails check 2 in cycle.)
        kp_sel = 2'd0;
        ki_sel = 2'd3;
        early  = 1'b0;
        do_reset;
        for (i = 0; i < 600; i = i + 1) cycle;
        expect_code(7'd127, 7'd127);
        expect_integ(7'd127, "saturate high");

        // Test 4: always early from the top. Code must fall to 0 and never wrap to 127.
        early = 1'b1;
        for (i = 0; i < 1200; i = i + 1) cycle;
        expect_code(7'd0, 7'd0);
        expect_integ(7'd0, "saturate low");

        // Test 5: frequency-acquisition nudges move the accumulator by 64 LSB
        // (two 7-bit codes = one old 6-bit code) on top of the normal PI step. Ki = 1/32 code.
        kp_sel = 2'd0;
        ki_sel = 2'd0;

        // late + nudge_up: accumulator 2048 + 1 + 64 = 2113 -> 66
        early = 1'b0;
        do_reset;
        nudge_up = 1'b1;
        cycle;
        nudge_up = 1'b0;
        expect_integ(7'd66, "nudge_up");

        // early + nudge_dn: accumulator 2048 - 1 - 64 = 1983 -> 61
        early = 1'b1;
        do_reset;
        nudge_dn = 1'b1;
        cycle;
        nudge_dn = 1'b0;
        expect_integ(7'd61, "nudge_dn");

        // both at once: ignored, normal PI step only (2048 + 1 -> 64)
        early = 1'b0;
        do_reset;
        nudge_up = 1'b1;
        nudge_dn = 1'b1;
        cycle;
        nudge_up = 1'b0;
        nudge_dn = 1'b0;
        expect_integ(7'd64, "both nudges");

        // nudge_up at the top must clamp, not wrap
        ki_sel = 2'd3;
        early  = 1'b0;
        do_reset;
        for (i = 0; i < 600; i = i + 1) cycle;
        nudge_up = 1'b1;
        cycle;
        nudge_up = 1'b0;
        expect_integ(7'd127, "nudge_up at the top");

        // nudge_dn at the bottom must clamp, not wrap
        early = 1'b1;
        for (i = 0; i < 1200; i = i + 1) cycle;
        nudge_dn = 1'b1;
        cycle;
        nudge_dn = 1'b0;
        expect_integ(7'd0, "nudge_dn at the bottom");

        // Test 6: random decisions and settings, 20000 cycles, away from the clamps.
        // Checks 1 to 3 run in every cycle.
        do_reset;
        for (i = 0; i < 20000; i = i + 1) begin
            k = $random;
            early = k[0];
            if (k[15:8] == 8'd1) kp_sel = k[2:1];
            if (k[15:8] == 8'd2) ki_sel = k[4:3];
            nudge_up = (k[31:24] == 8'd3) && (acc_ref < 2048);
            nudge_dn = (k[31:24] == 8'd4) && (acc_ref > 2048);
            cycle;
        end
        nudge_up = 1'b0;
        nudge_dn = 1'b0;
        if (!track) begin
            $display("FAIL: random test reached the 127 clamp, so check 3 was off");
            errors = errors + 1;
        end

        if (errors == 0) begin
            $display("All checks passed (one-sided and symmetric kick): reset, Kp steps, saturation, nudges, no lost fraction");
            $display("PASS");
        end else
            $display("FAILED with %0d errors", errors);

        $finish;
    end

endmodule

`default_nettype wire
