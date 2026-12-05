// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vlng.h for the primary calling header

#include "Vlng__pch.h"
#include "Vlng___024root.h"

VL_INLINE_OPT void Vlng___024root___ico_sequent__TOP__0(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___ico_sequent__TOP__0\n"); );
    // Init
    SData/*11:0*/ pll_digital__DOT__u_pi_filter__DOT__acc_pi;
    pll_digital__DOT__u_pi_filter__DOT__acc_pi = 0;
    // Body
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

void Vlng___024root___eval_ico(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_ico\n"); );
    // Body
    if ((1ULL & vlSelf->__VicoTriggered.word(0U))) {
        Vlng___024root___ico_sequent__TOP__0(vlSelf);
    }
}

void Vlng___024root___eval_triggers__ico(Vlng___024root* vlSelf);

bool Vlng___024root___eval_phase__ico(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_phase__ico\n"); );
    // Init
    CData/*0:0*/ __VicoExecute;
    // Body
    Vlng___024root___eval_triggers__ico(vlSelf);
    __VicoExecute = vlSelf->__VicoTriggered.any();
    if (__VicoExecute) {
        Vlng___024root___eval_ico(vlSelf);
    }
    return (__VicoExecute);
}

void Vlng___024root___eval_act(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_act\n"); );
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__0(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__0\n"); );
    // Body
    vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__snap_tog 
        = vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_tog;
    vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt 
        = vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt;
    if (vlSelf->rst_n) {
        if (vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_edge) {
            vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__snap_tog 
                = (1U & (~ (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_tog)));
        }
        vlSelf->pll_digital__DOT__u_fb_divider__DOT__count 
            = (7U & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_fb_divider__DOT__count)));
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync 
            = ((6U & ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync) 
                      << 1U)) | (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_tog));
    } else {
        vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__snap_tog = 0U;
        vlSelf->pll_digital__DOT__u_fb_divider__DOT__count = 0U;
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync = 0U;
    }
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__1(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__1\n"); );
    // Init
    CData/*4:0*/ __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt;
    __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt = 0;
    CData/*6:0*/ __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap;
    __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap = 0;
    SData/*8:0*/ __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter;
    __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter = 0;
    // Body
    __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt 
        = vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_cnt;
    __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap 
        = vlSelf->pll_digital__DOT__u_freq_acq__DOT__since_snap;
    __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter 
        = vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter;
    if (vlSelf->rst_n) {
        __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt 
            = (0x1fU & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_cnt)));
        if ((0x1fU == (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_cnt))) {
            vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_tog 
                = (1U & (~ (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_tog)));
        }
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync 
            = ((6U & ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync) 
                      << 1U)) | (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_tog));
        if (vlSelf->pll_digital__DOT__freq_ok) {
            if (((IData)(vlSelf->pll_digital__DOT__early_sync) 
                 == (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__last_bit))) {
                if ((0xffU == (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter))) {
                    __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter = 0U;
                } else {
                    vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter 
                        = (0xffU & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter)));
                    if ((0x100U != (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter))) {
                        __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter 
                            = (0x1ffU & ((IData)(1U) 
                                         + (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter)));
                    }
                }
            } else {
                vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter = 1U;
                if ((0x100U != (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter))) {
                    __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter 
                        = (0x1ffU & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter)));
                }
            }
        } else {
            vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter = 1U;
            __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter = 0U;
        }
        vlSelf->code = vlSelf->pll_digital__DOT__u_pi_filter__DOT__code_next;
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc 
            = vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc_next;
        vlSelf->pll_digital__DOT__nudge_up = 0U;
        vlSelf->pll_digital__DOT__nudge_dn = 0U;
        if (vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_edge) {
            __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap = 0U;
            if (vlSelf->pll_digital__DOT__u_freq_acq__DOT__primed) {
                vlSelf->pll_digital__DOT__nudge_up 
                    = VL_GTS_III(12, 0xffaU, (0xfffU 
                                              & ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap) 
                                                 - (IData)(0x100U))));
                vlSelf->pll_digital__DOT__nudge_dn 
                    = VL_LTS_III(12, 6U, (0xfffU & 
                                          ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap) 
                                           - (IData)(0x100U))));
                vlSelf->pll_digital__DOT__freq_ok = 
                    (VL_LTES_III(12, 0xffaU, (0xfffU 
                                              & ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap) 
                                                 - (IData)(0x100U)))) 
                     & VL_GTES_III(12, 6U, (0xfffU 
                                            & ((IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap) 
                                               - (IData)(0x100U)))));
            } else {
                vlSelf->pll_digital__DOT__u_freq_acq__DOT__primed = 1U;
            }
        } else if ((0x7fU != (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__since_snap))) {
            __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap 
                = (0x7fU & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__since_snap)));
        } else {
            vlSelf->pll_digital__DOT__freq_ok = 0U;
        }
    } else {
        __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt = 0U;
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_tog = 0U;
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync = 0U;
        vlSelf->pll_digital__DOT__u_lock_detector__DOT__length_counter = 0U;
        __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter = 0U;
        vlSelf->code = 0x40U;
        vlSelf->pll_digital__DOT__u_pi_filter__DOT__acc = 0x800U;
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__primed = 0U;
        vlSelf->pll_digital__DOT__nudge_up = 0U;
        vlSelf->pll_digital__DOT__nudge_dn = 0U;
        vlSelf->pll_digital__DOT__freq_ok = 0U;
        __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap = 0U;
    }
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_cnt 
        = __Vdly__pll_digital__DOT__u_freq_acq__DOT__win_cnt;
    vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter 
        = __Vdly__pll_digital__DOT__u_lock_detector__DOT__quiet_counter;
    vlSelf->lock = (0x100U == (IData)(vlSelf->pll_digital__DOT__u_lock_detector__DOT__quiet_counter));
    vlSelf->pll_digital__DOT__u_lock_detector__DOT__last_bit 
        = ((IData)(vlSelf->rst_n) && (IData)(vlSelf->pll_digital__DOT__early_sync));
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_edge 
        = (1U & VL_REDXOR_4((6U & (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_sync))));
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__since_snap 
        = __Vdly__pll_digital__DOT__u_freq_acq__DOT__since_snap;
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__2(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__2\n"); );
    // Body
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__snap_tog 
        = vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__snap_tog;
    if (vlSelf->rst_n) {
        if (vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_edge) {
            vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap 
                = vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt;
            vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt = 1U;
        } else if ((0x3ffU != (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt))) {
            vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt 
                = (0x3ffU & ((IData)(1U) + (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt)));
        }
    } else {
        vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt = 0U;
        vlSelf->pll_digital__DOT__u_freq_acq__DOT__cnt_snap = 0U;
    }
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_edge 
        = (1U & VL_REDXOR_4((6U & (IData)(vlSelf->pll_digital__DOT__u_freq_acq__DOT__win_sync))));
    vlSelf->pll_digital__DOT__u_freq_acq__DOT__vco_cnt 
        = vlSelf->__Vdly__pll_digital__DOT__u_freq_acq__DOT__vco_cnt;
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__3(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__3\n"); );
    // Body
    vlSelf->pll_digital__DOT__early_sync = ((IData)(vlSelf->rst_n) 
                                            & (IData)(vlSelf->pll_digital__DOT__early_raw));
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__4(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__4\n"); );
    // Body
    vlSelf->pll_digital__DOT__early_raw = ((IData)(vlSelf->rst_n) 
                                           & (IData)(vlSelf->clk_out));
}

VL_INLINE_OPT void Vlng___024root___nba_sequent__TOP__5(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___nba_sequent__TOP__5\n"); );
    // Body
    vlSelf->clk_out = (1U & ((IData)(vlSelf->pll_digital__DOT__u_fb_divider__DOT__count) 
                             >> 2U));
}

void Vlng___024root___eval_nba(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_nba\n"); );
    // Body
    if ((2ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__0(vlSelf);
    }
    if ((4ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__1(vlSelf);
    }
    if ((2ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__2(vlSelf);
    }
    if ((1ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__3(vlSelf);
    }
    if ((4ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__4(vlSelf);
    }
    if ((5ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___ico_sequent__TOP__0(vlSelf);
    }
    if ((2ULL & vlSelf->__VnbaTriggered.word(0U))) {
        Vlng___024root___nba_sequent__TOP__5(vlSelf);
    }
}

void Vlng___024root___eval_triggers__act(Vlng___024root* vlSelf);

bool Vlng___024root___eval_phase__act(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_phase__act\n"); );
    // Init
    VlTriggerVec<3> __VpreTriggered;
    CData/*0:0*/ __VactExecute;
    // Body
    Vlng___024root___eval_triggers__act(vlSelf);
    __VactExecute = vlSelf->__VactTriggered.any();
    if (__VactExecute) {
        __VpreTriggered.andNot(vlSelf->__VactTriggered, vlSelf->__VnbaTriggered);
        vlSelf->__VnbaTriggered.thisOr(vlSelf->__VactTriggered);
        Vlng___024root___eval_act(vlSelf);
    }
    return (__VactExecute);
}

bool Vlng___024root___eval_phase__nba(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_phase__nba\n"); );
    // Init
    CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = vlSelf->__VnbaTriggered.any();
    if (__VnbaExecute) {
        Vlng___024root___eval_nba(vlSelf);
        vlSelf->__VnbaTriggered.clear();
    }
    return (__VnbaExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__ico(Vlng___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__nba(Vlng___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vlng___024root___dump_triggers__act(Vlng___024root* vlSelf);
#endif  // VL_DEBUG

void Vlng___024root___eval(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval\n"); );
    // Init
    IData/*31:0*/ __VicoIterCount;
    CData/*0:0*/ __VicoContinue;
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VicoIterCount = 0U;
    vlSelf->__VicoFirstIteration = 1U;
    __VicoContinue = 1U;
    while (__VicoContinue) {
        if (VL_UNLIKELY((0x64U < __VicoIterCount))) {
#ifdef VL_DEBUG
            Vlng___024root___dump_triggers__ico(vlSelf);
#endif
            VL_FATAL_MT("/mnt/c/Users/jason/VSCode/pll/gf180_pll_sim_kit/src/pll_digital.v", 14, "", "Input combinational region did not converge.");
        }
        __VicoIterCount = ((IData)(1U) + __VicoIterCount);
        __VicoContinue = 0U;
        if (Vlng___024root___eval_phase__ico(vlSelf)) {
            __VicoContinue = 1U;
        }
        vlSelf->__VicoFirstIteration = 0U;
    }
    __VnbaIterCount = 0U;
    __VnbaContinue = 1U;
    while (__VnbaContinue) {
        if (VL_UNLIKELY((0x64U < __VnbaIterCount))) {
#ifdef VL_DEBUG
            Vlng___024root___dump_triggers__nba(vlSelf);
#endif
            VL_FATAL_MT("/mnt/c/Users/jason/VSCode/pll/gf180_pll_sim_kit/src/pll_digital.v", 14, "", "NBA region did not converge.");
        }
        __VnbaIterCount = ((IData)(1U) + __VnbaIterCount);
        __VnbaContinue = 0U;
        vlSelf->__VactIterCount = 0U;
        vlSelf->__VactContinue = 1U;
        while (vlSelf->__VactContinue) {
            if (VL_UNLIKELY((0x64U < vlSelf->__VactIterCount))) {
#ifdef VL_DEBUG
                Vlng___024root___dump_triggers__act(vlSelf);
#endif
                VL_FATAL_MT("/mnt/c/Users/jason/VSCode/pll/gf180_pll_sim_kit/src/pll_digital.v", 14, "", "Active region did not converge.");
            }
            vlSelf->__VactIterCount = ((IData)(1U) 
                                       + vlSelf->__VactIterCount);
            vlSelf->__VactContinue = 0U;
            if (Vlng___024root___eval_phase__act(vlSelf)) {
                vlSelf->__VactContinue = 1U;
            }
        }
        if (Vlng___024root___eval_phase__nba(vlSelf)) {
            __VnbaContinue = 1U;
        }
    }
}

#ifdef VL_DEBUG
void Vlng___024root___eval_debug_assertions(Vlng___024root* vlSelf) {
    if (false && vlSelf) {}  // Prevent unused
    Vlng__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vlng___024root___eval_debug_assertions\n"); );
    // Body
    if (VL_UNLIKELY((vlSelf->clk & 0xfeU))) {
        Verilated::overWidthError("clk");}
    if (VL_UNLIKELY((vlSelf->rst_n & 0xfeU))) {
        Verilated::overWidthError("rst_n");}
    if (VL_UNLIKELY((vlSelf->kp_sel & 0xfcU))) {
        Verilated::overWidthError("kp_sel");}
    if (VL_UNLIKELY((vlSelf->ki_sel & 0xfcU))) {
        Verilated::overWidthError("ki_sel");}
    if (VL_UNLIKELY((vlSelf->vco_clk & 0xfeU))) {
        Verilated::overWidthError("vco_clk");}
}
#endif  // VL_DEBUG
