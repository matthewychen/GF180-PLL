// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vlng.h for the primary calling header

#include "Vlng__pch.h"
#include "Vlng___024root.h"

VL_ATTR_COLD void Vlng___024root___eval_static(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_static\n"); );
}

VL_ATTR_COLD void Vlng___024root___eval_initial(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_initial\n"); );
    // Body
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = vlSelf->clk;
    vlSelf->__Vtrigprevexpr___TOP__rst_n__0 = vlSelf->rst_n;
    vlSelf->__Vtrigprevexpr___TOP__vco_clk__0 = vlSelf->vco_clk;
}

VL_ATTR_COLD void Vlng___024root___eval_final(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_final\n"); );
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__stl(Vlng___024root* vlSelf);
#endif  // VL_DEBUG
VL_ATTR_COLD bool Vlng___024root___eval_phase__stl(Vlng___024root* vlSelf);

VL_ATTR_COLD void Vlng___024root___eval_settle(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_settle\n"); );
    // Init
    IData/*31:0*/ __VstlIterCount;
    CData/*0:0*/ __VstlContinue;
    // Body
    __VstlIterCount = 0U;
    vlSelf->__VstlFirstIteration = 1U;
    __VstlContinue = 1U;
    while (__VstlContinue) {
        if (VL_UNLIKELY((0x64U < __VstlIterCount))) {
#ifdef VL_DEBUG
            Vlng___024root___dump_triggers__stl(vlSelf);
#endif
            VL_FATAL_MT("/mnt/c/Users/jason/VSCode/pll/gf180_pll_sim_kit/src/pll_digital.v", 14, "", "Settle region did not converge.");
        }
        __VstlIterCount = ((IData)(1U) + __VstlIterCount);
        __VstlContinue = 0U;
        if (Vlng___024root___eval_phase__stl(vlSelf)) {
            __VstlContinue = 1U;
        }
        vlSelf->__VstlFirstIteration = 0U;
    }
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__stl(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___dump_triggers__stl\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VstlTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VstlTriggered.word(0U))) {
        VL_DBG_MSGF("         'stl' region trigger index 0 is active: Internal 'stl' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vlng___024root___stl_sequent__TOP__0(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___stl_sequent__TOP__0\n"); );
    // Init
    SData/*11:0*/ pll_digital__DOT__u_pi_filter__DOT__acc_pi;
    pll_digital__DOT__u_pi_filter__DOT__acc_pi = 0;
    // Body
    vlSelf->clk_out = (1U & ((IData)(vlSelf->pll_digital__DOT__u_fb_divider__DOT__count) 
                             >> 2U));
    vlSelf->lock = (0x100U == (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter));
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_edge 
        = (1U & VL_REDXOR_4((6U & (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync))));
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_edge 
        = (1U & VL_REDXOR_4((6U & (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync))));
    pll_digital__DOT__u_pi_filter__DOT__acc_pi = (0xfffU 
                                                  & ((IData)(vlSelf->pll_digital__DOT__early_sync)
                                                      ? 
                                                     (((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc) 
                                                       >= 
                                                       (0xfffU 
                                                        & ((IData)(1U) 
                                                           << (IData)(vlSelf->ki_sel))))
                                                       ? 
                                                      ((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc) 
                                                       - 
                                                       ((IData)(1U) 
                                                        << (IData)(vlSelf->ki_sel)))
                                                       : 0U)
                                                      : 
                                                     (((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc) 
                                                       <= 
                                                       (0xfffU 
                                                        & ((IData)(0xfffU) 
                                                           - 
                                                           ((IData)(1U) 
                                                            << (IData)(vlSelf->ki_sel)))))
                                                       ? 
                                                      ((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc) 
                                                       + 
                                                       ((IData)(1U) 
                                                        << (IData)(vlSelf->ki_sel)))
                                                       : 0xfffU)));
    vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc_next 
        = (0xfffU & (((~ (IData)(vlSelf->pll_digital__DOT__nudge_dn)) 
                      & (IData)(vlSelf->pll_digital__DOT__nudge_up))
                      ? ((0xfbfU >= (IData)(pll_digital__DOT__u_pi_filter__DOT__acc_pi))
                          ? ((IData)(0x40U) + (IData)(pll_digital__DOT__u_pi_filter__DOT__acc_pi))
                          : 0xfffU) : (((~ (IData)(vlSelf->pll_digital__DOT__nudge_up)) 
                                        & (IData)(vlSelf->pll_digital__DOT__nudge_dn))
                                        ? ((0x40U <= (IData)(pll_digital__DOT__u_pi_filter__DOT__acc_pi))
                                            ? ((IData)(pll_digital__DOT__u_pi_filter__DOT__acc_pi) 
                                               - (IData)(0x40U))
                                            : 0U) : (IData)(pll_digital__DOT__u_pi_filter__DOT__acc_pi))));
    if (vlSelf->pll_digital__DOT__early_sync) {
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum 
            = (0x7fU & ((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc_next) 
                        >> 5U));
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_next 
            = ((0x80U & (IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum))
                ? 0U : (0x7fU & (IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum)));
    } else {
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum 
            = (0xffU & ((0x7fU & ((IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc_next) 
                                  >> 5U)) + (0x7fU 
                                             & ((IData)(1U) 
                                                << (IData)(vlSelf->kp_sel)))));
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_next 
            = ((0x80U & (IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum))
                ? 0x7fU : (0x7fU & (IData)(vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum)));
    }
}

VL_ATTR_COLD void Vlng___024root___eval_stl(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_stl\n"); );
    // Body
    if ((1ULL & vlSelf->__VstlTriggered.word(0U))) {
        Vlng___024root___stl_sequent__TOP__0(vlSelf);
    }
}

VL_ATTR_COLD void Vlng___024root___eval_triggers__stl(Vlng___024root* vlSelf);

VL_ATTR_COLD bool Vlng___024root___eval_phase__stl(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_phase__stl\n"); );
    // Init
    CData/*0:0*/ __VstlExecute;
    // Body
    Vlng___024root___eval_triggers__stl(vlSelf);
    __VstlExecute = vlSelf->__VstlTriggered.any();
    if (__VstlExecute) {
        Vlng___024root___eval_stl(vlSelf);
    }
    return (__VstlExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__ico(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___dump_triggers__ico\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VicoTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VicoTriggered.word(0U))) {
        VL_DBG_MSGF("         'ico' region trigger index 0 is active: Internal 'ico' trigger - first iteration\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__act(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___dump_triggers__act\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VactTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 0 is active: @(negedge clk or negedge rst_n)\n");
    }
    if ((2ULL & vlSelf->__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 1 is active: @(negedge rst_n or posedge vco_clk)\n");
    }
    if ((4ULL & vlSelf->__VactTriggered.word(0U))) {
        VL_DBG_MSGF("         'act' region trigger index 2 is active: @(posedge clk or negedge rst_n)\n");
    }
}
#endif  // VL_DEBUG

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__nba(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___dump_triggers__nba\n"); );
    // Body
    if ((1U & (~ (IData)(vlSelf->__VnbaTriggered.any())))) {
        VL_DBG_MSGF("         No triggers active\n");
    }
    if ((1ULL & vlSelf->__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 0 is active: @(negedge clk or negedge rst_n)\n");
    }
    if ((2ULL & vlSelf->__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 1 is active: @(negedge rst_n or posedge vco_clk)\n");
    }
    if ((4ULL & vlSelf->__VnbaTriggered.word(0U))) {
        VL_DBG_MSGF("         'nba' region trigger index 2 is active: @(posedge clk or negedge rst_n)\n");
    }
}
#endif  // VL_DEBUG

VL_ATTR_COLD void Vlng___024root___ctor_var_reset(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___ctor_var_reset\n"); );
    // Body
    vlSelf->clk = VL_RAND_RESET_I(1);
    vlSelf->rst_n = VL_RAND_RESET_I(1);
    vlSelf->kp_sel = VL_RAND_RESET_I(2);
    vlSelf->ki_sel = VL_RAND_RESET_I(2);
    vlSelf->vco_clk = VL_RAND_RESET_I(1);
    vlSelf->code = VL_RAND_RESET_I(7);
    vlSelf->clk_out = VL_RAND_RESET_I(1);
    vlSelf->lock = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__early_raw = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__nudge_up = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__nudge_dn = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__freq_ok = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__early_sync = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_fb_divider__DOT__count = VL_RAND_RESET_I(3);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_cnt = VL_RAND_RESET_I(5);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_tog = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync = VL_RAND_RESET_I(3);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt = VL_RAND_RESET_I(10);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap = VL_RAND_RESET_I(10);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_tog = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_edge = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync = VL_RAND_RESET_I(3);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__primed = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__since_snap = VL_RAND_RESET_I(7);
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_edge = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc = VL_RAND_RESET_I(12);
    vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc_next = VL_RAND_RESET_I(12);
    vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_sum = VL_RAND_RESET_I(8);
    vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_next = VL_RAND_RESET_I(7);
    vlSelf->pll_digital__DOT__u_lock_detector__DOT__last_bit = VL_RAND_RESET_I(1);
    vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter = VL_RAND_RESET_I(8);
    vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter = VL_RAND_RESET_I(9);
    vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt = VL_RAND_RESET_I(10);
    vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__snap_tog = VL_RAND_RESET_I(1);
    vlSelf->__Vtrigprevexpr___TOP__clk__0 = VL_RAND_RESET_I(1);
    vlSelf->__Vtrigprevexpr___TOP__rst_n__0 = VL_RAND_RESET_I(1);
    vlSelf->__Vtrigprevexpr___TOP__vco_clk__0 = VL_RAND_RESET_I(1);
}
