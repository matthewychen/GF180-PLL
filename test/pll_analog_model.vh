// Behavioral DAC + VCO model shared by the closed-loop testbenches. `include it inside the module.
// Data: post-layout DAC + VCO characterization, frequency vs DAC code, 17 points per corner
//       (codes 0, 8, ... 120, 127), linear between points. Includes the DAC, so f is looked up
//       directly by code. Higher code = lower VCTRL = higher frequency.
// Corners (tab_idx): 0 tt 3.3 V, 1 ss 3.3 V, 2 ff 3.3 V, 3 ss 85 C 3.0 V.
// DAC (3.3 V): VCTRL = V_FS - code * V_LSB (1.963 V at code 0, ~0 V at code 127).
// Provides: tab_idx, scale (extra frequency factor), f_of_code(real code), vctrl_of_r(real code),
//           f_table(corner, vctrl), ACC_PER_CODE (code = acc / ACC_PER_CODE), CODE_MID.

localparam real    V_FS  = 1.963;
localparam real    V_LSB = 0.01545;
localparam real    ACC_PER_CODE = 32.0;   // 12-bit accumulator, code = acc[11:5]
localparam real    CODE_MID = 64.0;       // reset code (mid-scale)
localparam integer N_PTS = 17;            // table points per corner
localparam integer N_TAB_CORNERS = 4;

real tab_c [0:16];     // code at each table point
real tab_f [0:67];     // [corner*17 + point]; Icarus 11 has no 2-D real arrays

task set_row(input integer ci,
             input real f0,  input real f1,  input real f2,  input real f3,
             input real f4,  input real f5,  input real f6,  input real f7,
             input real f8,  input real f9,  input real f10, input real f11,
             input real f12, input real f13, input real f14, input real f15,
             input real f16);
    begin
        tab_f[ci*17+0]  = f0  * 1.0e6;  tab_f[ci*17+1]  = f1  * 1.0e6;
        tab_f[ci*17+2]  = f2  * 1.0e6;  tab_f[ci*17+3]  = f3  * 1.0e6;
        tab_f[ci*17+4]  = f4  * 1.0e6;  tab_f[ci*17+5]  = f5  * 1.0e6;
        tab_f[ci*17+6]  = f6  * 1.0e6;  tab_f[ci*17+7]  = f7  * 1.0e6;
        tab_f[ci*17+8]  = f8  * 1.0e6;  tab_f[ci*17+9]  = f9  * 1.0e6;
        tab_f[ci*17+10] = f10 * 1.0e6;  tab_f[ci*17+11] = f11 * 1.0e6;
        tab_f[ci*17+12] = f12 * 1.0e6;  tab_f[ci*17+13] = f13 * 1.0e6;
        tab_f[ci*17+14] = f14 * 1.0e6;  tab_f[ci*17+15] = f15 * 1.0e6;
        tab_f[ci*17+16] = f16 * 1.0e6;
    end
endtask

integer tab_i;
initial begin
    for (tab_i = 0; tab_i < 16; tab_i = tab_i + 1) tab_c[tab_i] = 8.0 * tab_i;
    tab_c[16] = 127.0;
    //         code:   0      8     16     24     32     40     48     56     64     72     80      88      96     104     112     120     127   (MHz)
    set_row(0,     17.54, 22.67, 28.12, 33.87, 39.86, 46.15, 52.68, 59.45, 66.32, 73.48, 80.81,  88.30,  95.86, 103.56, 111.25, 118.39, 123.07); // tt
    set_row(1,     11.90, 16.30, 21.03, 26.07, 31.36, 36.91, 42.68, 48.66, 54.70, 60.99, 67.38,  73.90,  80.43,  87.05,  93.66,  99.98, 104.34); // ss
    set_row(2,     25.57, 31.78, 38.33, 45.23, 52.36, 59.86, 67.60, 75.64, 83.80, 92.33, 101.05, 110.00, 119.05, 128.29, 137.44, 145.50, 150.64); // ff
    set_row(3,     10.82, 15.12, 19.84, 24.92, 30.29, 35.97, 41.85, 47.93, 54.06, 60.40, 66.82,  73.31,  79.77,  86.29,  92.70,  98.57, 102.46); // ss 85C 3.0V
end

integer tab_idx = 0;
real    scale   = 1.0;

function real vctrl_of_r(input real code_r);
    vctrl_of_r = V_FS - code_r * V_LSB;
endfunction

// frequency vs code: linear interpolation in the table, clamped to codes 0..127
// frequency vs code: linear interpolation in the table, clamped to codes 0..127
function real f_code(input integer ci, input real code_r);
    integer i;
    real    c;
    begin
        c = code_r;
        if (c < 0.0)   c = 0.0;
        if (c > 127.0) c = 127.0;
        i = $rtoi(c / 8.0);           // table points every 8 codes
        if (i > 15) i = 15;           // last segment is 120..127
        f_code = tab_f[ci*17+i] + (tab_f[ci*17+i+1] - tab_f[ci*17+i])
                                  * (c - tab_c[i]) / (tab_c[i+1] - tab_c[i]);
        if (f_code < 1.0e6) f_code = 1.0e6;   // table not filled yet at time 0
    end
endfunction

// kept for compatibility: frequency vs VCTRL (3.3 V DAC), via the equivalent code
function real f_table(input integer ci, input real v);
    f_table = f_code(ci, (V_FS - v) / V_LSB);
endfunction

function real f_of_code(input real code_r);
    f_of_code = scale * f_code(tab_idx, code_r);
endfunction
