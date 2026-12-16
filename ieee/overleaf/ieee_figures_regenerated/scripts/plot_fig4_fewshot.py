"""
Figure 4: Target-Domain Few-Shot Refitting vs. Source Recalibration & Baselines.
Data source: E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/reviewer_response/reviewer_controls_results.json
Exports: Vector PDF, Vector SVG, and 600-DPI PNG in IEEE Access serif publication style.
"""
import json
import os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

DATA_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\reviewer_response\reviewer_controls_results.json"
OUT_DIR = r"E:\trueguard\ieee\overleaf\ieee_figures_regenerated\figures"
os.makedirs(OUT_DIR, exist_ok=True)

# IEEE Access classic serif publication style (Okabe-Ito colorblind-safe palette)
mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.5,
    "axes.titlesize": 9.0,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 8.0,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.8,
    "axes.linewidth": 0.8,
    "grid.linewidth": 0.45,
    "lines.linewidth": 1.4,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

with open(DATA_PATH, "r", encoding="utf-8") as f:
    cb = json.load(f)["control_B_fewshot_vs_target_only_and_baselines"]

DATASETS = [
    ("faithdial", "FaithDial\n(Dialogue)"),
    ("wikibio_gpt3", "WikiBio-GPT3\n(Biography)"),
    ("fever", "FEVER\n(Claim Verification)"),
    ("xsum_factuality", "XSum-Factuality\n(Summarization)"),
]
KS = [50, 100, 250]

# Okabe-Ito colorblind-safe palette
C_TG = "#0072B2"      # Blue (Target-Only TRUEGUARD)
C_TFIDF = "#E69F00"   # Orange (Answer TF-IDF)
C_EEM = "#009E73"     # Bluish Green (1D EEM Calibrated)
C_LEN = "#D55E00"     # Vermilion (1D Length)
C_SRC = "#7F7F7F"     # Neutral Gray (Source Risk Recalibrated)
C_ZS = "#333333"      # Dark Charcoal (Zero-Shot Unrefit Exact)

fig, axes = plt.subplots(1, 4, figsize=(7.16, 2.55), sharey=True)

validation_rows = []
for ax, (ds_key, ds_title) in zip(axes, DATASETS):
    d = cb[ds_key]
    zs = float(d["exact_colab_zeroshot_auroc"])

    def extract(metric_key):
        means = [float(d["K"][f"K={k}"][metric_key]["mean"]) for k in KS]
        stds = [float(d["K"][f"K={k}"][metric_key]["std"]) for k in KS]
        return np.array(means), np.array(stds)

    tg_m, tg_s = extract("target_only_trueguard_auroc")
    src_m, src_s = extract("source_risk_recalibrated_auroc")
    eem_m, eem_s = extract("eem_1d_calibrated_auroc")
    len_m, len_s = extract("len_1d_auroc")
    tf_m, tf_s = extract("answer_tfidf_auroc")

    for i, k in enumerate(KS):
        validation_rows.append((ds_key, k, zs, tg_m[i], tg_s[i], src_m[i], eem_m[i], len_m[i], tf_m[i]))

    # Zero-shot exact horizontal reference
    ax.axhline(zs, color=C_ZS, linestyle=":", linewidth=1.0, label="Zero-Shot Unrefit (Exact)", zorder=1)
    # 0.5 chance line
    ax.axhline(0.50, color="#BBBBBB", linestyle="-", linewidth=0.6, zorder=0)

    ax.errorbar(KS, tg_m, yerr=tg_s, color=C_TG, marker="o", markersize=4.2, capsize=2.5,
                linewidth=1.6, label="Target-Only TG (10 seeds)", zorder=5)
    ax.errorbar(KS, tf_m, yerr=tf_s, color=C_TFIDF, marker="s", markersize=3.8, capsize=2.0,
                linestyle="--", linewidth=1.2, label="Answer TF-IDF (Zero LLM)", zorder=4)
    ax.errorbar(KS, eem_m, yerr=eem_s, color=C_EEM, marker="^", markersize=3.8, capsize=2.0,
                linestyle="-.", linewidth=1.2, label="1D EEM Calibrated", zorder=3)
    ax.errorbar(KS, len_m, yerr=len_s, color=C_LEN, marker="D", markersize=3.4, capsize=2.0,
                linestyle=":", linewidth=1.2, label="1D Length (LEN)", zorder=3)
    ax.errorbar(KS, src_m, yerr=src_s, color=C_SRC, marker="x", markersize=4.0, capsize=2.0,
                linestyle="-", linewidth=1.0, label="Source Risk Recalibrated", zorder=2)

    ax.set_title(ds_title, fontweight="bold", pad=5)
    ax.set_xticks(KS)
    ax.set_xlim(35, 265)
    ax.set_ylim(0.42, 0.88)
    ax.set_xlabel("Target Labeled Examples ($K$)")
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

axes[0].set_ylabel("Test AUROC (40% Group-Disjoint)")

handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=True,
           edgecolor="#CCCCCC", facecolor="white", bbox_to_anchor=(0.5, -0.02))

fig.tight_layout(rect=[0, 0.14, 1, 1], w_pad=0.7)

for ext in ("pdf", "svg"):
    fig.savefig(os.path.join(OUT_DIR, f"Fig4_TargetDomain_FewShot_Refitting.{ext}"), bbox_inches="tight")
fig.savefig(os.path.join(OUT_DIR, "Fig4_TargetDomain_FewShot_Refitting.png"), dpi=600, bbox_inches="tight")
plt.close(fig)

print("FIG4 VALIDATION (dataset, K, ZS, TG_mean±sd, SrcRecal, EEM, LEN, TFIDF):")
for row in validation_rows:
    print(f"  {row[0]:16s} K={row[1]:3d} | ZS={row[2]:.4f} | TG={row[3]:.4f}+/-{row[4]:.4f} | Src={row[5]:.4f} | EEM={row[6]:.4f} | LEN={row[7]:.4f} | TFIDF={row[8]:.4f}")
