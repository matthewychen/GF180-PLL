`timescale 1ns/1ps
`default_nettype none

// Long steady run: tt corner, KP_SEL 0, KI_SEL 0, VCO model never changes.
// After LOCK rises, checks that it never drops, the code stays in a small band,
// the integrator doesn't drift, the average frequency stays at 80 MHz and
// CLK_OUT stays aligned with the reference.
// Run: bash test/run_unit_tests.sh pll_long    Waves: tb_pll_long.vcd
module tb_pll_long;

    localparam real    F_TARGET     = 80.0e6;
    localparam integer RUN_CYCLES   = 3000;    // reference cycles after reset (300 us)
    localparam integer SETTLE       = 200;     // cycles after LOCK before measuring
    localparam integer LOCK_SPEC    = 1000;    // LOCK must rise before this cycle
    localparam integer CODE_PP_MAX  = 4;       // code swing after lock, codes p-p
    localparam real    INTEG_PP_MAX = 2.0;     // integrator swing after lock, codes p-p
    localparam real    FERR_MAX     = 0.0025;  // average frequency error, 0.25 %
    localparam real    PHASE_MAX_NS = 25.0;    // mean |ref edge - CLK_OUT edge|

    reg        clk     = 1'b0;
    reg        rst_n   = 1'b0;
    reg        vco_clk = 1'b0;
    reg  [1:0] kp_sel  = 2'd0;
    reg  [1:0] ki_sel  = 2'd0;
    wire [6:0] code;
    wire       clk_out;
    wire       lock;

    pll_digital dut (
        .clk    (clk),
        .rst_n  (rst_n),
        .kp_sel (kp_sel),
        .ki_sel (ki_sel),
        .vco_clk(vco_clk),
        .code   (code),
        .clk_out(clk_out),
        .lock   (lock)
    );

    `include "pll_analog_model.vh"

    // Reference: 10 MHz
    always #50 clk = ~clk;

    // VCO: half period from the current DAC code (64 if code is X before reset)
    real fv;
    always begin
        fv = f_of_code((^code === 1'bx) ? 7'd64 : code);
        if (!(fv > 1.0e6)) fv = F_TARGET;
        #(0.5e9 / fv);
        vco_clk = ~vco_clk;
    end

    // ------------------------------------------------------------------
    // Measurement, once per reference cycle
    // ------------------------------------------------------------------
    integer  cycle    = 0;
    integer  lock_at  = -1;
    integer  drops    = 0;
    integer  x_cycles = 0;
    integer  n_meas   = 0;
    integer  code_min = 127;
    integer  code_max = 0;
    real     integ_min = 1.0e9;
    real     integ_max = -1.0e9;
    real     integ_now;
    real     ferr_sum      = 0.0;
    real     phase_abs_sum = 0.0;
    real     phase_ns;
    realtime t_fb_rise = 0;

    always @(posedge clk_out) t_fb_rise = $realtime;

    always @(posedge clk) begin
        if (rst_n) begin
            cycle = cycle + 1;
            if (^code === 1'bx) x_cycles = x_cycles + 1;
            if (lock && lock_at < 0) lock_at = cycle;
            if (lock_at > 0 && cycle > lock_at && !lock) drops = drops + 1;

            if (lock_at > 0 && cycle > lock_at + SETTLE) begin
                n_meas = n_meas + 1;
                if (code < code_min) code_min = code;
                if (code > code_max) code_max = code;
                integ_now = dut.u_pi_filter.acc / ACC_PER_CODE;
                if (integ_now < integ_min) integ_min = integ_now;
                if (integ_now > integ_max) integ_max = integ_now;
                ferr_sum = ferr_sum + (f_of_code(code) - F_TARGET) / F_TARGET;
                phase_ns = $realtime - t_fb_rise;
                if (phase_ns > 50.0) phase_ns = phase_ns - 100.0;
                phase_abs_sum = phase_abs_sum + ((phase_ns < 0.0) ? -phase_ns : phase_ns);
            end
        end
    end

    // ------------------------------------------------------------------
    // One reset, one long run, then the checks
    // ------------------------------------------------------------------
    real ferr_avg, phase_avg;
    reg  ok;

    initial begin
        $dumpfile("tb_pll_long.vcd");
        $dumpvars(0, tb_pll_long);
        tab_idx = 0;      // tt corner
        scale   = 1.0;    // no frequency offset

        repeat (3) @(negedge clk);
        rst_n = 1'b1;
        repeat (RUN_CYCLES) @(negedge clk);

        ferr_avg  = (n_meas > 0) ? ferr_sum / n_meas      : 1.0;
        phase_avg = (n_meas > 0) ? phase_abs_sum / n_meas : 100.0;

        $display("");
        $display("Long run: tt, KP_SEL 0, KI_SEL 0, %0d reference cycles", RUN_CYCLES);
        $display("  lock_at            : %0d cycles (limit %0d)", lock_at, LOCK_SPEC);
        $display("  lock drops         : %0d", drops);
        $display("  measured cycles    : %0d", n_meas);
        $display("  code range         : %0d .. %0d (%0d p-p, limit %0d)",
                 code_min, code_max, code_max - code_min, CODE_PP_MAX);
        $display("  integrator p-p     : %.2f codes (limit %.1f)", integ_max - integ_min, INTEG_PP_MAX);
        $display("  avg freq error     : %+.3f %% (limit +/-%.2f %%)", ferr_avg * 100.0, FERR_MAX * 100.0);
        $display("  avg |phase|        : %.1f ns (limit %.1f)", phase_avg, PHASE_MAX_NS);
        $display("  cycles with X code : %0d", x_cycles);

        ok = (lock_at > 0) && (lock_at < LOCK_SPEC)
             && (drops == 0)
             && (n_meas > RUN_CYCLES / 2)
             && (code_max - code_min <= CODE_PP_MAX)
             && (integ_max - integ_min <= INTEG_PP_MAX)
             && (ferr_avg < FERR_MAX) && (ferr_avg > -FERR_MAX)
             && (phase_avg < PHASE_MAX_NS)
             && (x_cycles == 0);

        if (ok) begin
            $display("PASS");
            $finish;
        end else begin
            $fatal(1, "FAILED: see the numbers above");
        end
    end

endmodule

`default_nettype wire
