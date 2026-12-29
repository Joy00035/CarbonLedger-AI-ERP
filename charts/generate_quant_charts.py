# -*- coding: utf-8 -*-
"""
CarbonLedger AI-ERP — 2027 E化系統創意應用競賽
高解析度 300 DPI 量化分析圖表生成腳本 (fig05 ~ fig06) — 終極精修版
- 100% 對齊 #12 統一精確數值基準表 (5,194.98 tCO2e / 31.0% / 252.3% ROI / NT$837.2 萬 / IRR 158.2%)
- 關閉 text.parse_math 杜絕 $ 符號觸發 mathtext 導致中文變方塊
- 零文字重疊、零圖例遮擋、McKinsey / IEEE 期刊等級視覺排版
"""
from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator

ROOT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT_DIR / "assets" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0F2C59"
TEAL = "#0D9488"
SLATE = "#334155"
MUTED = "#64748B"
AMBER = "#D97706"
CRIMSON = "#DC2626"
BG_FOG = "#F8FAFC"
BORDER = "#CBD5E1"

# Global matplotlib typography & safety settings
mpl.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Segoe UI", "Arial"]
mpl.rcParams["axes.unicode_minus"] = False
mpl.rcParams["text.parse_math"] = False  # Critical: prevents NT$...NT$ from triggering LaTeX math mode!
mpl.rcParams["figure.dpi"] = 300
mpl.rcParams["savefig.dpi"] = 300


def style_axes(ax):
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.spines["left"].set_linewidth(1.1)
    ax.spines["bottom"].set_linewidth(1.1)
    ax.grid(True, linestyle="--", linewidth=0.65, color="#E2E8F0", alpha=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SLATE, labelsize=10)


# ==============================================================================
# FIG 05: 綠色 MRP 多目標最佳化帕累托前緣圖 + 3 支 SKU 碳足跡對比群組長條圖
# ==============================================================================
def build_fig05():
    fig = plt.figure(figsize=(15.4, 7.2), facecolor=BG_FOG)

    fig.text(
        0.032, 0.946,
        "FIGURE 05 ｜ GREEN-MRP MULTI-OBJECTIVE OPTIMIZATION & SKU CARBON FOOTPRINT",
        fontsize=9.5, fontweight="bold", color=TEAL
    )
    fig.text(
        0.032, 0.903,
        "綠色 MRP 多目標最佳化帕累托前緣與 EU CBAM 代表料號碳足跡對比",
        fontsize=17, fontweight="bold", color=NAVY
    )
    fig.text(
        0.032, 0.868,
        "銳鋒精密工業（基準總碳排 20,950 tCO2e｜EU ETS €85/t）— AI-Green-MRP 達成降碳 31.0% 且採購與碳總成本反降 6.8%",
        fontsize=10.5, color=MUTED, fontweight="medium"
    )
    line = mpl.lines.Line2D([0.032, 0.968], [0.850, 0.850], color=NAVY, linewidth=2.0, transform=fig.transFigure)
    fig.add_artist(line)

    ax1 = fig.add_axes([0.068, 0.140, 0.488, 0.648])
    ax2 = fig.add_axes([0.620, 0.140, 0.348, 0.648])
    style_axes(ax1)
    style_axes(ax2)

    # ---------------- LEFT PANEL: PARETO FRONTIER ----------------
    # Aligned to #12: Baseline (412.5M, 20,950 t) -> AI-Green-MRP Optimum (384.5M [-6.8%], 14,456 t [-31.0%])
    px_ctrl = np.array([378.2, 380.2, 384.5, 394.5, 409.5, 427.5, 448.0])
    py_ctrl = np.array([16620, 15460, 14456, 13560, 12860, 12360, 12050])
    pchip = PchipInterpolator(px_ctrl, py_ctrl)
    px = np.linspace(px_ctrl[0], px_ctrl[-1], 220)
    py = pchip(px)

    # Feasible dominated procurement combinations (kept cleanly out of upper-left legend & callouts)
    rng = np.random.default_rng(2027)
    dom_x = rng.uniform(388, 454, 65)
    dom_y_min = np.interp(dom_x, px, py) + 650
    dom_y = dom_y_min + rng.uniform(250, 6200, 65)
    mask = (
        (dom_y < 21100)
        & ~((dom_x < 406) & (dom_y > 18600))   # Keep upper-left legend zone 100% spotless
        & ~((dom_x > 422) & (dom_y > 19500))   # Keep baseline callout box clean
    )
    ax1.scatter(
        dom_x[mask], dom_y[mask],
        s=34, color="#94A3B8", alpha=0.45, edgecolors="#64748B", linewidths=0.5,
        label="可行採購組合（受支配解）", zorder=2
    )

    ax1.fill_between(px, py, 22600, color=TEAL, alpha=0.05, zorder=1)
    ax1.plot(px, py, color=TEAL, linewidth=3.2, label="帕累托最適前緣（非支配解集）", zorder=4)
    ax1.scatter(px_ctrl, py_ctrl, s=28, color="#FFFFFF", edgecolors=TEAL, linewidths=1.5, zorder=5)

    base_x, base_y = 412.5, 20950.0
    opt_x, opt_y = 384.5, 14456.0
    ext_x, ext_y = 448.0, 12050.0

    ax1.scatter([base_x], [base_y], s=145, marker="D", color=CRIMSON, edgecolors="#FFFFFF", linewidths=1.8, zorder=7,
                label="傳統最低價採購基準點")
    ax1.scatter([opt_x], [opt_y], s=320, marker="*", color=TEAL, edgecolors="#FFFFFF", linewidths=1.6, zorder=8,
                label="AI-Green-MRP 推薦最佳折衷解")
    ax1.scatter([ext_x], [ext_y], s=135, marker="o", color=NAVY, edgecolors="#FFFFFF", linewidths=1.8, zorder=7,
                label="純極低碳極端點")

    # Improvement arrow: Baseline -> AI-Green-MRP
    ax1.annotate(
        "",
        xy=(opt_x + 1.3, opt_y + 420),
        xytext=(base_x - 1.3, base_y - 420),
        arrowprops=dict(arrowstyle="-|>,head_width=0.45,head_length=0.75", color=NAVY, lw=2.1, ls="--"),
        zorder=6
    )
    ax1.text(
        396.8, 17320,
        "降碳 -31.0%\n總成本反降 -6.8%",
        fontsize=9.3, fontweight="bold", color="#FFFFFF", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.42", facecolor=NAVY, edgecolor="#FFFFFF", lw=1.2),
        zorder=9
    )

    # Callout 1: Baseline (top-right, completely inside axes)
    ax1.annotate(
        "傳統最低價採購基準點\n總成本 NT$412.5M｜碳排 20,950 t\n(忽略 CBAM 預設值罰款，落入受支配區)",
        xy=(base_x, base_y),
        xytext=(423.0, 20450),
        fontsize=8.6, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.42", facecolor="#FEF2F2", edgecolor="#F87171", lw=1.1),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.3, connectionstyle="arc3,rad=0.05"),
        zorder=9
    )

    # Callout 2: AI-Green-MRP Optimum (bottom-left open area, zero overlap)
    ax1.annotate(
        "AI-Green-MRP 推薦最佳折衷解 ★\n總成本 NT$384.5M (-6.8%)\n碳排 14,456 t (-31.0%)",
        xy=(opt_x, opt_y),
        xytext=(370.5, 11350),
        fontsize=8.9, fontweight="bold", color="#0F766E",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#F0FDFA", edgecolor=TEAL, lw=1.5),
        arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.6, connectionstyle="arc3,rad=-0.12"),
        zorder=9
    )

    # Callout 3: Extreme Min-Carbon (placed cleanly above-left of extreme point, legend is now upper-left!)
    ax1.annotate(
        "純極低碳極端點\n總成本 NT$448.0M (+8.6%)\n碳排 12,050 t (-42.5%)\n(邊際減碳成本急遽攀升)",
        xy=(ext_x, ext_y),
        xytext=(425.0, 14750),
        fontsize=8.6, fontweight="bold", color=NAVY,
        bbox=dict(boxstyle="round,pad=0.42", facecolor="#EFF6FF", edgecolor="#60A5FA", lw=1.1),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.3, connectionstyle="arc3,rad=0.14"),
        zorder=9
    )

    ax1.set_xlim(366, 466)
    ax1.set_ylim(10400, 22800)
    ax1.set_xlabel("年度採購與碳總成本（NT$ 百萬）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax1.set_ylabel("年度原料與製程碳排放（tCO2e）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax1.set_title("(A) 綠色 MRP 多目標最佳化帕累托前緣", fontsize=12.5, fontweight="bold", color=NAVY, pad=10, loc="left")
    ax1.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{int(v):,}"))
    # Legend placed cleanly in completely open upper-left space!
    ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=8.3, framealpha=0.96)

    # ---------------- RIGHT PANEL: 3 SKUs PCF GROUPED BAR CHART ----------------
    skus = [
        "M12 不鏽鋼螺栓\n(CN 7318 15)\n年銷歐 1,450 噸",
        "6061 鋁合金法蘭\n(CN 7616 99)\n年銷歐 620 噸",
        "S45C 碳鋼螺帽\n(CN 7318 16)\n年銷歐 534 噸"
    ]
    v_def = np.array([2.86, 8.40, 2.45])
    v_mea = np.array([2.14, 6.12, 1.92])
    v_opt = np.array([1.58, 3.85, 1.48])
    drops = [(v_opt[i] - v_def[i]) / v_def[i] * 100 for i in range(3)]  # -44.8%, -54.2%, -39.6%

    x = np.arange(len(skus))
    w = 0.255

    b1 = ax2.bar(x - w, v_def, width=w, color=AMBER, edgecolor="#FFFFFF", linewidth=0.8, label="EU 預設值（未導入）", zorder=3)
    b2 = ax2.bar(x,     v_mea, width=w, color=NAVY,  edgecolor="#FFFFFF", linewidth=0.8, label="多階 BOM 實測值", zorder=3)
    b3 = ax2.bar(x + w, v_opt, width=w, color=TEAL,  edgecolor="#FFFFFF", linewidth=0.8, label="綠色 MRP 最佳化", zorder=3)

    for bars, col in [(b1, "#92400E"), (b2, NAVY), (b3, "#0F766E")]:
        for bar in bars:
            h = bar.get_height()
            ax2.text(
                bar.get_x() + bar.get_width() / 2, h + 0.16,
                f"{h:.2f}", ha="center", va="bottom",
                fontsize=8.8, fontweight="bold", color=col
            )

    for i in range(len(skus)):
        top_y = v_def[i] + 0.88
        ax2.text(
            x[i], top_y,
            f"總降碳 {drops[i]:.1f}%",
            ha="center", va="bottom",
            fontsize=8.6, fontweight="bold", color="#FFFFFF",
            bbox=dict(boxstyle="round,pad=0.30", facecolor=TEAL, edgecolor="none"),
            zorder=5
        )

    ax2.set_xticks(x)
    ax2.set_xticklabels(skus, fontsize=9.2, fontweight="bold", color=SLATE)
    ax2.set_ylim(0, 10.5)
    ax2.set_ylabel("單位產品碳足跡 PCF（tCO2e／噸）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax2.set_title("(B) 三支核心 SKU 產品碳足跡演進對比", fontsize=12.5, fontweight="bold", color=NAVY, pad=10, loc="left")
    ax2.legend(loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=8.8)

    fig.text(
        0.032, 0.024,
        "註：總成本含原料採購、製程能源與 EU CBAM 曝險（ETS €85/t、匯率 35.0）；三支 SKU 年銷歐盟合計 2,604 噸（預設 10,663.3 → 實測 7,922.7 → 最佳化 5,468.3 tCO2e）。",
        fontsize=8.6, color=MUTED
    )
    fig.text(0.968, 0.024, "CarbonLedger AI-ERP 量化分析｜300 DPI", fontsize=8.6, color=MUTED, ha="right")

    out = OUT_DIR / "fig05_pareto_optimization.png"
    fig.savefig(out, dpi=300, facecolor=BG_FOG)
    plt.close(fig)
    print(f"[OK] {out.name}")


# ==============================================================================
# FIG 06: 歐盟 ETS 碳價敏感度分析 + 3 年期財務效益與累積淨現金流圖
# ==============================================================================
def build_fig06():
    fig = plt.figure(figsize=(15.4, 7.2), facecolor=BG_FOG)

    fig.text(
        0.032, 0.946,
        "FIGURE 06 ｜ EU ETS CARBON PRICE SENSITIVITY & 3-YEAR FINANCIAL ROI ASSESSMENT",
        fontsize=9.5, fontweight="bold", color=TEAL
    )
    fig.text(
        0.032, 0.903,
        "歐盟 ETS 碳價敏感度分析與 CarbonLedger AI-ERP 三年期財務效益評估",
        fontsize=17, fontweight="bold", color=NAVY
    )
    fig.text(
        0.032, 0.868,
        "左圖：ETS €60–€150 情境下 CBAM 曝險成本差距（匯率 35.0）｜右圖：初期建置 240 萬、3 年 TCO 384 萬、ROI 252.3%、NPV 837.2 萬",
        fontsize=10.5, color=MUTED, fontweight="medium"
    )
    line = mpl.lines.Line2D([0.032, 0.968], [0.850, 0.850], color=NAVY, linewidth=2.0, transform=fig.transFigure)
    fig.add_artist(line)

    ax1 = fig.add_axes([0.068, 0.140, 0.415, 0.648])
    ax2 = fig.add_axes([0.555, 0.140, 0.413, 0.648])
    style_axes(ax1)
    style_axes(ax2)

    # ---------------- LEFT PANEL: EU ETS SENSITIVITY ----------------
    ets_prices = np.array([60, 75, 85, 100, 120, 150])
    fx = 35.0
    t_def = 1450 * 2.86 + 620 * 8.40 + 534 * 2.45   # 10,663.30 tCO2e
    t_mea = 1450 * 2.14 + 620 * 6.12 + 534 * 1.92   #  7,922.68 tCO2e
    t_opt = 1450 * 1.58 + 620 * 3.85 + 534 * 1.48   #  5,468.32 tCO2e

    c_def = t_def * ets_prices * fx / 1e6  # NT$ Million
    c_mea = t_mea * ets_prices * fx / 1e6
    c_opt = t_opt * ets_prices * fx / 1e6

    ax1.fill_between(ets_prices, c_opt, c_def, color=TEAL, alpha=0.13, label="導入後年度 CBAM 曝險減降空間 (-48.7%)")
    ax1.plot(ets_prices, c_def, color=CRIMSON, lw=2.8, marker="s", markersize=6.5,
             label=f"未導入（EU 預設值，{t_def:,.1f} t）", zorder=5)
    ax1.plot(ets_prices, c_mea, color=NAVY, lw=2.2, ls="--", marker="^", markersize=6.0,
             label=f"僅導入 BOM 實測值（{t_mea:,.1f} t）", zorder=4)
    ax1.plot(ets_prices, c_opt, color=TEAL, lw=2.8, marker="o", markersize=6.5,
             label=f"實測＋綠色 MRP 最佳化（{t_opt:,.1f} t）", zorder=5)

    # Vertical reference line at €85
    ax1.axvline(85, color=AMBER, ls=":", lw=1.8, zorder=2)
    ax1.text(87.0, 4.4, "2026 基準碳價\n€85 / tCO2e", fontsize=8.5, fontweight="bold", color="#B45309",
             bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFBEB", edgecolor="#FBBF24", lw=0.9))

    # Double-headed gap arrow at €85
    ax1.annotate(
        "", xy=(85, c_opt[2] + 0.6), xytext=(85, c_def[2] - 0.6),
        arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.8), zorder=6
    )
    # Place €85 callout cleanly to the right of the €85 vertical line and completely BELOW the dashed navy line
    ax1.annotate(
        "€85 基準年降曝險\nNT$1,545.5 萬 (-48.7%)",
        xy=(85.4, 21.8),
        xytext=(106.5, 11.2),
        fontsize=8.5, fontweight="bold", color=NAVY, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.36", facecolor="#EFF6FF", edgecolor="#60A5FA", lw=1.0),
        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2, connectionstyle="arc3,rad=-0.12"),
        zorder=7
    )

    # Clean endpoint labels at €85 and €150
    ax1.text(83.8, c_def[2] + 1.5, f"{c_def[2]:.2f}M", fontsize=8.4, fontweight="bold", color=CRIMSON, ha="right")
    ax1.text(83.8, c_opt[2] - 2.6, f"{c_opt[2]:.2f}M", fontsize=8.4, fontweight="bold", color="#0F766E", ha="right")

    ax1.text(149.2, c_def[-1] + 1.4, f"{c_def[-1]:.2f}M", fontsize=8.6, fontweight="bold", color=CRIMSON, ha="right")
    ax1.text(149.2, c_opt[-1] - 2.8, f"{c_opt[-1]:.2f}M", fontsize=8.6, fontweight="bold", color="#0F766E", ha="right")

    # Gap callout at €150 (placed neatly inside shaded region between red & navy lines)
    ax1.annotate(
        "", xy=(150, c_opt[-1] + 0.7), xytext=(150, c_def[-1] - 0.7),
        arrowprops=dict(arrowstyle="<->", color=TEAL, lw=1.8), zorder=6
    )
    ax1.text(
        135.5, 43.2,
        "高碳價 (€150) 年降\nNT$2,727.4 萬",
        fontsize=8.5, fontweight="bold", color="#0F766E", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.34", facecolor="#F0FDFA", edgecolor=TEAL, lw=1.0),
        zorder=7
    )

    ax1.set_xticks(ets_prices)
    ax1.set_xticklabels([f"€{p}" for p in ets_prices], fontsize=9.5, fontweight="bold")
    ax1.set_xlim(55, 158)
    ax1.set_ylim(0, 62.5)
    ax1.set_xlabel("歐盟 ETS 碳價情境（€／tCO2e）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax1.set_ylabel("年度 EU CBAM 隱含碳曝險成本（NT$ 百萬）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax1.set_title("(A) 歐盟 ETS 碳價敏感度分析（€60～€150）", fontsize=12.5, fontweight="bold", color=NAVY, pad=10, loc="left")
    ax1.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=8.2, framealpha=0.96)

    # ---------------- RIGHT PANEL: 3-YEAR FINANCIAL ROI & CUMULATIVE CASH FLOW ----------------
    years = np.arange(4)
    labels = ["Year 0\n(系統建置)", "Year 1\n(上線營運)", "Year 2\n(深化擴展)", "Year 3\n(穩態優化)"]

    capex = np.array([-2.40, 0.0, 0.0, 0.0])
    opex = np.array([0.0, -0.48, -0.48, -0.48])
    benefit = np.array([0.0, 4.51, 4.51, 4.51])
    net_cf = capex + opex + benefit           # [-2.40, +4.03, +4.03, +4.03]
    cum_cf = np.cumsum(net_cf)                # [-2.40, +1.63, +5.66, +9.69]

    bw = 0.42
    ax2.bar(years[0], capex[0], width=bw, color=NAVY, edgecolor="#FFFFFF", lw=0.8, label="初期建置投入（-240 萬）", zorder=3)
    ax2.bar(years[1:], benefit[1:], width=bw, color="#5EEAD4", edgecolor=TEAL, lw=1.0, label="年度總效益（+451 萬/年）", zorder=3)
    ax2.bar(years[1:], opex[1:], width=bw, color=AMBER, edgecolor="#FFFFFF", lw=0.8, label="年度系統維運（-48 萬/年）", zorder=3)
    ax2.axhline(0, color=SLATE, lw=1.3, zorder=4)

    ax2.plot(years, cum_cf, color=NAVY, lw=3.0, marker="o", markersize=8.5,
             markerfacecolor=TEAL, markeredgecolor="#FFFFFF", markeredgewidth=1.8,
             label="累積淨現金流（NT$ 百萬）", zorder=6)

    # Zero-overlap labels for cumulative net cash flow points
    ax2.text(0.0, -2.92, "-2.40M\n(-240 萬)", ha="center", va="top", fontsize=8.6, fontweight="bold", color=NAVY)
    ax2.text(
        1.27, 1.38, "+1.63M\n(+163 萬)",
        ha="left", va="center", fontsize=8.5, fontweight="bold", color=NAVY,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.92, lw=0.8),
        zorder=8
    )
    ax2.text(
        1.86, 6.45, "+5.66M\n(+566 萬)",
        ha="right", va="bottom", fontsize=8.7, fontweight="bold", color=NAVY,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="none", alpha=0.8),
        zorder=8
    )
    ax2.text(3.0, 10.22, "+9.69M\n(+969 萬)", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=NAVY)

    # Annual benefit labels inside bars
    for i in [1, 2, 3]:
        ax2.text(years[i], benefit[i] - 0.35, "+4.51M", ha="center", va="top", fontsize=8.1, fontweight="bold", color="#0F766E", zorder=5)

    # Break-even Point marker at x = 2.40 / 4.03 = 0.5955 yr (7.2 months)
    be_x = 2.40 / 4.03
    ax2.scatter([be_x], [0.0], s=140, marker="D", color=CRIMSON, edgecolors="#FFFFFF", linewidths=1.8, zorder=8)
    ax2.annotate(
        "損益平衡點\n7.2 個月回本 (0.60 年)",
        xy=(be_x, 0.0),
        xytext=(0.95, -2.70),
        fontsize=8.8, fontweight="bold", color="#991B1B", ha="center",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FEF2F2", edgecolor="#F87171", lw=1.1),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.5, connectionstyle="arc3,rad=-0.18"),
        zorder=9
    )

    # Executive Financial KPI Summary Box (100% aligned with #12, zero mathtext bugs!)
    kpi_text = (
        "【3 年期核心財務指標（TCO 基礎）】\n"
        "• 初期建置：NT$240 萬｜年維運：NT$48 萬（3 年 TCO 384 萬）\n"
        "• 年總效益：NT$451 萬｜年淨現金流：NT$403 萬\n"
        "• 回收期：7.2 個月｜3 年 ROI：252.3%｜IRR：158.2%\n"
        "• 淨現值 NPV（折現率 6%）：NT$837.2 萬"
    )
    ax2.text(
        0.025, 0.975, kpi_text,
        transform=ax2.transAxes,
        fontsize=8.3, fontweight="bold", color=NAVY, va="top", ha="left",
        linespacing=1.48,
        bbox=dict(boxstyle="round,pad=0.46", facecolor="#F0FDFA", edgecolor=TEAL, lw=1.4),
        zorder=8
    )

    ax2.set_xticks(years)
    ax2.set_xticklabels(labels, fontsize=9.5, fontweight="bold", color=SLATE)
    ax2.set_xlim(-0.55, 3.55)
    ax2.set_ylim(-4.0, 12.6)
    ax2.set_ylabel("金額與累積淨現金流（NT$ 百萬）", fontsize=11, fontweight="bold", color=NAVY, labelpad=8)
    ax2.set_title("(B) 三年期財務效益與累積淨現金流分析", fontsize=12.5, fontweight="bold", color=NAVY, pad=10, loc="left")
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=BORDER, fontsize=8.0, framealpha=0.96)

    fig.text(
        0.032, 0.024,
        "註：左圖為三支納管 SKU 完全退場等效 CBAM 隱含曝險（年避免 5,195.0 tCO2e、€85 基準年降 1,545.5 萬）；右圖年效益 451 萬採保守估計（盤查省 186 萬＋CBAM 初期實支省 265 萬）。",
        fontsize=8.5, color=MUTED
    )
    fig.text(0.968, 0.024, "CarbonLedger AI-ERP 財務與敏感度分析｜300 DPI", fontsize=8.5, color=MUTED, ha="right")

    out = OUT_DIR / "fig06_cbam_sensitivity_roi.png"
    fig.savefig(out, dpi=300, facecolor=BG_FOG)
    plt.close(fig)
    print(f"[OK] {out.name}")


if __name__ == "__main__":
    build_fig05()
    build_fig06()
