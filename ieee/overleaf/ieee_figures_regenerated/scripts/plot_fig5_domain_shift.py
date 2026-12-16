"""
Figure 5: Empirical Domain-Shift Diagnostics:
  (a) Within-domain split-half vs. cross-domain ISP probe weight cosine similarity.
  (b) Raw vs. length-controlled EEM_mean AUROC across nine benchmarks.
Data sources:
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/reviewer_response/cosine_and_eem_controls.json
  - E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL/research_improvements/phase2_cross_domain_diagnostics.json
Exports: Vector PDF, Vector SVG, and 600-DPI PNG in IEEE Access serif publication style.
"""
import json
import os
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

COS_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\reviewer_response\cosine_and_eem_controls.json"
P2_PATH = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\research_improvements\phase2_cross_domain_diagnostics.json"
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
    "legend.fontsize": 7.5,
    "axes.linewidth": 0.8,
    "grid.linewidth": 0.45,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})

with open(COS_PATH, "r", encoding="utf-8") as f:
    c5 = json.load(f)
with open(P2_PATH, "r", encoding="utf-8") as f:
    p2 = json.load(f)

LABELS = {
    "halueval_summarization": "HaluEval-Summ",
    "halueval_qa": "HaluEval-QA",
    "halueval_dialogue": "HaluEval-Dial",
    "fever": "FEVER",
    "truthful_qa": "TruthfulQA",
    "faithdial": "FaithDial",
    "wikibio_gpt3": "WikiBio",
    "xsum_factuality": "XSum",
    "halueval_general": "HaluEval-Gen",
}

c4b = c5["control_4B_within_domain_split_half_cosine"]
c4c = c5["control_4C_length_controlled_eem"]
cross_align = p2["isp_hyperplane_alignment"]
rand_sd = float(c5["theoretical_random_2048d_cosine_std"])

# Panel (a) order: descending by within-domain split-half cosine
order_a = sorted(LABELS.keys(), key=lambda k: c4b[k]["within_domain_split_half_cosine_mean"])
# Panel (b) order: ascending by raw EEM AUROC (highest at top)
order_b = sorted(LABELS.keys(), key=lambda k: c4c[k]["raw_eem_auroc"])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 3.15))

# --- Panel (a): Within-Domain vs Cross-Domain Cosine ---
y_a = np.arange(len(order_a))
within_m = np.array([c4b[k]["within_domain_split_half_cosine_mean"] for k in order_a])
within_s = np.array([c4b[k]["within_domain_split_half_cosine_std"] for k in order_a])

ax1.axvspan(-rand_sd, rand_sd, color="#D9D9D9", alpha=0.75, zorder=0,
            label=f"Random 2048-d Noise ($\\pm 1$ SD = $\\pm${rand_sd:.4f})")
ax1.axvline(0.0, color="#444444", linestyle="--", linewidth=0.7, zorder=1)
ax1.barh(y_a, within_m, xerr=within_s, height=0.58, color="#0072B2", alpha=0.85,
         edgecolor="#004C77", linewidth=0.6, capsize=2.2, error_kw={"elinewidth": 0.9},
         label="Within-Domain Split-Half Cosine", zorder=2)

cross_x, cross_y = [], []
for idx, k in enumerate(order_a):
    if k in cross_align:
        cross_x.append(float(cross_align[k]["mean_cosine_sim"]))
        cross_y.append(idx)
ax1.scatter(cross_x, cross_y, color="#D55E00", marker="D", s=34, edgecolor="white", linewidth=0.5,
            zorder=4, label="Cross-Domain Cosine (vs. Pooled Source)")

ax1.set_yticks(y_a)
ax1.set_yticklabels([LABELS[k] for k in order_a])
ax1.set_xlabel("Probe Weight Cosine Similarity (4-Layer Mean)")
ax1.set_title("(a) Within-Domain vs. Cross-Domain ISP Probe Alignment", fontweight="bold", pad=6)
ax1.set_xlim(-0.07, 0.74)
ax1.grid(axis="x", linestyle="--", alpha=0.45)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=1, frameon=True,
           edgecolor="#CCCCCC", facecolor="white", fontsize=6.6, labelspacing=0.18, borderpad=0.25)

# --- Panel (b): Raw vs. Length-Controlled EEM AUROC ---
y_b = np.arange(len(order_b))
raw_eem = np.array([c4c[k]["raw_eem_auroc"] for k in order_b])
quart_eem = np.array([c4c[k]["within_len_quartile_mean_eem_auroc"] for k in order_b])
lm_x, lm_y = [], []
for idx, k in enumerate(order_b):
    lm_val = c4c[k].get("length_matched_le2tok_eem")
    if isinstance(lm_val, dict) and "raw_eem_auroc" in lm_val:
        lm_x.append(float(lm_val["raw_eem_auroc"]))
        lm_y.append(idx)
    elif isinstance(lm_val, (int, float)):
        lm_x.append(float(lm_val))
        lm_y.append(idx)

h = 0.34
ax2.axvline(0.50, color="#444444", linestyle="--", linewidth=0.8, zorder=1)
ax2.barh(y_b + h / 2, raw_eem, height=h, color="#E69F00", alpha=0.90, edgecolor="#9E6B00",
         linewidth=0.5, label=r"Raw $\mathrm{EEM}_{\mathrm{mean}}$ AUROC", zorder=2)
ax2.barh(y_b - h / 2, quart_eem, height=h, color="#009E73", alpha=0.90, edgecolor="#00664B",
         linewidth=0.5, label="Within-Length-Quartile Mean EEM", zorder=2)
if lm_x:
    ax2.scatter(lm_x, lm_y, color="#000000", marker="o", s=26, zorder=4,
                label=r"Length-Matched ($|\Delta L|\leq 2$) EEM")

ax2.set_yticks(y_b)
ax2.set_yticklabels([LABELS[k] for k in order_b])
ax2.set_xlabel(r"$\mathrm{EEM}_{\mathrm{mean}}$ AUROC")
ax2.set_title("(b) Raw vs. Length-Controlled EEM Sign Behavior", fontweight="bold", pad=6)
ax2.set_xlim(0.30, 0.82)
ax2.grid(axis="x", linestyle="--", alpha=0.45)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=1, frameon=True,
           edgecolor="#CCCCCC", facecolor="white", fontsize=6.6, labelspacing=0.18, borderpad=0.25)

fig.subplots_adjust(left=0.14, right=0.98, top=0.91, bottom=0.31, wspace=0.34)
for ext in ("pdf", "svg"):
    fig.savefig(os.path.join(OUT_DIR, f"Fig5_DomainShift_Cosine_and_EEM.{ext}"), bbox_inches="tight")
fig.savefig(os.path.join(OUT_DIR, "Fig5_DomainShift_Cosine_and_EEM.png"), dpi=600, bbox_inches="tight")
plt.close(fig)

print("FIG5(a) VALIDATION:")
for k in reversed(order_a):
    cross_str = f"{cross_align[k]['mean_cosine_sim']:+.4f}" if k in cross_align else "Source"
    print(f"  {LABELS[k]:15s}: within={c4b[k]['within_domain_split_half_cosine_mean']:+.4f}+/-{c4b[k]['within_domain_split_half_cosine_std']:.4f} | cross={cross_str}")
print("FIG5(b) VALIDATION:")
for k in reversed(order_b):
    lm_v = c4c[k].get("length_matched_le2tok_eem")
    lm_s = f"{lm_v['raw_eem_auroc']:.4f}" if isinstance(lm_v, dict) and "raw_eem_auroc" in lm_v else (f"{lm_v:.4f}" if isinstance(lm_v, (int, float)) else "N/A")
    print(f"  {LABELS[k]:15s}: raw={c4c[k]['raw_eem_auroc']:.4f} | quart={c4c[k]['within_len_quartile_mean_eem_auroc']:.4f} | LM={lm_s}")
