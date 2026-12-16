"""
Figure 6: Risk-Coverage Selective Prediction Curves on 250 Held-Out TriviaQA Test Questions
(Target-Refitted TRUEGUARD vs. External Label-Free Baselines).
Computed strictly from sample-level predictions & risk scores in:
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/external_validation/external_validation/external_baseline_predictions.npz
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/external_validation/external_validation/external_baselines_report.json
Exports: Vector PDF, Vector SVG, and 600-DPI PNG in IEEE Access serif publication style.
"""
import json
import os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score

NPZ_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\external_validation\external_validation\external_baseline_predictions.npz"
REP_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\external_validation\external_validation\external_baselines_report.json"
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

data = np.load(NPZ_PATH)
with open(REP_PATH, "r", encoding="utf-8") as f:
    rep = json.load(f)["metrics"]

y = data["y"].astype(int)  # 1 = hallucination, 0 = correct
n = len(y)
assert n == 250, f"Expected 250 test samples, got {n}"

COVERAGES = [1.00, 0.90, 0.80, 0.70, 0.60, 0.50, 0.46]

def selective_accuracy_curve(y_hall, risk, coverages):
    order = np.argsort(risk, kind="mergesort")
    y_sorted = y_hall[order]
    accs = []
    for c in coverages:
        k = max(1, int(round(c * len(y_sorted))))
        accs.append(float(np.mean(1.0 - y_sorted[:k])) * 100.0)
    return np.array(accs)

METHODS = [
    ("tg_4sensor", "TRUEGUARD_4sensor", "TRUEGUARD 4-Sensor", "#0072B2", "-", "o", 1.8),
    ("tg_isp", "TRUEGUARD_ISP_only", "TRUEGUARD ISP-Only", "#56B4E9", "--", "s", 1.4),
    ("selfcheck_nli", "SelfCheckGPT_NLI", "SelfCheckGPT-NLI ($M$=10)", "#D55E00", "-", "D", 1.5),
    ("se_ln", "Semantic_Entropy_LN", "Semantic Entropy ($M$=10)", "#009E73", "-.", "^", 1.3),
    ("entropy", "Predictive_Entropy", "Predictive Entropy", "#CC79A7", ":", "v", 1.3),
    ("nll", "NLL", "Length-Normalized NLL", "#7F7F7F", ":", "x", 1.2),
]

fig, ax = plt.subplots(figsize=(3.55, 2.85))
cov_pct = [c * 100.0 for c in COVERAGES]

print("FIG6 SAMPLE-LEVEL VERIFICATION (n=250):")
for npz_key, rep_key, label, color, ls, mk, lw in METHODS:
    risk = data[npz_key].astype(float)
    accs = selective_accuracy_curve(y, risk, COVERAGES)
    auroc = roc_auc_score(y, risk)
    aurc_rep = float(rep[rep_key]["aurc"])
    ax.plot(cov_pct, accs, color=color, linestyle=ls, marker=mk, markersize=4.0,
            linewidth=lw, label=f"{label} (AURC={aurc_rep:.3f})")
    print(f"  {label:28s} | AUROC={auroc:.4f} | AURC={aurc_rep:.4f} | Acc@100%={accs[0]:.2f}% -> Acc@46%={accs[-1]:.2f}%")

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
    fig.savefig(os.path.join(OUT_DIR, f"Fig6_External_Baselines_RiskCoverage.{ext}"), bbox_inches="tight")
fig.savefig(os.path.join(OUT_DIR, "Fig6_External_Baselines_RiskCoverage.png"), dpi=600, bbox_inches="tight")
plt.close(fig)
