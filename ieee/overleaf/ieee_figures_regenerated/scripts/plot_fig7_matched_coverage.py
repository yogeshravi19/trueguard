"""
Figure 7: Matched-Coverage Selective Prediction Accuracy on TriviaQA (n = 250 Test)
Comparing TRUEGUARD 4-Sensor, ISP-Only, Scalars-Only, Entropy, NLL, and the Full 3-Tier Controller.
Data sources:
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/predictions/triviaqa_test_predictions.npz
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/research_improvements/phase5_mitigation_deep_analysis.json
Exports: Vector PDF, Vector SVG, and 600-DPI PNG in IEEE Access serif publication style.
"""
import json
import os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

TQ_NPZ = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\predictions\triviaqa_test_predictions.npz"
P5_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\research_improvements\phase5_mitigation_deep_analysis.json"
OUT_DIR = r"E:\trueguard\ieee\overleaf\ieee_figures_regenerated\figures"
os.makedirs(OUT_DIR, exist_ok=True)

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.5,
    "axes.titlesize": 9.0,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.8,
    "grid.linewidth": 0.45,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

tq = np.load(TQ_NPZ)
with open(P5_PATH, "r", encoding="utf-8") as f:
    p5 = json.load(f)

# Direct sample-level audit of 3-tier controller
answered = tq["answered"].astype(int)
final_correct = tq["final_correct"].astype(int)
n_test = len(answered)
n_ans = int(answered.sum())
n_corr_ctrl = int(final_correct[answered == 1].sum())
ctrl_cov = 100.0 * n_ans / n_test
ctrl_acc = 100.0 * n_corr_ctrl / n_ans

# Direct sample-level audit of pure abstention at matched coverage (115/250)
y = tq["y"].astype(int)
r_cal = tq["risk_calibrated"].astype(float)
idx_pure = np.argsort(r_cal, kind="mergesort")[:n_ans]
n_corr_pure = int((1 - y[idx_pure]).sum())
pure_acc = 100.0 * n_corr_pure / n_ans

print(f"FIG7 SAMPLE-LEVEL AUDIT: n_test={n_test}, answered={n_ans}/{n_test} ({ctrl_cov:.1f}%)")
print(f"  Pure Abstention (4-sensor): {n_corr_pure}/{n_ans} = {pure_acc:.2f}%")
print(f"  Full 3-Tier Controller:     {n_corr_ctrl}/{n_ans} = {ctrl_acc:.2f}% (diff={ctrl_acc - pure_acc:+.2f}%)")

COV_KEYS = ["100%", "90%", "80%", "70%", "60%", "50%", "46%"]
COV_VALS = [100.0, 90.0, 80.0, 70.0, 60.0, 50.0, 46.0]

METHODS = [
    ("TRUEGUARD_4sensor", "TRUEGUARD 4-Sensor", "#0072B2", "-", "o", 1.8),
    ("ISP_only", "ISP-Only Ablation", "#56B4E9", "--", "s", 1.4),
    ("Scalars_only", "Scalars-Only (AAS+EEM+DST)", "#009E73", "-.", "^", 1.4),
    ("Entropy_baseline", "Predictive Entropy", "#CC79A7", ":", "v", 1.3),
    ("NLL_baseline", "Length-Normalized NLL", "#7F7F7F", ":", "x", 1.2),
]

fig, ax = plt.subplots(figsize=(3.55, 2.85))
mc = p5["matched_coverage_methods"]

for key, label, color, ls, mk, lw in METHODS:
    curve = mc[key]["risk_coverage_curve"]
    accs = [float(curve[ck]) * 100.0 for ck in COV_KEYS]
    aurc = float(mc[key]["aurc"])
    ax.plot(COV_VALS, accs, color=color, linestyle=ls, marker=mk, markersize=4.0,
            linewidth=lw, label=f"{label} (AURC={aurc:.3f})")

# Plot exact Full 3-Tier Controller operating point
ax.scatter([ctrl_cov], [ctrl_acc], color="#D55E00", marker="*", s=110, edgecolor="#333333",
           linewidth=0.5, zorder=6, label=f"3-Tier Controller ({ctrl_acc:.2f}% @ {ctrl_cov:.0f}%)")

ax.invert_xaxis()
ax.set_xlim(102, 44)
ax.set_ylim(29, 61)
ax.set_xticks([100, 90, 80, 70, 60, 50, 46])
ax.set_xlabel("Answer Coverage (%)")
ax.set_ylabel("Selective Accuracy Among Answered (%)")
ax.grid(True, linestyle="--", alpha=0.45)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC", facecolor="white",
          fontsize=6.5, borderpad=0.35, labelspacing=0.25, handlelength=1.8)

fig.tight_layout()
for ext in ("pdf", "svg"):
    fig.savefig(os.path.join(OUT_DIR, f"Fig7_TriviaQA_Matched_Coverage.{ext}"), bbox_inches="tight")
fig.savefig(os.path.join(OUT_DIR, "Fig7_TriviaQA_Matched_Coverage.png"), dpi=600, bbox_inches="tight")
plt.close(fig)
