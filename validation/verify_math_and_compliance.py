#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
CarbonLedger AI-ERP — Independent Mathematical, Financial, Regulatory & Deliverable Compliance Auditor
Author: compliance-auditor (Swarm Independent QA)
Scope: Read-only audit of workspace files; outputs reports only under validation/.

Usage:
    python verify_math_and_compliance.py --math-only
    python verify_math_and_compliance.py --full
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import re
import sys
import unicodedata
import zipfile
import hashlib
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET

# Force UTF-8 stdout on Windows PowerShell
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
VALIDATION_DIR = ROOT / "validation"
ASSETS_DIAGRAMS = ROOT / "assets" / "diagrams"
ASSETS_SCREENSHOTS = ROOT / "assets" / "screenshots"
DELIVERABLES_DIR = ROOT / "deliverables"
SPECS_DIR = ROOT / "specs"
APP_DIR = ROOT / "app"
REPORT_DIR = ROOT / "report"

EXPECTED_DIAGRAMS = [
    "fig01_industry_pain_points.png",
    "fig02_asis_tobe_process.png",
    "fig03_system_architecture.png",
    "fig04_erd_data_model.png",
    "fig05_pareto_optimization.png",
    "fig06_cbam_sensitivity_roi.png",
]

EXPECTED_SCREENSHOTS = [
    "ss01_dashboard.png",
    "ss02_carbon_ledger.png",
    "ss03_bom_pcf.png",
    "ss04_ai_copilot.png",
    "ss05_green_mrp.png",
    "ss06_taiwan_carbon_fee.png",
    "ss07_import.png",
    "ss08_milp.png",
    "ss09_ai.png",
    "ss10_blocked.png",
    "ss11_annual.png",
    "ss12_margin.png",
    "ss13_audit.png",
]

FORBIDDEN_PLACEHOLDERS = [
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"\[插圖",
    r"\[待補",
    r"\[圖片",
    r"XXX",
    r"競賽投稿格式說明",
    r"[［\[]\s*請",
]

OFFICIAL_H1_TITLES = [
    "一、背景介紹",
    "二、問題描述（痛點、As-Is Process）",
    "三、解決方案（To-Be Process）",
    "四、創意描述",
    "五、功能簡介",
    "六、預期成果（成效）",
    "七、結語",
    "參考文獻",
]

OFFICIAL_CH5_H2_TITLES = [
    "（一）系統特色",
    "（二）開發工具與技術",
    "（三）使用對象",
    "（四）使用環境",
]


# =============================================================================
# PART 1: FIRST-PRINCIPLES MATHEMATICAL, FINANCIAL & REGULATORY MODEL
# =============================================================================

@dataclass
class SkuInput:
    sku_id: str
    name: str
    cn_code: str
    eu_tonnes: float
    unit_price_twd: float
    ef_default: float
    ef_actual_bom: float
    ef_green_mrp: float


def compute_irr(cash_flows: List[float], guess: float = 0.5) -> float:
    """Solve sum(cf_t / (1 + r)^t) = 0 using Newton-Raphson + bisection fallback."""
    def npv_at(r: float) -> float:
        return sum(cf / ((1.0 + r) ** t) for t, cf in enumerate(cash_flows))

    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if npv_at(mid) > 0:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-10:
            break
    return (lo + hi) / 2.0


def run_math_and_regulatory_verification() -> Dict[str, Any]:
    """Recompute every core KPI from first principles and flag any discrepancy."""
    results: Dict[str, Any] = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "company_baseline": {},
        "sku_cbam_model": {},
        "financial_model": {},
        "taiwan_carbon_fee_model": {},
        "discrepancies_detected": [],
        "canonical_baseline_summary": {},
    }

    # --- 1. Company Baseline ---
    annual_revenue_twd = 850_000_000  # NT$8.5 億
    employees = 185
    total_output_tonnes = 6200.0
    eu_share = 0.42
    expected_eu_tonnes = total_output_tonnes * eu_share

    scope1 = 1420.0
    scope2 = 4680.0
    scope3 = 14850.0
    scope12 = scope1 + scope2
    total_org_emissions = scope1 + scope2 + scope3

    ef_elec_2024 = 0.474  # 經濟部能源署 113年度 (2024) 公告值
    ef_elec_2025_industry = 0.466  # 經濟部能源署 114年度 (2025) 產業分流公告值
    ef_elec_2025_avg = 0.467
    implied_kwh_at_0474 = (scope2 * 1000.0) / ef_elec_2024
    scope2_if_0466 = (implied_kwh_at_0474 * ef_elec_2025_industry) / 1000.0

    results["company_baseline"] = {
        "company": "銳鋒精密工業股份有限公司（模擬標竿個案）",
        "annual_revenue_twd": annual_revenue_twd,
        "employees": employees,
        "total_output_tonnes": total_output_tonnes,
        "eu_export_share": eu_share,
        "expected_eu_tonnes": round(expected_eu_tonnes, 4),
        "scope1_tco2e": scope1,
        "scope2_tco2e": scope2,
        "scope1_plus_2_tco2e": scope12,
        "scope3_tco2e": scope3,
        "total_org_tco2e": total_org_emissions,
        "scope_shares_pct": {
            "scope1": round(scope1 / total_org_emissions * 100, 2),
            "scope2": round(scope2 / total_org_emissions * 100, 2),
            "scope3": round(scope3 / total_org_emissions * 100, 2),
        },
        "electricity_ef_2024_kg_per_kwh": ef_elec_2024,
        "electricity_ef_2025_industry_kg_per_kwh": ef_elec_2025_industry,
        "electricity_ef_2025_avg_kg_per_kwh": ef_elec_2025_avg,
        "implied_annual_kwh_at_0474": round(implied_kwh_at_0474, 2),
        "scope2_recalc_at_0466_tco2e": round(scope2_if_0466, 2),
        "exceeds_tw_carbon_fee_25k_threshold": scope12 >= 25000.0,
    }

    # --- 2. 3-SKU EU CBAM Model ---
    skus = [
        SkuInput("SKU-BOLT-M12", "M12 高強度不鏽鋼結構螺栓", "CN 7318 15", 1450.0, 98_000, 2.86, 2.14, 1.58),
        SkuInput("SKU-FLANGE-AL6061", "6061-T6 精密鋁合金法蘭件", "CN 7616 99", 620.0, 215_000, 8.40, 6.12, 3.85),
        SkuInput("SKU-NUT-S45C", "S45C 碳鋼六角螺帽", "CN 7318 16", 534.0, 76_000, 2.45, 1.92, 1.48),
    ]

    ets_eur = 85.0
    fx_twd_per_eur = 35.0
    ets_twd = ets_eur * fx_twd_per_eur  # NT$2,975/tCO2e

    sku_rows = []
    tot_tonnes = 0.0
    tot_rev = 0.0
    tot_def = 0.0
    tot_act = 0.0
    tot_mrp = 0.0

    for s in skus:
        rev = s.eu_tonnes * s.unit_price_twd
        em_def = s.eu_tonnes * s.ef_default
        em_act = s.eu_tonnes * s.ef_actual_bom
        em_mrp = s.eu_tonnes * s.ef_green_mrp
        save_act_vs_def = em_def - em_act
        save_mrp_vs_act = em_act - em_mrp
        save_mrp_vs_def = em_def - em_mrp

        pct_act_vs_def = (s.ef_default - s.ef_actual_bom) / s.ef_default * 100.0
        pct_mrp_vs_act = (s.ef_actual_bom - s.ef_green_mrp) / s.ef_actual_bom * 100.0
        pct_mrp_vs_def = (s.ef_default - s.ef_green_mrp) / s.ef_default * 100.0

        # Full CBAM phase-out cost per tonne and share of unit price
        cbam_cost_def_per_t = s.ef_default * ets_twd
        cbam_cost_act_per_t = s.ef_actual_bom * ets_twd
        cbam_cost_mrp_per_t = s.ef_green_mrp * ets_twd

        sku_rows.append({
            "sku_id": s.sku_id,
            "name": s.name,
            "cn_code": s.cn_code,
            "eu_tonnes": s.eu_tonnes,
            "unit_price_twd": s.unit_price_twd,
            "eu_revenue_twd": rev,
            "ef_default": s.ef_default,
            "ef_actual_bom": s.ef_actual_bom,
            "ef_green_mrp": s.ef_green_mrp,
            "em_default_tco2e": round(em_def, 2),
            "em_actual_bom_tco2e": round(em_act, 2),
            "em_green_mrp_tco2e": round(em_mrp, 2),
            "save_stage1_actual_vs_default_tco2e": round(save_act_vs_def, 2),
            "save_stage2_mrp_vs_actual_tco2e": round(save_mrp_vs_act, 2),
            "save_total_mrp_vs_default_tco2e": round(save_mrp_vs_def, 2),
            "reduction_pct_act_vs_def": round(pct_act_vs_def, 2),
            "reduction_pct_mrp_vs_act": round(pct_mrp_vs_act, 2),
            "reduction_pct_mrp_vs_def": round(pct_mrp_vs_def, 2),
            "full_cbam_cost_per_t_default_twd": round(cbam_cost_def_per_t, 2),
            "full_cbam_cost_per_t_actual_twd": round(cbam_cost_act_per_t, 2),
            "full_cbam_cost_per_t_mrp_twd": round(cbam_cost_mrp_per_t, 2),
            "margin_impact_pct_default_vs_mrp": round((cbam_cost_def_per_t - cbam_cost_mrp_per_t) / s.unit_price_twd * 100.0, 2),
        })
        tot_tonnes += s.eu_tonnes
        tot_rev += rev
        tot_def += em_def
        tot_act += em_act
        tot_mrp += em_mrp

    tot_save_stage1 = tot_def - tot_act
    tot_save_stage2 = tot_act - tot_mrp
    tot_save_all = tot_def - tot_mrp

    pct_tot_stage1 = tot_save_stage1 / tot_def * 100.0
    pct_tot_stage2 = tot_save_stage2 / tot_act * 100.0
    pct_tot_all = tot_save_all / tot_def * 100.0

    # Sensitivity across ETS prices €60..€150
    ets_sensitivity = []
    for p_eur in [60, 75, 85, 100, 120, 150]:
        p_twd = p_eur * fx_twd_per_eur
        exp_def_wan = tot_def * p_twd / 10_000.0
        exp_act_wan = tot_act * p_twd / 10_000.0
        exp_mrp_wan = tot_mrp * p_twd / 10_000.0
        ets_sensitivity.append({
            "ets_eur": p_eur,
            "ets_twd": p_twd,
            "full_exposure_default_wan": round(exp_def_wan, 2),
            "full_exposure_actual_wan": round(exp_act_wan, 2),
            "full_exposure_mrp_wan": round(exp_mrp_wan, 2),
            "full_saving_total_wan": round(exp_def_wan - exp_mrp_wan, 2),
            "full_saving_stage1_wan": round(exp_def_wan - exp_act_wan, 2),
            "full_saving_stage2_wan": round(exp_act_wan - exp_mrp_wan, 2),
        })

    results["sku_cbam_model"] = {
        "ets_eur_base": ets_eur,
        "fx_twd_per_eur": fx_twd_per_eur,
        "ets_twd_per_t": ets_twd,
        "total_eu_tonnes": round(tot_tonnes, 2),
        "matches_42pct_of_6200t": math.isclose(tot_tonnes, expected_eu_tonnes, abs_tol=1e-6),
        "total_eu_sku_revenue_twd": round(tot_rev, 2),
        "eu_sku_revenue_share_of_total_pct": round(tot_rev / annual_revenue_twd * 100.0, 2),
        "skus": sku_rows,
        "totals": {
            "em_default_tco2e": round(tot_def, 2),
            "em_actual_bom_tco2e": round(tot_act, 2),
            "em_green_mrp_tco2e": round(tot_mrp, 2),
            "save_stage1_actual_vs_default_tco2e": round(tot_save_stage1, 2),
            "save_stage2_mrp_vs_actual_tco2e": round(tot_save_stage2, 2),
            "save_total_mrp_vs_default_tco2e": round(tot_save_all, 2),
            "reduction_pct_stage1": round(pct_tot_stage1, 2),
            "reduction_pct_stage2_mrp_vs_actual": round(pct_tot_stage2, 2),
            "reduction_pct_total_mrp_vs_default": round(pct_tot_all, 2),
            "full_cbam_exposure_default_wan": round(tot_def * ets_twd / 10_000.0, 2),
            "full_cbam_exposure_actual_wan": round(tot_act * ets_twd / 10_000.0, 2),
            "full_cbam_exposure_mrp_wan": round(tot_mrp * ets_twd / 10_000.0, 2),
            "full_cbam_saving_total_wan": round(tot_save_all * ets_twd / 10_000.0, 2),
            "full_cbam_saving_stage1_wan": round(tot_save_stage1 * ets_twd / 10_000.0, 2),
            "full_cbam_saving_stage2_wan": round(tot_save_stage2 * ets_twd / 10_000.0, 2),
        },
        "ets_sensitivity": ets_sensitivity,
    }

    # Check discrepancies vs initial rough brief numbers
    if not math.isclose(tot_save_all, 3120.0, abs_tol=1.0):
        results["discrepancies_detected"].append({
            "id": "MATH-01",
            "severity": "CRITICAL",
            "item": "3 支 SKU 歐盟出口總避免隱含碳排 (tCO2e/年)",
            "brief_draft_value": "3,120 tCO2e（實測取代預設 1,810 + 綠色 MRP 1,310；完全退場等效年省 NT$928 萬）",
            "exact_calculated_value": (
                f"{tot_save_all:,.2f} tCO2e（個案 BOM 與參照差額 {tot_save_stage1:,.2f} + 綠色 MRP {tot_save_stage2:,.2f}；"
                f"全額碳價試算差額 NT${tot_save_all * ets_twd / 10_000.0:,.2f} 萬）"
            ),
            "explanation": (
                "依各 SKU 出口噸數 × 單位排放差精確相乘加總：M12 螺栓 1,450×(2.86-1.58)=1,856.00、"
                "鋁法蘭 620×(8.40-3.85)=2,821.00、S45C 螺帽 534×(2.45-1.48)=517.98，三項精確合計為 5,194.98 tCO2e "
                "（參照 10,663.30 → 個案 BOM 7,922.68 → 綠色 MRP 5,468.32）。原草稿 3,120 與逐項加總相差 2,074.98 tCO2e，整合版已採用重算值。"
            ),
        })

    if not math.isclose(pct_tot_stage2, 29.4, abs_tol=0.1):
        results["discrepancies_detected"].append({
            "id": "MATH-02",
            "severity": "HIGH",
            "item": "綠色 MRP 較個案基線的差異百分比 (%)",
            "brief_draft_value": "29.4%",
            "exact_calculated_value": f"{pct_tot_stage2:.2f}% (31.0%)",
            "explanation": f"精算 (7,922.68 - 5,468.32) / 7,922.68 = {pct_tot_stage2:.2f}%（總降幅較歐盟預設值為 {pct_tot_all:.2f}%）。",
        })

    # --- 3. 3-Year Financial Model ---
    capex_breakdown = {
        "dev_and_license": 120.0,
        "erp_integration": 60.0,
        "smart_meter_iot_gateway": 35.0,
        "training_and_assurance_prep": 25.0,
    }
    capex = sum(capex_breakdown.values())  # 240.0 萬
    annual_opex = 48.0  # 萬/年
    tco_3yr = capex + 3 * annual_opex  # 384.0 萬

    hours_before = 1280.0
    hours_after = 192.0
    hours_saved = hours_before - hours_after
    hours_reduction_pct = hours_saved / hours_before * 100.0  # 85.00%

    benefit_labor_consultant = 186.0  # 萬/年
    benefit_cbam_green_conservative = 265.0  # 萬/年 (樂觀情境額外淨效益，待驗證)
    annual_gross_benefit = benefit_labor_consultant + benefit_cbam_green_conservative  # 451.0 萬/年
    annual_net_cf = annual_gross_benefit - annual_opex  # 403.0 萬/年

    gross_benefit_3yr = annual_gross_benefit * 3  # 1,353.0 萬
    net_cf_3yr_inflows = annual_net_cf * 3  # 1,209.0 萬
    cumulative_net_profit_3yr = net_cf_3yr_inflows - capex  # 969.0 萬 (= 1353 - 384)

    roi_tco_pct = (gross_benefit_3yr - tco_3yr) / tco_3yr * 100.0  # 969 / 384 = 252.34375%
    roi_capex_pct = cumulative_net_profit_3yr / capex * 100.0  # 969 / 240 = 403.75%

    payback_years = capex / annual_net_cf  # 0.595533... yr
    payback_months = payback_years * 12.0  # 7.1464 months

    discount_rate = 0.06
    cash_flows = [-capex, annual_net_cf, annual_net_cf, annual_net_cf]
    pv_factors = [1.0 / ((1.0 + discount_rate) ** t) for t in range(4)]
    pvs = [cf * pvf for cf, pvf in zip(cash_flows, pv_factors)]
    npv_6pct = sum(pvs)  # 837.2238 萬
    discounted_payback_months = (capex / pvs[1]) * 12.0
    irr_pct = compute_irr(cash_flows) * 100.0

    # Conservation ratio of 265 wan vs full CBAM saving 1545.51 wan
    full_cbam_saving_wan = tot_save_all * ets_twd / 10_000.0
    conservative_realization_ratio_pct = benefit_cbam_green_conservative / full_cbam_saving_wan * 100.0

    results["financial_model"] = {
        "unit": "NT$ 萬元",
        "capex_breakdown_wan": capex_breakdown,
        "capex_total_wan": capex,
        "annual_opex_wan": annual_opex,
        "tco_3yr_wan": tco_3yr,
        "inventory_hours_before": hours_before,
        "inventory_hours_after": hours_after,
        "inventory_hours_saved": hours_saved,
        "inventory_hours_reduction_pct": round(hours_reduction_pct, 2),
        "annual_benefit_labor_consultant_wan": benefit_labor_consultant,
        "annual_benefit_cbam_green_conservative_wan": benefit_cbam_green_conservative,
        "conservative_ratio_vs_full_cbam_saving_pct": round(conservative_realization_ratio_pct, 2),
        "annual_gross_benefit_wan": annual_gross_benefit,
        "annual_net_cash_flow_wan": annual_net_cf,
        "gross_benefit_3yr_wan": gross_benefit_3yr,
        "net_cf_inflows_3yr_wan": net_cf_3yr_inflows,
        "cumulative_net_profit_3yr_wan": cumulative_net_profit_3yr,
        "cumulative_cash_flow_by_year": {
            "Year_0": -capex,
            "Year_1": -capex + annual_net_cf,
            "Year_2": -capex + 2 * annual_net_cf,
            "Year_3": -capex + 3 * annual_net_cf,
        },
        "roi_tco_based_pct": round(roi_tco_pct, 2),
        "roi_capex_based_pct": round(roi_capex_pct, 2),
        "payback_years_exact": round(payback_years, 4),
        "payback_months_exact": round(payback_months, 2),
        "discounted_payback_months_6pct": round(discounted_payback_months, 2),
        "discount_rate": discount_rate,
        "pv_by_year_wan": [round(x, 2) for x in pvs],
        "npv_6pct_wan": round(npv_6pct, 2),
        "irr_pct": round(irr_pct, 2),
    }

    if not math.isclose(roi_tco_pct, 247.5, abs_tol=0.1):
        results["discrepancies_detected"].append({
            "id": "MATH-03",
            "severity": "CRITICAL",
            "item": "3 年期投資報酬率 (ROI)",
            "brief_draft_value": "247.5%",
            "exact_calculated_value": f"{roi_tco_pct:.2f}% (252.3%，以 3 年 TCO = NT$384 萬為分母；若以初期投資 240 萬為分母則為 {roi_capex_pct:.2f}%)",
            "explanation": (
                "3 年總效益 = 451 × 3 = 1,353 萬；3 年總持有成本 TCO = 240 + 48 × 3 = 384 萬；"
                "3 年累計淨利益 = 1,353 - 384 = 969 萬。依標準 TCO 基礎 ROI = 969 / 384 = 252.34%（非 247.5%）。"
                "同時檢核 NPV (6%) = NT$837.22 萬（吻合 837 萬）、未折現回收期 = 240/403 = 0.5955 年 = 7.15 個月（約 7.2 個月）。"
            ),
        })

    # --- 4. Taiwan Carbon Fee Regulatory Model (環境部《碳費收費辦法》第 5、6 條) ---
    group_emissions = 32_000.0  # tCO2e
    k_threshold = 25_000.0
    hcl_factor_p1 = 0.2
    hcl_factor_p2 = 0.4
    hcl_factor_p3 = 0.6
    rates = {
        "general": 300.0,       # 一般費率
        "preferential_B": 100.0,  # 優惠費率 B 級（技術標竿指定目標）
        "preferential_A": 50.0,   # 優惠費率 A 級（行業別指定削減率）
    }

    chargeable_general = max(0.0, group_emissions - k_threshold)  # 7,000 tCO2e
    chargeable_hcl_p1 = group_emissions * hcl_factor_p1           # 6,400 tCO2e (K = 0 per Art. 6!)
    # Break-even threshold where (E - 25,000) == 0.2 * E => 0.8E = 25,000 => E = 31,250 tCO2e
    hcl_vs_k_breakeven_t = k_threshold / (1.0 - hcl_factor_p1)

    tw_fee_general_cat = {
        k: {
            "rate_twd_per_t": r,
            "chargeable_tco2e": chargeable_general,
            "fee_twd": chargeable_general * r,
            "fee_wan": round(chargeable_general * r / 10_000.0, 2),
        }
        for k, r in rates.items()
    }
    tw_fee_hcl_p1_cat = {
        k: {
            "rate_twd_per_t": r,
            "chargeable_tco2e": chargeable_hcl_p1,
            "fee_twd": chargeable_hcl_p1 * r,
            "fee_wan": round(chargeable_hcl_p1 * r / 10_000.0, 2),
            "note": "法規要求須核定自主減量計畫方可適用高碳洩漏係數 0.2（不另扣 2.5 萬噸 K 值）"
                    if k != "general"
                    else "理論對照值（實務須核定自主減量計畫始得適用高碳洩漏係數，此時通常同步享有優惠費率 A/B）",
        }
        for k, r in rates.items()
    }

    results["taiwan_carbon_fee_model"] = {
        "legal_basis": "環境部《碳費收費辦法》第 3、5、6 條（2024/08/29 發布）及《碳費徵收費率》（2024/10/21 公告）",
        "group_scenario_emissions_tco2e": group_emissions,
        "threshold_k_tco2e": k_threshold,
        "hcl_adjustment_factors": {"phase1": hcl_factor_p1, "phase2": hcl_factor_p2, "phase3": hcl_factor_p3},
        "hcl_vs_k_breakeven_tco2e": hcl_vs_k_breakeven_t,
        "general_enterprise_K_25000": tw_fee_general_cat,
        "high_carbon_leakage_K_0_factor_02": tw_fee_hcl_p1_cat,
        "max_saving_general_to_prefA_wan": round(
            tw_fee_general_cat["general"]["fee_wan"] - tw_fee_general_cat["preferential_A"]["fee_wan"], 2
        ),
        "max_saving_general_to_hcl_prefA_wan": round(
            tw_fee_general_cat["general"]["fee_wan"] - tw_fee_hcl_p1_cat["preferential_A"]["fee_wan"], 2
        ),
    }

    # --- 5. Canonical Baseline Summary for Swarm Alignment ---
    results["canonical_baseline_summary"] = {
        "sku_eu_tonnes_total": 2604.0,
        "sku_default_total_tco2e": round(tot_def, 2),
        "sku_actual_bom_total_tco2e": round(tot_act, 2),
        "sku_green_mrp_total_tco2e": round(tot_mrp, 2),
        "sku_stage1_saving_tco2e": round(tot_save_stage1, 2),
        "sku_stage2_saving_tco2e": round(tot_save_stage2, 2),
        "sku_total_saving_tco2e": round(tot_save_all, 2),
        "sku_stage2_reduction_pct": round(pct_tot_stage2, 2),
        "sku_total_reduction_pct": round(pct_tot_all, 2),
        "cbam_full_saving_at_85eur_wan": round(full_cbam_saving_wan, 2),
        "cbam_2026_2027_conservative_benefit_wan": benefit_cbam_green_conservative,
        "labor_consultant_benefit_wan": benefit_labor_consultant,
        "annual_gross_benefit_wan": annual_gross_benefit,
        "annual_opex_wan": annual_opex,
        "annual_net_cf_wan": annual_net_cf,
        "capex_wan": capex,
        "tco_3yr_wan": tco_3yr,
        "net_profit_3yr_wan": cumulative_net_profit_3yr,
        "roi_3yr_tco_pct": round(roi_tco_pct, 2),
        "roi_3yr_capex_pct": round(roi_capex_pct, 2),
        "payback_months_exact": round(payback_months, 2),
        "npv_6pct_wan": round(npv_6pct, 2),
        "irr_pct": round(irr_pct, 2),
    }

    return results


# =============================================================================
# PART 2: AUTOMATED DELIVERABLE COMPLIANCE AUDITOR
# =============================================================================

def check_images() -> Dict[str, Any]:
    """Verify diagrams and the 13 current screenshots exist, are non-blank, and high-res."""
    from PIL import Image

    report = {"diagrams": [], "screenshots": [], "all_present_and_valid": True}

    def inspect_set(folder: Path, names: List[str], min_w: int, min_h: int) -> List[Dict[str, Any]]:
        out = []
        for name in names:
            p = folder / name
            if not p.exists():
                out.append({"file": name, "exists": False, "ok": False, "issue": "MISSING"})
                report["all_present_and_valid"] = False
                continue
            size_bytes = p.stat().st_size
            try:
                with Image.open(p) as im:
                    w, h = im.size
                    rgb = im.convert("RGB")
                    extrema = rgb.getextrema()
                    is_blank = all(lo == hi for lo, hi in extrema)
                    ok = (size_bytes > 5000) and (w >= min_w) and (h >= min_h) and (not is_blank)
                    issue = None
                    if is_blank:
                        issue = "BLANK IMAGE"
                    elif w < min_w or h < min_h:
                        issue = f"LOW RES ({w}x{h} < {min_w}x{min_h})"
                    elif size_bytes <= 5000:
                        issue = f"TINY FILE ({size_bytes} B)"
                    if not ok:
                        report["all_present_and_valid"] = False
                    out.append({
                        "file": name,
                        "exists": True,
                        "size_kb": round(size_bytes / 1024.0, 1),
                        "dimensions": f"{w}x{h}",
                        "is_blank": is_blank,
                        "ok": ok,
                        "issue": issue,
                    })
            except Exception as exc:
                report["all_present_and_valid"] = False
                out.append({"file": name, "exists": True, "ok": False, "issue": f"UNREADABLE: {exc}"})
        return out

    report["diagrams"] = inspect_set(ASSETS_DIAGRAMS, EXPECTED_DIAGRAMS, 800, 450)
    report["screenshots"] = inspect_set(ASSETS_SCREENSHOTS, EXPECTED_SCREENSHOTS, 1000, 600)
    return report


def check_docx_compliance(docx_path: Path) -> Dict[str, Any]:
    """Deep XML inspection of .docx against 2027 Official Template (競賽投稿範本_2027.docx)."""
    res: Dict[str, Any] = {
        "path": docx_path.name,
        "exists": docx_path.exists(),
        "ok": False,
        "sections": [],
        "section_numbering_ok": False,
        "official_headings": {},
        "abstract_check": {},
        "typography": {},
        "apa7_references_check": {},
        "embedded_media_count": 0,
        "embedded_media_files": [],
        "placeholders_found": [],
        "canonical_numbers_present": {},
        "stale_number_hits": [],
        "word_com_pages": None,
        "issues": [],
    }
    if not docx_path.exists():
        res["issues"].append("DOCX file does not exist")
        return res

    expected_docx_name = "碳鏈智造隊_CarbonLedger_AI-ERP.docx"
    if docx_path.name != expected_docx_name:
        res["issues"].append(f"DOCX filename '{docx_path.name}' != official '{expected_docx_name}'")

    ns = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    }
    W = f"{{{ns['w']}}}"

    with zipfile.ZipFile(docx_path, "r") as zf:
        names = zf.namelist()
        media = [n for n in names if n.startswith("word/media/")]
        res["embedded_media_count"] = len(media)
        res["embedded_media_files"] = sorted(media)
        image_hashes = {hashlib.sha256(zf.read(name)).digest() for name in media}
        unmatched = []
        for shot in EXPECTED_SCREENSHOTS:
            source = ASSETS_SCREENSHOTS / shot
            if not source.is_file() or hashlib.sha256(source.read_bytes()).digest() not in image_hashes:
                unmatched.append(shot)
        res["unmatched_screenshots"] = unmatched
        if unmatched:
            res["issues"].append(f"截圖遺漏或與目前檔案不一致：{unmatched}")

        doc_xml = ET.fromstring(zf.read("word/document.xml"))
        styles_xml = ET.fromstring(zf.read("word/styles.xml")) if "word/styles.xml" in names else None

        # Word often splits brackets and instructions into separate runs.
        cover = {}
        for row in doc_xml.findall(".//w:tbl/w:tr", ns):
            cells = ["".join(t.text or "" for t in c.findall(".//w:t", ns)).strip()
                     for c in row.findall("w:tc", ns)]
            if len(cells) == 2 and cells[0] in ("團隊名稱", "學校系所", "指導教師", "團隊成員"):
                cover.setdefault(cells[0], cells[1])
        # Keep personal data out of the audit logs.
        missing = [label for label in ("團隊名稱", "學校系所", "指導教師", "團隊成員")
                   if not cover.get(label) or re.search(r"[［\[]\s*請|待補|匿名", cover[label])]
        res["missing_cover_fields"] = missing
        if missing:
            res["issues"].append("封面待填：" + "、".join(missing))

        # 1. Sections, Page Size (A4), Margins (2.0 cm), and 3-section Page Numbering
        def twips_to_cm(val: Optional[str]) -> Optional[float]:
            if val is None:
                return None
            return round(int(val) / 566.929133858, 3)

        sect_prs = doc_xml.findall(".//w:sectPr", ns)
        pg_num_fmts = []
        for idx, spr in enumerate(sect_prs, start=1):
            pgSz = spr.find("w:pgSz", ns)
            pgMar = spr.find("w:pgMar", ns)
            pgNum = spr.find("w:pgNumType", ns)
            w_cm = twips_to_cm(pgSz.attrib.get(f"{W}w")) if pgSz is not None else None
            h_cm = twips_to_cm(pgSz.attrib.get(f"{W}h")) if pgSz is not None else None
            top_cm = twips_to_cm(pgMar.attrib.get(f"{W}top")) if pgMar is not None else None
            bot_cm = twips_to_cm(pgMar.attrib.get(f"{W}bottom")) if pgMar is not None else None
            left_cm = twips_to_cm(pgMar.attrib.get(f"{W}left")) if pgMar is not None else None
            right_cm = twips_to_cm(pgMar.attrib.get(f"{W}right")) if pgMar is not None else None
            fmt = pgNum.attrib.get(f"{W}fmt") if pgNum is not None else None
            start_num = pgNum.attrib.get(f"{W}start") if pgNum is not None else None
            pg_num_fmts.append((fmt, start_num))

            a4_ok = (w_cm is not None and abs(w_cm - 21.0) <= 0.15) and (h_cm is not None and abs(h_cm - 29.7) <= 0.15)
            margins_ok = all(
                m is not None and abs(m - 2.0) <= 0.05
                for m in [top_cm, bot_cm, left_cm, right_cm]
            )
            res["sections"].append({
                "section": idx,
                "width_cm": w_cm,
                "height_cm": h_cm,
                "a4_portrait_ok": a4_ok,
                "margins_cm": {"top": top_cm, "bottom": bot_cm, "left": left_cm, "right": right_cm},
                "margins_2cm_ok": margins_ok,
                "pgNumFmt": fmt,
                "pgNumStart": start_num,
            })
            if not a4_ok:
                res["issues"].append(f"Section {idx} not A4 portrait ({w_cm}x{h_cm} cm)")
            if not margins_ok:
                res["issues"].append(f"Section {idx} margins deviate from 2.0±0.05 cm: {top_cm}/{bot_cm}/{left_cm}/{right_cm}")

        # Check 3-section structure: Section 2 lowerRoman, Section 3 decimal start=1
        has_lower_roman = any(fmt == "lowerRoman" for fmt, _ in pg_num_fmts)
        has_decimal_start1 = any((fmt in (None, "decimal") and st == "1") for fmt, st in pg_num_fmts[2:]) if len(pg_num_fmts) >= 3 else False
        res["section_numbering_ok"] = (len(sect_prs) >= 3) and has_lower_roman and has_decimal_start1
        if len(sect_prs) < 3:
            res["issues"].append(f"Expected >= 3 sections (Cover / Abstract+TOC / Body), found {len(sect_prs)}")
        else:
            if not has_lower_roman:
                res["issues"].append("Section 2 (Abstract/TOC) missing lowerRoman page numbering (i, ii...)")
            if not has_decimal_start1:
                res["issues"].append("Section 3 (Main Body) missing decimal page numbering starting at 1")

        # 2. Style definitions with proper OOXML inheritance (docDefaults -> style matched by w:name, since CJK Word renames styleId to 'a1'/'1'/'21'/'31')
        doc_def_fonts: Dict[str, str] = {}
        doc_def_sz_pt: Optional[float] = None
        doc_def_line_spacing: Optional[float] = None
        style_info: Dict[str, Dict[str, Any]] = {}
        if styles_xml is not None:
            dd = styles_xml.find("w:docDefaults", ns)
            if dd is not None:
                rPrD = dd.find(".//w:rPrDefault/w:rPr", ns)
                if rPrD is not None:
                    rf = rPrD.find("w:rFonts", ns)
                    if rf is not None:
                        doc_def_fonts = {k.split("}")[-1]: v for k, v in rf.attrib.items()}
                    sz = rPrD.find("w:sz", ns)
                    if sz is not None:
                        doc_def_sz_pt = int(sz.attrib[f"{W}val"]) / 2.0
                pPrD = dd.find(".//w:pPrDefault/w:pPr", ns)
                if pPrD is not None:
                    sp = pPrD.find("w:spacing", ns)
                    if sp is not None and f"{W}line" in sp.attrib and sp.attrib.get(f"{W}lineRule", "auto") == "auto":
                        doc_def_line_spacing = round(int(sp.attrib[f"{W}line"]) / 240.0, 3)

            target_names = {"normal": "Normal", "heading 1": "Heading1", "heading 2": "Heading2", "heading 3": "Heading3"}
            for st in styles_xml.findall("w:style", ns):
                name_el = st.find("w:name", ns)
                raw_name = (name_el.attrib.get(f"{W}val", "") if name_el is not None else "").lower()
                sid = st.attrib.get(f"{W}styleId", "")
                canon_key = target_names.get(raw_name) or (sid if sid in {"Normal", "Heading1", "Heading2", "Heading3"} else None)
                if canon_key:
                    info: Dict[str, Any] = {
                        "styleId": sid,
                        "fonts": dict(doc_def_fonts),
                        "size_pt": doc_def_sz_pt,
                        "line_spacing": doc_def_line_spacing,
                        "bold": False,
                    }
                    rPr = st.find("w:rPr", ns)
                    if rPr is not None:
                        rf = rPr.find("w:rFonts", ns)
                        if rf is not None:
                            info["fonts"].update({k.split("}")[-1]: v for k, v in rf.attrib.items()})
                        sz = rPr.find("w:sz", ns)
                        if sz is not None:
                            info["size_pt"] = int(sz.attrib[f"{W}val"]) / 2.0
                        if rPr.find("w:b", ns) is not None:
                            info["bold"] = True
                    pPr = st.find("w:pPr", ns)
                    if pPr is not None:
                        sp = pPr.find("w:spacing", ns)
                        if sp is not None and f"{W}line" in sp.attrib and sp.attrib.get(f"{W}lineRule", "auto") == "auto":
                            info["line_spacing"] = round(int(sp.attrib[f"{W}line"]) / 240.0, 3)
                        jc = pPr.find("w:jc", ns)
                        if jc is not None:
                            info["align"] = jc.attrib.get(f"{W}val")
                    style_info[canon_key] = info
            # Heading3 inherits Normal size_pt (12pt) if not explicitly overridden
            if "Heading3" in style_info and "Normal" in style_info:
                if style_info["Heading3"].get("size_pt") == doc_def_sz_pt and style_info["Normal"].get("size_pt") == 12.0:
                    style_info["Heading3"]["size_pt"] = 12.0

        # 3. Walk all body paragraphs for headings, abstract, typography, references, and full text
        body_east_asia = set()
        body_ascii = set()
        body_sizes_pt = set()
        body_spacings = set()
        body_justified_count = 0
        body_indented_count = 0
        body_para_count = 0

        h1_texts: List[str] = []
        h2_texts: List[str] = []
        full_text_chunks: List[str] = []

        in_abstract = False
        abstract_paras: List[str] = []
        keywords_line = ""

        in_references = False
        ref_entries: List[Dict[str, Any]] = []

        for p in doc_xml.findall(".//w:body/w:p", ns):
            p_text = "".join(t.text or "" for t in p.findall(".//w:t", ns)).strip()
            full_text_chunks.append(p_text)
            pPr = p.find("w:pPr", ns)
            pStyle = ""
            line_mult = None
            align_val = None
            first_line_twips = None
            first_line_chars = None
            hanging_twips = None

            if pPr is not None:
                ps = pPr.find("w:pStyle", ns)
                if ps is not None:
                    pStyle = ps.attrib.get(f"{W}val", "")
                sp = pPr.find("w:spacing", ns)
                if sp is not None and f"{W}line" in sp.attrib:
                    if sp.attrib.get(f"{W}lineRule", "auto") == "auto":
                        line_mult = round(int(sp.attrib[f"{W}line"]) / 240.0, 2)
                jc = pPr.find("w:jc", ns)
                if jc is not None:
                    align_val = jc.attrib.get(f"{W}val")
                ind = pPr.find("w:ind", ns)
                if ind is not None:
                    if f"{W}firstLine" in ind.attrib:
                        first_line_twips = int(ind.attrib[f"{W}firstLine"])
                    if f"{W}firstLineChars" in ind.attrib:
                        first_line_chars = int(ind.attrib[f"{W}firstLineChars"])
                    if f"{W}hanging" in ind.attrib:
                        hanging_twips = int(ind.attrib[f"{W}hanging"])

            norm_no_space = re.sub(r"\s+", "", p_text)

            # Track headings
            if pStyle in {"Heading1", "1"} or p_text in OFFICIAL_H1_TITLES:
                if p_text:
                    h1_texts.append(p_text)
                if norm_no_space == "參考文獻":
                    in_references = True
                    in_abstract = False
                elif in_abstract:
                    in_abstract = False
            elif pStyle in {"Heading2", "2"} or p_text in OFFICIAL_CH5_H2_TITLES:
                if p_text:
                    h2_texts.append(p_text)

            # Track Abstract section
            if norm_no_space == "摘要" and not in_references:
                in_abstract = True
                continue
            if in_abstract:
                if norm_no_space == "目錄" or p_text.startswith("一、"):
                    in_abstract = False
                elif p_text.startswith("關鍵字"):
                    keywords_line = p_text
                    in_abstract = False
                elif p_text:
                    abstract_paras.append(p_text)

            # Track References entries
            if in_references and p_text and norm_no_space != "參考文獻":
                # Skip sub-headers like "一、中文文獻" if any
                if not re.match(r"^[一二三]、(中文|英文)文獻", p_text):
                    ref_entries.append({
                        "text": p_text,
                        "hanging_cm": round(hanging_twips / 566.929133858, 2) if hanging_twips else 0.0,
                        "line_spacing": line_mult,
                        "numbered": bool(re.match(r"^(\[\d+\]|\d+\.|\[[CE]\d+\])", p_text)),
                        "url_trailing_dot": bool(re.search(r"https?://\S+\.\s*$", p_text)),
                    })

            # Body typography sampling (main body prose only)
            is_special = (
                (pStyle and any(k in pStyle for k in ["Heading", "Title", "TOC", "Caption"]))
                or in_references
                or norm_no_space in {"摘要", "目錄", "競賽作品投稿書", ""}
                or p_text.startswith("圖 ")
                or p_text.startswith("圖") and "資料來源" in p_text
                or p_text.startswith("表 ")
                or p_text.startswith("關鍵字")
            )
            if not is_special and len(p_text) >= 40:
                body_para_count += 1
                if line_mult is not None:
                    body_spacings.add(line_mult)
                if align_val == "both" or style_info.get("Normal", {}).get("align") == "both":
                    body_justified_count += 1
                if (first_line_twips and first_line_twips >= 400) or (first_line_chars and first_line_chars >= 180):
                    body_indented_count += 1
                for r in p.findall("w:r", ns):
                    rPr = r.find("w:rPr", ns)
                    if rPr is not None:
                        rf = rPr.find("w:rFonts", ns)
                        if rf is not None:
                            ea = rf.attrib.get(f"{W}eastAsia")
                            asc = rf.attrib.get(f"{W}ascii")
                            if ea:
                                body_east_asia.add(ea)
                            if asc:
                                body_ascii.add(asc)
                        sz = rPr.find("w:sz", ns)
                        if sz is not None:
                            body_sizes_pt.add(int(sz.attrib[f"{W}val"]) / 2.0)

        # Include table text for placeholder & number checks
        for cell in doc_xml.findall(".//w:tbl//w:tc", ns):
            full_text_chunks.append("".join(t.text or "" for t in cell.findall(".//w:t", ns)))
        full_text = "\n".join(full_text_chunks)

        # Official Headings check
        missing_h1 = [h for h in OFFICIAL_H1_TITLES if h not in h1_texts]
        missing_h2 = [h for h in OFFICIAL_CH5_H2_TITLES if h not in h2_texts]
        res["official_headings"] = {
            "h1_found": h1_texts,
            "missing_h1": missing_h1,
            "ch5_h2_missing": missing_h2,
            "ok": (len(missing_h1) == 0 and len(missing_h2) == 0),
        }
        if missing_h1:
            res["issues"].append(f"Missing official Heading 1 titles: {missing_h1}")
        if missing_h2:
            res["issues"].append(f"Missing official Chapter 5 Heading 2 titles: {missing_h2}")

        # Abstract word count & keywords check
        abs_text = "".join(abstract_paras)
        abs_char_count = len(re.sub(r"\s+", "", abs_text))
        kw_has_dunhao = "、" in keywords_line
        abs_len_ok = 200 <= abs_char_count <= 350
        res["abstract_check"] = {
            "char_count": abs_char_count,
            "recommended_range": "200-350 chars",
            "len_ok": abs_len_ok,
            "keywords_line": keywords_line,
            "keywords_dunhao_ok": kw_has_dunhao,
        }
        if not abs_len_ok:
            res["issues"].append(f"Abstract char count ({abs_char_count}) outside official 200-350 char guidance")
        if not kw_has_dunhao:
            res["issues"].append("Abstract keywords line missing '、' (頓號) separator")

        # APA 7th References check (2027 official template: no numbering, hanging 1.27cm, 2.0x spacing, no dot after URL/DOI)
        ref_count = len(ref_entries)
        numbered_refs = sum(1 for r in ref_entries if r["numbered"])
        dot_url_refs = sum(1 for r in ref_entries if r["url_trailing_dot"])
        hanging_ok_refs = sum(1 for r in ref_entries if 1.15 <= r["hanging_cm"] <= 1.40)
        double_spaced_refs = sum(1 for r in ref_entries if r["line_spacing"] is not None and abs(r["line_spacing"] - 2.0) <= 0.05)
        res["apa7_references_check"] = {
            "entry_count": ref_count,
            "numbered_violations": numbered_refs,
            "url_trailing_dot_violations": dot_url_refs,
            "hanging_1_27cm_count": hanging_ok_refs,
            "double_spaced_2x_count": double_spaced_refs,
        }
        if ref_count < 16:
            res["issues"].append(f"Only {ref_count} references detected under 參考文獻 (expected >= 16)")
        if numbered_refs > 0:
            res["issues"].append(f"{numbered_refs} reference entries have numeric numbering (2027 template forbids numbering!)")
        if dot_url_refs > 0:
            res["issues"].append(f"{dot_url_refs} reference entries have trailing period after URL/DOI")
        if ref_count > 0 and hanging_ok_refs < ref_count * 0.8:
            res["issues"].append(f"References hanging indent 1.27 cm only on {hanging_ok_refs}/{ref_count} entries")
        if ref_count > 0 and double_spaced_refs < ref_count * 0.8:
            res["issues"].append(f"References 2.0x double line spacing only on {double_spaced_refs}/{ref_count} entries")

        # Placeholder check
        for pat in FORBIDDEN_PLACEHOLDERS:
            matches = re.findall(pat, full_text)
            if matches:
                res["placeholders_found"].append({"pattern": pat, "count": len(matches)})
                res["issues"].append(f"Forbidden placeholder found: {pat} ({len(matches)}x)")

        # Stale numbers check
        stale_hits = []
        for stale_pat, label in [
            (r"3,120|3120", "old_3120_tco2e"),
            (r"247\.5%", "old_247.5pct_roi"),
            (r"928\s*萬", "old_928wan_full_cbam"),
            (r"29\.4%", "old_29.4pct_mrp"),
        ]:
            m = re.findall(stale_pat, full_text)
            if m:
                stale_hits.append({"label": label, "count": len(m)})
        res["stale_number_hits"] = stale_hits
        if stale_hits:
            res["issues"].append(f"Stale unaligned numbers detected in DOCX: {stale_hits}")

        # Canonical numbers presence check
        canonical_checks = {
            "5194.98_or_5195": bool(re.search(r"5,194\.98|5,195|5194\.98|5195", full_text)),
            "export_weighted_margins": all(v in full_text for v in ("14.54%", "17.12%", "18.49%")),
            "annual_lot_margins": all(v in full_text for v in ("17.48%", "18.64%")),
            "milp_budget_case": all(v in full_text for v in ("2,592", "2,989,980", "4,103.038")),
            "roi_sensitivity": all(v in full_text for v in ("−27.34%", "45.31%", "252.34%")),
            "roi_252.3": bool(re.search(r"252\.3", full_text)),
            "npv_837": bool(re.search(r"837", full_text)),
            "payback_7.15_or_7.2": bool(re.search(r"7\.15|7\.2", full_text)),
            "tw_fee_210_70_35": all(bool(re.search(p, full_text)) for p in [r"210", r"70", r"35"]),
            "tw_fee_hcl_64_32": all(bool(re.search(p, full_text)) for p in [r"64", r"32"]),
            "ef_0474": bool(re.search(r"0\.474", full_text)),
            "ef_0466": bool(re.search(r"0\.466", full_text)),
        }
        res["canonical_numbers_present"] = canonical_checks
        missing_canon = [k for k, v in canonical_checks.items() if not v]
        if missing_canon:
            res["issues"].append(f"Missing expected canonical numbers in DOCX: {missing_canon}")

        # Typography evaluation
        norm_st = style_info.get("Normal", {})
        normal_fonts = norm_st.get("fonts", {})
        normal_sz_pt = norm_st.get("size_pt")
        normal_line_spacing = norm_st.get("line_spacing")
        ea_valid = {"標楷體", "DFKai-SB"}
        font_ea_ok = (normal_fonts.get("eastAsia") in ea_valid) or bool(body_east_asia & ea_valid)
        font_asc_ok = (normal_fonts.get("ascii") == "Times New Roman") or ("Times New Roman" in body_ascii)
        size_12_ok = (normal_sz_pt == 12.0) or (12.0 in body_sizes_pt)
        spacing_115_ok = (
            (normal_line_spacing is not None and abs(normal_line_spacing - 1.15) <= 0.03)
            or any(abs(s - 1.15) <= 0.03 for s in body_spacings)
        )
        justify_ratio = round(body_justified_count / body_para_count, 2) if body_para_count else 0.0
        indent_ratio = round(body_indented_count / body_para_count, 2) if body_para_count else 0.0

        res["typography"] = {
            "styles_summary": style_info,
            "body_east_asia_fonts_seen": sorted(body_east_asia),
            "body_ascii_fonts_seen": sorted(body_ascii),
            "body_sizes_pt_seen": sorted(body_sizes_pt),
            "body_line_spacings_seen": sorted(body_spacings),
            "body_prose_sampled": body_para_count,
            "body_justified_ratio": justify_ratio,
            "body_first_line_indent_ratio": indent_ratio,
            "east_asia_dfkai_ok": font_ea_ok,
            "ascii_tnr_ok": font_asc_ok,
            "size_12pt_ok": size_12_ok,
            "line_spacing_115_ok": spacing_115_ok,
        }
        if not font_ea_ok:
            res["issues"].append(f"Chinese font not DFKai-SB/標楷體 (normal={normal_fonts.get('eastAsia')}, body={body_east_asia})")
        if not font_asc_ok:
            res["issues"].append(f"English font not Times New Roman (normal={normal_fonts.get('ascii')}, body={body_ascii})")
        if not size_12_ok:
            res["issues"].append(f"Body font size 12pt not detected (normal={normal_sz_pt}, body={body_sizes_pt})")
        if not spacing_115_ok:
            res["issues"].append(f"1.15 line spacing not detected (normal={normal_line_spacing}, body={body_spacings})")
        if body_para_count > 0 and justify_ratio < 0.7:
            res["issues"].append(f"Body prose JUSTIFY alignment ratio low ({justify_ratio*100:.0f}%)")
        if body_para_count > 0 and indent_ratio < 0.5:
            res["issues"].append(f"Body prose 2-char first-line indent ratio low ({indent_ratio*100:.0f}%)")


    # 4. Word COM exact page count
    try:
        import win32com.client  # type: ignore
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        try:
            doc = word.Documents.Open(str(docx_path), ReadOnly=True, ConfirmConversions=False)
            doc.Repaginate()
            pages = int(doc.ComputeStatistics(2))  # wdStatisticPages = 2
            res["word_com_pages"] = pages
            doc.Close(False)
            if pages > 30:
                res["issues"].append(f"DOCX page count {pages} exceeds 30-page hard limit!")
        finally:
            word.Quit()
    except Exception as exc:
        res["word_com_error"] = str(exc)
        with zipfile.ZipFile(docx_path) as zf:
            if "docProps/app.xml" in zf.namelist():
                cached = ET.fromstring(zf.read("docProps/app.xml")).findtext("{*}Pages")
                if cached and cached.isdigit():
                    res["cached_pages"] = int(cached)
        res["issues"].append("無法使用 Word 重新分頁。快取頁數僅供參考，請安裝 Word 與 pywin32 後重驗。")

    res["ok"] = len(res["issues"]) == 0
    return res


def compare_submission_text(docx_path: Path, pdf_path: Path) -> Dict[str, Any]:
    """Compare the ordered text of this project's three-section Word export.

    pypdf reads Word's section numbering before the body. Ignore only layout
    artifacts. Never include personal data or the document text in audit logs.
    """
    from pypdf import PdfReader

    def compact(text):
        return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))

    def word_text(element):
        return compact("".join(node.text or "" for node in element.findall(".//{*}t")))

    with zipfile.ZipFile(docx_path) as zf:
        document = ET.fromstring(zf.read("word/document.xml"))
    original = word_text(document)
    headers = [word_text(row) for row in document.findall(".//{*}tr")
               if row.find("./{*}trPr/{*}tblHeader") is not None]
    exported = ""
    for index, page in enumerate(PdfReader(str(pdf_path)).pages):
        text = compact(page.extract_text() or "")
        if index in (1, 2):
            text = text.removeprefix("i" * index)
            if index == 2:
                text = re.sub(r"\.{3,}", "", text)
        elif index >= 3:
            running = "2027E化系統創意應用競賽—CarbonLedgerAI-ERP競賽作品投稿書"
            text = text.removeprefix(running + str(index - 2))
            for header in headers:
                if header and text.startswith(header) and header in exported:
                    text = text[len(header):]
                    break
        exported += text
    return {"matches": bool(original) and original == exported,
            "docx_chars": len(original), "pdf_chars": len(exported)}


def check_pdf_compliance(pdf_path: Path, expected_pages: Optional[int]) -> Dict[str, Any]:
    """Check PDF exists, page count <= 30, matches DOCX page count, and has no forbidden placeholders."""
    res: Dict[str, Any] = {
        "path": pdf_path.name,
        "exists": pdf_path.exists(),
        "ok": False,
        "pages": None,
        "matches_docx_pages": None,
        "placeholders_found": [],
        "stale_number_hits": [],
        "issues": [],
    }
    if not pdf_path.exists():
        res["issues"].append("PDF file does not exist")
        return res

    expected_pdf_name = "碳鏈智造隊_CarbonLedger_AI-ERP.pdf"
    if pdf_path.name != expected_pdf_name:
        res["issues"].append(f"PDF filename '{pdf_path.name}' != official '{expected_pdf_name}'")

    text_all = ""
    try:
        import fitz  # PyMuPDF
        with fitz.open(pdf_path) as doc:
            res["pages"] = len(doc)
            meta = doc.metadata or {}
            res["metadata"] = {"author": (meta.get("author") or "").strip(), "creator": meta.get("creator", "")}
            text_all = "\n".join(page.get_text("text") for page in doc)
    except ImportError:
        try:
            from pypdf import PdfReader  # type: ignore
            reader = PdfReader(str(pdf_path))
            res["pages"] = len(reader.pages)
            meta = reader.metadata or {}
            res["metadata"] = {"author": str(meta.get("/Author", "") or "").strip()}
            text_all = "\n".join((p.extract_text() or "") for p in reader.pages)
        except Exception as exc:
            # Regex fallback for /Type /Page count in raw PDF bytes
            raw = pdf_path.read_bytes()
            pages_est = len(re.findall(rb"/Type\s*/Page\b(?!s)", raw))
            res["pages"] = pages_est
            res["pdf_parser_note"] = f"Fallback regex page count (no fitz/pypdf: {exc})"
    except Exception as exc:
        res["issues"].append(f"PDF read error: {exc}")
        return res

    if res["pages"] is not None:
        if res["pages"] > 30:
            res["issues"].append(f"PDF page count {res['pages']} exceeds 30-page hard limit!")
        if expected_pages is not None:
            res["matches_docx_pages"] = (res["pages"] == expected_pages)
            if res["pages"] != expected_pages:
                res["issues"].append(f"PDF pages ({res['pages']}) != DOCX pages ({expected_pages})!")

    if not text_all.strip():
        res["issues"].append("無法擷取 PDF 文字，請安裝 pypdf 或 PyMuPDF 並確認檔案可讀。")
    if text_all:
        for pat in FORBIDDEN_PLACEHOLDERS:
            m = re.findall(pat, text_all)
            if m:
                res["placeholders_found"].append({"pattern": pat, "count": len(m)})
                res["issues"].append(f"Forbidden placeholder in PDF: {pat} ({len(m)}x)")
        for stale_pat, label in [
            (r"3,120|3120", "old_3120_tco2e"),
            (r"247\.5%", "old_247.5pct_roi"),
            (r"928\s*萬", "old_928wan_full_cbam"),
            (r"29\.4%", "old_29.4pct_mrp"),
        ]:
            m = re.findall(stale_pat, text_all)
            if m:
                res["stale_number_hits"].append({"label": label, "count": len(m)})
        if res["stale_number_hits"]:
            res["issues"].append(f"Stale unaligned numbers detected in PDF: {res['stale_number_hits']}")

    res["ok"] = len(res["issues"]) == 0
    return res


def check_pptx_compliance(pptx_path: Path) -> Dict[str, Any]:
    """Inspect PPTX slide count, embedded images, speaker notes, placeholders, and stale numbers."""
    res: Dict[str, Any] = {
        "path": pptx_path.name,
        "exists": pptx_path.exists(),
        "ok": False,
        "slide_count": 0,
        "slides_with_notes": 0,
        "embedded_media_count": 0,
        "placeholders_found": [],
        "stale_number_hits": [],
        "issues": [],
    }
    if not pptx_path.exists():
        res["issues"].append("PPTX file does not exist")
        return res

    with zipfile.ZipFile(pptx_path, "r") as zf:
        media = [n for n in zf.namelist() if n.startswith("ppt/media/")]
        res["embedded_media_count"] = len(media)

    try:
        from pptx import Presentation  # type: ignore
        prs = Presentation(str(pptx_path))
        res["slide_count"] = len(prs.slides)
        text_chunks = []
        notes_count = 0
        for s in prs.slides:
            for sh in s.shapes:
                if sh.has_text_frame:
                    text_chunks.append(sh.text_frame.text)
                if sh.has_table:
                    for row in sh.table.rows:
                        for cell in row.cells:
                            text_chunks.append(cell.text)
            if s.has_notes_slide and s.notes_slide.notes_text_frame and s.notes_slide.notes_text_frame.text.strip():
                notes_count += 1
                text_chunks.append(s.notes_slide.notes_text_frame.text)
        res["slides_with_notes"] = notes_count
        full_text = "\n".join(text_chunks)
        for pat in FORBIDDEN_PLACEHOLDERS:
            m = re.findall(pat, full_text)
            if m:
                res["placeholders_found"].append({"pattern": pat, "count": len(m)})
                res["issues"].append(f"Forbidden placeholder in PPTX: {pat} ({len(m)}x)")
        for stale_pat, label in [
            (r"3,120|3120", "old_3120_tco2e"),
            (r"247\.5%", "old_247.5pct_roi"),
            (r"928\s*萬", "old_928wan_full_cbam"),
            (r"29\.4%", "old_29.4pct_mrp"),
        ]:
            m = re.findall(stale_pat, full_text)
            if m:
                res["stale_number_hits"].append({"label": label, "count": len(m)})
        if res["stale_number_hits"]:
            res["issues"].append(f"Stale unaligned numbers detected in PPTX: {res['stale_number_hits']}")
    except Exception as exc:
        res["issues"].append(f"PPTX inspect error: {exc}")

    if res["slide_count"] < 12:
        res["issues"].append(f"PPTX has only {res['slide_count']} slides (expected ~15)")
    if res["embedded_media_count"] < 8:
        res["issues"].append(f"PPTX has only {res['embedded_media_count']} embedded images (expected diagrams + screenshots)")

    res["ok"] = len(res["issues"]) == 0
    return res


def scan_workspace_for_stale_numbers() -> Dict[str, Any]:
    """Scan deliverables + user-facing content for stale draft numbers (excluding self-check assertion lines in build scripts)."""
    targets = [DELIVERABLES_DIR, APP_DIR, ROOT / "charts"]
    exts = {".py", ".js", ".html", ".css", ".json", ".md", ".txt"}
    hits = []
    for base in targets:
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file() and p.suffix.lower() in exts:
                try:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue
                file_hits = {}
                for pat, label in [
                    (r"\b3,120\b|\b3120\b", "old_3120_tco2e"),
                    (r"\b1,810\b", "old_1810_stage1"),
                    (r"\b1,310\b", "old_1310_stage2"),
                    (r"247\.5%", "old_247.5pct_roi"),
                    (r"928\s*萬", "old_928wan_full_cbam"),
                    (r"29\.4%", "old_29.4pct_mrp"),
                ]:
                    m = re.findall(pat, txt)
                    if m:
                        file_hits[label] = len(m)
                if file_hits:
                    hits.append({"file": str(p.relative_to(ROOT)), "hits": file_hits})
    return {"scanned_dirs": [str(t.relative_to(ROOT)) for t in targets], "stale_hits": hits}


def find_deliverable(pattern: str) -> Path:
    if DELIVERABLES_DIR.exists():
        matches = sorted(p for p in DELIVERABLES_DIR.glob(pattern) if not p.name.startswith("~$"))
        if matches:
            return matches[0]
    return DELIVERABLES_DIR / pattern.replace("*", "MISSING")


def write_audit_markdown(math_res: Dict[str, Any], comp_res: Optional[Dict[str, Any]], out_path: Path) -> None:
    lines: List[str] = []
    lines.append("# CarbonLedger AI-ERP 獨立數學模型、法規公式與交付物合規稽核報告")
    lines.append("")
    if comp_res is not None and not comp_res["overall_pass"]:
        lines.append("> **檢查未通過，請勿直接投稿。** 請查看第 3 節，封面資料須由團隊核對。")
        lines.append("")
    lines.append(f"- 稽核時間：`{math_res['timestamp']}`")
    lines.append(f"- 稽核腳本：`validation/verify_math_and_compliance.py`")
    lines.append("")

    # 1. Executive Summary
    lines.append("## 1. 個案數據與情境驗算")
    lines.append("")
    lines.append("整合版的截圖與測試輸出見 [驗算紀錄](proposal-results.json)。主站與年度工作台使用不同情境，請分開比較。")
    lines.append("")
    lines.append("- 主站出口三品項的營收加權毛利率依序為 14.54%、17.12%、18.49%。")
    lines.append("- 年度工作台只換 M12 鋼材批次，單品毛利率由 17.48% 變為 18.64%。")
    lines.append("- 主站列舉 273 組校準情境。年度 MILP 在綠電上限 40% 時列舉 2,592 組，新增預算 300 萬元時選到 2,989,980 元、4,103.038 tCO₂e 的配置。")
    lines.append("")
    cb = math_res["company_baseline"]
    sku_tot = math_res["sku_cbam_model"]["totals"]
    fin = math_res["financial_model"]
    tw = math_res["taiwan_carbon_fee_model"]

    lines.append("### 1.1 組織碳盤查基線（銳鋒精密工業股份有限公司，2026 基準）")
    lines.append(f"- 年營收 NT$8.5 億、員工 185 人、年產量 6,200 噸、歐盟出口佔比 42%（精確等於 `2,604.0 噸`，與 3 支 SKU 加總 `1,450 + 620 + 534 = 2,604 噸` **100% 吻合**）。")
    lines.append(f"- Scope 1 = `{cb['scope1_tco2e']:,.0f}` tCO2e（{cb['scope_shares_pct']['scope1']}%）、Scope 2 = `{cb['scope2_tco2e']:,.0f}` tCO2e（{cb['scope_shares_pct']['scope2']}%）、Scope 3 = `{cb['scope3_tco2e']:,.0f}` tCO2e（{cb['scope_shares_pct']['scope3']}%），總計 = **`{cb['total_org_tco2e']:,.0f}` tCO2e**。")
    lines.append(f"- 單廠 Scope 1+2 = `{cb['scope1_plus_2_tco2e']:,.0f}` tCO2e（未達台灣碳費 25,000 tCO2e 起徵門檻）。")
    lines.append(f"- 台灣電力排碳係數：經濟部能源署 113 年度（2024）為 `0.474 kgCO2e/kWh`（對應年用電量約 `{cb['implied_annual_kwh_at_0474']:,.0f}` 度）；114 年度（2025）最新公告首度分流，總平均 `0.467`、**產業電力排碳係數 `0.466 kgCO2e/kWh`**（套用同用電量則 Scope 2 為 `{cb['scope2_recalc_at_0466_tco2e']:,.2f}` tCO2e）。")
    lines.append("")

    lines.append("### 1.2 三項出口產品碳價情境")
    lines.append("| SKU 編號 | 品名 (CN Code) | 歐盟年銷量 (噸) | 參照值 (t/t) | 個案 BOM (t/t) | 綠色 MRP (t/t) | 預設總排 (tCO2e) | 個案總排 (tCO2e) | 最佳化總排 (tCO2e) | 總減碳量 (tCO2e) | 總降幅 |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in math_res["sku_cbam_model"]["skus"]:
        lines.append(
            f"| {r['sku_id']} | {r['name']} ({r['cn_code']}) | {r['eu_tonnes']:,.0f} | "
            f"{r['ef_default']:.2f} | {r['ef_actual_bom']:.2f} | {r['ef_green_mrp']:.2f} | "
            f"{r['em_default_tco2e']:,.2f} | {r['em_actual_bom_tco2e']:,.2f} | {r['em_green_mrp_tco2e']:,.2f} | "
            f"{r['save_total_mrp_vs_default_tco2e']:,.2f} | -{r['reduction_pct_mrp_vs_def']:.2f}% |"
        )
    lines.append(
        f"| **合計** | **3 支 CBAM 核心產品** | **{math_res['sku_cbam_model']['total_eu_tonnes']:,.0f}** | — | — | — | "
        f"**{sku_tot['em_default_tco2e']:,.2f}** | **{sku_tot['em_actual_bom_tco2e']:,.2f}** | **{sku_tot['em_green_mrp_tco2e']:,.2f}** | "
        f"**{sku_tot['save_total_mrp_vs_default_tco2e']:,.2f}** | **-{sku_tot['reduction_pct_total_mrp_vs_default']:.2f}%** |"
    )
    lines.append("")
    lines.append(f"- 第一階段（個案 BOM 比較參照值）資料基準差額：**`{sku_tot['save_stage1_actual_vs_default_tco2e']:,.2f} tCO2e/年`**（降幅 `-{sku_tot['reduction_pct_stage1']:.2f}%`）。")
    lines.append(f"- 第二階段（綠色 MRP 低碳配置較個案基線差額）：**`{sku_tot['save_stage2_mrp_vs_actual_tco2e']:,.2f} tCO2e/年`**（降幅 `-{sku_tot['reduction_pct_stage2_mrp_vs_actual']:.2f}%`）。")
    lines.append(f"- 情境總差額：**`{sku_tot['save_total_mrp_vs_default_tco2e']:,.2f} tCO2e/年`**（約 `5,195 tCO2e/年`）；以 ETS €85/t × 匯率 35.0（NT$2,975/t）估算，全額碳價差額 **`NT${sku_tot['full_cbam_saving_total_wan']:,.2f} 萬/年`**。")
    lines.append("- 本案使用合成資料和固定碳價，差額不代表法定稅費、查證減量或已實現現金收入。")
    lines.append("")

    lines.append("### 1.3 三年期財務模型（樂觀假設，單位為新台幣萬元）")
    lines.append(f"- 初期建置投資（Year 0 CapEx）：**NT${fin['capex_total_wan']:.0f} 萬**（開發授權 120 + ERP 介接 60 + 電表閘道 35 + 訓練與確信輔導 25）。")
    lines.append(f"- 年維運費（OpEx）：**NT${fin['annual_opex_wan']:.0f} 萬/年**；3 年總持有成本（TCO）= `240 + 48 × 3` = **NT${fin['tco_3yr_wan']:.0f} 萬**。")
    lines.append("- 樂觀假設每年工時與外部服務效益 186 萬元，另有 265 萬元淨效益，合計 451 萬元。兩項均無實績佐證。")
    lines.append("- 年效益改採 93 萬元或 186 萬元，三年 ROI 分別為 −27.34% 或 45.31%。")
    lines.append(f"- 年淨現金流：`451 - 48` = **NT${fin['annual_net_cash_flow_wan']:.0f} 萬/年**；3 年總效益 = **NT${fin['gross_benefit_3yr_wan']:.0f} 萬**；3 年淨現金流入 = **NT${fin['net_cf_inflows_3yr_wan']:.0f} 萬**；3 年累計淨利益 = **NT${fin['cumulative_net_profit_3yr_wan']:.0f} 萬**。")
    lines.append(f"- **3 年期 ROI（TCO 基礎）** = `(1,353 - 384) / 384 = 969 / 384` = **`{fin['roi_tco_based_pct']:.2f}%`（252.3%）**（若以初期投資 NT$240 萬為分母則為 `{fin['roi_capex_based_pct']:.2f}%`）。")
    lines.append(f"- **投資回收期（Payback）** = `240 / 403` = **`{fin['payback_years_exact']:.4f}` 年 = `{fin['payback_months_exact']:.2f}` 個月**（約 7.2 個月 / 0.60 年；6% 折現回收期 `{fin['discounted_payback_months_6pct']:.2f}` 個月）。")
    lines.append(f"- **淨現值 NPV（折現率 6%）** = `-240 + 380.19 + 358.67 + 338.37` = **`NT${fin['npv_6pct_wan']:.2f} 萬`**（NT$837.2 萬）；**IRR** = **`{fin['irr_pct']:.2f}%`**。")
    lines.append("")

    lines.append("### 1.4 台灣碳費情境試算（單廠擴產情境：年排放 32,000 tCO2e）")
    lines.append(f"- 法源依據：{tw['legal_basis']}。")
    lines.append("- 核心公式：`碳費 = (年排放量 E - K) × 排放量調整係數值 × 徵收費率`。")
    lines.append(f"- **關鍵臨界點**：比較一般扣除 `K = 25,000`（`E - 25,000`）與高碳洩漏第一期調整係數 `0.2`（`K = 0`，`0.2E`），交叉臨界點為 **`E = {tw['hcl_vs_k_breakeven_tco2e']:,.0f} tCO2e`**。本情境 `32,000 > 31,250`，採高碳洩漏係數 0.2（收費排放量 6,400 噸）優於一般扣 K（7,000 噸）。")
    lines.append("")
    lines.append("| 費率等級 | 費率 (NT$/t) | 一般事業（扣 K=25,000 → 7,000 噸） | 高碳洩漏第一期（K=0, 係數 0.2 → 6,400 噸） |")
    lines.append("|---|---:|---:|---:|")
    g_cat = tw["general_enterprise_K_25000"]
    h_cat = tw["high_carbon_leakage_K_0_factor_02"]
    lines.append(f"| 一般費率 | 300 | NT${g_cat['general']['fee_wan']:.1f} 萬 | NT${h_cat['general']['fee_wan']:.1f} 萬* |")
    lines.append(f"| 優惠費率 B 級（技術標竿） | 100 | NT${g_cat['preferential_B']['fee_wan']:.1f} 萬 | NT${h_cat['preferential_B']['fee_wan']:.1f} 萬 |")
    lines.append(f"| 優惠費率 A 級（行業別削減） | 50 | NT${g_cat['preferential_A']['fee_wan']:.1f} 萬 | NT${h_cat['preferential_A']['fee_wan']:.1f} 萬 |")
    lines.append("")
    lines.append("> `*` 註：依《碳費收費辦法》第 6 條，高碳洩漏風險事業須檢具並經核定「自主減量計畫」始適用排放量調整係數 0.2（不適用 K=2.5 萬噸免徵額），優惠費率 B（64 萬）或 A（32 萬）須另核對資格。")
    lines.append("")

    if math_res["discrepancies_detected"]:
        lines.append("## 2. 第一性原理稽核發現之原始草稿算術偏差（已通知全隊修正）")
        for d in math_res["discrepancies_detected"]:
            lines.append(f"- **[{d['id']} | {d['severity']}] {d['item']}**")
            lines.append(f"  - 原草稿值：{d['brief_draft_value']}")
            lines.append(f"  - 精確核算值：{d['exact_calculated_value']}")
            lines.append(f"  - 說明：{d['explanation']}")
        lines.append("")

    if comp_res is not None:
        lines.append("## 3. 最終交付物自動化合規稽核結果")
        lines.append("")
        img = comp_res["images"]
        lines.append(f"### 3.1 圖片資源檢查（決賽圖 fig01..06、初賽截圖 ss01..13） — `{'PASS' if img['all_present_and_valid'] else 'FAIL'}`")
        lines.append("| 類別 | 檔名 | 存在 | 尺寸 | 大小 (KB) | 狀態 |")
        lines.append("|---|---|---|---:|---:|---|")
        for cat, key in [("架構分析圖", "diagrams"), ("系統截圖", "screenshots")]:
            for item in img[key]:
                st = "PASS" if item["ok"] else f"FAIL ({item.get('issue')})"
                lines.append(f"| {cat} | {item['file']} | {item['exists']} | {item.get('dimensions', '-')} | {item.get('size_kb', '-')} | {st} |")
        lines.append("")

        dx = comp_res["docx"]
        lines.append(f"### 3.2 初賽 Word 檔（`.docx`）合規檢查 — `{'PASS' if dx['ok'] else 'FAIL'}`")
        lines.append(f"- 檔案：`{dx['path']}`")
        if "cached_pages" in dx:
            lines.append(f"- Word 快取頁數為 {dx['cached_pages']}，未重新分頁。")
        lines.append(f"- Word COM 精確總頁數：`{dx['word_com_pages']}` 頁（規範：≤ 30 頁）")
        lines.append(f"- 內嵌圖片數量：`{dx['embedded_media_count']}` 張（逐張比對 13 個原始截圖檔）")
        lines.append(f"- 區段版面配置與三段頁碼：`section_numbering_ok={dx.get('section_numbering_ok')}`；`{json.dumps(dx['sections'], ensure_ascii=False)}`")
        lines.append(f"- 官方 7 大章節＋第 5 章 4 次標題檢查：`{json.dumps(dx.get('official_headings', {}), ensure_ascii=False)}`")
        lines.append(f"- 摘要字數與關鍵字檢查：`{json.dumps(dx.get('abstract_check', {}), ensure_ascii=False)}`")
        lines.append(f"- 字型、行距、左右對齊與首行縮排：`{json.dumps(dx['typography'], ensure_ascii=False)}`")
        lines.append(f"- APA7 參考文獻檢查（無編號/1.27cm/雙倍行距/URL無句點）：`{json.dumps(dx.get('apa7_references_check', {}), ensure_ascii=False)}`")
        lines.append(f"- 關鍵精算數值存在檢查：`{json.dumps(dx.get('canonical_numbers_present', {}), ensure_ascii=False)}`")
        lines.append(f"- 殘留佔位符：`{dx['placeholders_found']}`；舊版未對齊數字：`{dx.get('stale_number_hits', [])}`")
        if dx["issues"]:
            lines.append("- 發現問題：")
            for iss in dx["issues"]:
                lines.append(f"  - ❌ {iss}")
        lines.append("")

        pdf = comp_res["pdf"]
        lines.append(f"### 3.3 初賽 PDF 檔（`.pdf`）一致性檢查 — `{'PASS' if pdf['ok'] else 'FAIL'}`")
        lines.append(f"- 檔案：`{pdf['path']}`")
        lines.append(f"- PDF 總頁數：`{pdf['pages']}` 頁；與 DOCX 頁數完全一致：`{pdf['matches_docx_pages']}`")
        lines.append(f"- Word 與 PDF 正規化文字比對（不含圖片）：`{json.dumps(pdf.get('text_comparison', {}), ensure_ascii=False)}`")
        lines.append(f"- 殘留佔位符：`{pdf['placeholders_found']}`；舊版未對齊數字：`{pdf.get('stale_number_hits', [])}`")
        if pdf["issues"]:
            lines.append("- 發現問題：")
            for iss in pdf["issues"]:
                lines.append(f"  - ❌ {iss}")
        lines.append("")

        ppt = comp_res["pptx"]
        lines.append(f"### 3.4 決賽簡報（`.pptx`）檢查 — `{'PASS' if ppt['ok'] else 'FAIL'}`")
        lines.append(f"- 檔案：`{ppt['path']}`")
        lines.append(f"- 投影片頁數：`{ppt['slide_count']}` 頁；含講者備忘稿頁數：`{ppt['slides_with_notes']}` 頁；內嵌媒體數：`{ppt['embedded_media_count']}`")
        lines.append(f"- 殘留佔位符：`{ppt['placeholders_found']}`；舊版未對齊數字：`{ppt.get('stale_number_hits', [])}`")
        if ppt["issues"]:
            lines.append("- 發現問題：")
            for iss in ppt["issues"]:
                lines.append(f"  - ❌ {iss}")
        lines.append("")

        ws_scan = comp_res["workspace_stale_scan"]
        lines.append(f"### 3.5 應用程式、圖表及交付目錄文字檔的舊數字掃描 — `{'PASS' if not ws_scan['stale_hits'] else 'WARNING'}`")
        if not ws_scan["stale_hits"]:
            lines.append("- ✅ 已掃描範圍（app/、charts/、deliverables/）零舊版未對齊數字（3,120 / 247.5% 等）殘留！")
        else:
            for h in ws_scan["stale_hits"]:
                lines.append(f"- ⚠️ `{h['file']}`：{h['hits']}")
        lines.append("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="CarbonLedger AI-ERP Math & Compliance Auditor")
    parser.add_argument("--math-only", action="store_true", help="Run only first-principles math & regulatory verification")
    parser.add_argument("--full", action="store_true", help="Run full math + deliverable compliance audit")
    parser.add_argument("--submission-dir", type=Path, default=DELIVERABLES_DIR,
                        help="Directory containing the preliminary DOCX and PDF")
    parser.add_argument("--output-dir", type=Path, default=VALIDATION_DIR)
    args = parser.parse_args()
    output = args.output_dir.resolve()

    output.mkdir(parents=True, exist_ok=True)
    math_res = run_math_and_regulatory_verification()
    (output / "math_verification.json").write_text(
        json.dumps(math_res, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("=== MATH & REGULATORY VERIFICATION COMPLETE ===")
    print(json.dumps(math_res["canonical_baseline_summary"], ensure_ascii=False, indent=2))
    print(f"Discrepancies detected vs initial draft: {len(math_res['discrepancies_detected'])}")
    for d in math_res["discrepancies_detected"]:
        print(f"  [{d['id']}] {d['item']}: draft={d['brief_draft_value']} => exact={d['exact_calculated_value']}")

    comp_res: Optional[Dict[str, Any]] = None
    if args.full or (not args.math_only):
        base = args.submission_dir.resolve() / "碳鏈智造隊_CarbonLedger_AI-ERP"
        docx_path = base.with_suffix(".docx")
        pdf_path = base.with_suffix(".pdf")
        pptx_path = find_deliverable("*.pptx")

        img_res = check_images()
        docx_res = check_docx_compliance(docx_path)
        pdf_res = check_pdf_compliance(pdf_path, docx_res.get("word_com_pages"))
        if docx_path.exists() and pdf_path.exists():
            try:
                comparison = compare_submission_text(docx_path, pdf_path)
                pdf_res["text_comparison"] = comparison
                if not comparison["matches"]:
                    pdf_res["issues"].append("Word 與 PDF 文字比對有差異，請核對排版或內容。")
            except Exception as exc:
                pdf_res["issues"].append(f"無法比對兩份檔案文字，請確認已安裝 pypdf ({type(exc).__name__})")
            pdf_res["ok"] = not pdf_res["issues"]
        for ext, check in [("docx", docx_res), ("pdf", pdf_res)]:
            files = [p for p in base.parent.glob(f"*.{ext}") if not p.name.startswith("~$")]
            if len(files) != 1:
                check["issues"].append(f"投稿資料夾應恰有一份 {ext}，目前有 {len(files)} 份")
                check["ok"] = False
        pptx_res = check_pptx_compliance(pptx_path)
        ws_scan = scan_workspace_for_stale_numbers()

        comp_res = {
            "images": img_res,
            "docx": docx_res,
            "pdf": pdf_res,
            "pptx": pptx_res,
            "workspace_stale_scan": ws_scan,
            "overall_pass": (
                img_res["all_present_and_valid"]
                and docx_res["ok"]
                and pdf_res["ok"]
                and pptx_res["ok"]
                and len(ws_scan["stale_hits"]) == 0
            ),
        }
        (output / "compliance_audit.json").write_text(
            json.dumps(comp_res, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print("\n=== DELIVERABLE COMPLIANCE SUMMARY ===")
        print(f"Images (6 diagrams + 13 screenshots): {'PASS' if img_res['all_present_and_valid'] else 'FAIL'}")
        print(f"DOCX: {'PASS' if docx_res['ok'] else 'FAIL'} (pages={docx_res.get('word_com_pages')}, media={docx_res.get('embedded_media_count')}, issues={docx_res.get('issues')})")
        print(f"PDF:  {'PASS' if pdf_res['ok'] else 'FAIL'} (pages={pdf_res.get('pages')}, match_docx={pdf_res.get('matches_docx_pages')}, issues={pdf_res.get('issues')})")
        print(f"PPTX: {'PASS' if pptx_res['ok'] else 'FAIL'} (slides={pptx_res.get('slide_count')}, media={pptx_res.get('embedded_media_count')}, issues={pptx_res.get('issues')})")
        print(f"Stale number scan: {len(ws_scan['stale_hits'])} files with stale hits")

    write_audit_markdown(math_res, comp_res, output / "audit_report.md")
    print(f"\nAudit report written to: {output / 'audit_report.md'}")
    if comp_res is not None:
        return 0 if comp_res["overall_pass"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
