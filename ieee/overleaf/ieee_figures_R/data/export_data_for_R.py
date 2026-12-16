"""
Export verified raw TRUEGUARD experimental results (JSON/NPZ) into clean CSV files
for standalone R (ggplot2) publication plotting. Zero fabricated or interpolated values.
"""
import csv
import json
import os
import numpy as np

BASE_DATA = r"E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL"
OUT_DIR = r"E:\trueguard\ieee\overleaf\ieee_figures_R\data"
os.makedirs(OUT_DIR, exist_ok=True)

# ------------------------------------------------------------------------------
# 1. Figure 4: Few-Shot Target-Domain Refitting vs. Baselines
# ------------------------------------------------------------------------------
with open(os.path.join(BASE_DATA, "reviewer_response", "reviewer_controls_results.json"), "r", encoding="utf-8") as f:
    cb = json.load(f)["control_B_fewshot_vs_target_only_and_baselines"]

FIG4_DATASETS = [
    ("faithdial", "FaithDial (Dialogue)"),
    ("wikibio_gpt3", "WikiBio-GPT3 (Biography)"),
    ("fever", "FEVER (Claim Verification)"),
    ("xsum_factuality", "XSum-Factuality (Summarization)"),
]
FIG4_METRICS = [
    ("target_only_trueguard_auroc", "Target-Only TRUEGUARD"),
    ("answer_tfidf_auroc", "Answer TF-IDF (No LLM)"),
    ("eem_1d_calibrated_auroc", "1D EEM Calibrated"),
    ("len_1d_auroc", "1D Length (LEN)"),
    ("source_risk_recalibrated_auroc", "Source Risk Recalibrated"),
]

with open(os.path.join(OUT_DIR, "fig4_fewshot.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["dataset_key", "dataset_label", "K", "method", "mean_auroc", "sd_auroc", "zeroshot_auroc"])
    for ds_key, ds_label in FIG4_DATASETS:
        d = cb[ds_key]
        zs = float(d["exact_colab_zeroshot_auroc"])
        for k in (50, 100, 250):
            k_dict = d["K"][f"K={k}"]
            for m_key, m_label in FIG4_METRICS:
                w.writerow([
                    ds_key, ds_label, k, m_label,
                    f"{float(k_dict[m_key]['mean']):.6f}",
                    f"{float(k_dict[m_key]['std']):.6f}",
                    f"{zs:.6f}",
                ])

# ------------------------------------------------------------------------------
# 2. Figure 5(a) & 5(b): Domain-Shift Diagnostics
# ------------------------------------------------------------------------------
with open(os.path.join(BASE_DATA, "reviewer_response", "cosine_and_eem_controls.json"), "r", encoding="utf-8") as f:
    c5 = json.load(f)
with open(os.path.join(BASE_DATA, "research_improvements", "phase2_cross_domain_diagnostics.json"), "r", encoding="utf-8") as f:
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

with open(os.path.join(OUT_DIR, "fig5a_cosine.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["dataset_key", "dataset_label", "within_mean", "within_sd", "cross_mean", "random_2048d_sd"])
    for k, lbl in LABELS.items():
        cm = f"{float(cross_align[k]['mean_cosine_sim']):.6f}" if k in cross_align else ""
        w.writerow([
            k, lbl,
            f"{float(c4b[k]['within_domain_split_half_cosine_mean']):.6f}",
            f"{float(c4b[k]['within_domain_split_half_cosine_std']):.6f}",
            cm,
            f"{rand_sd:.6f}",
        ])

with open(os.path.join(OUT_DIR, "fig5b_eem.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["dataset_key", "dataset_label", "raw_eem_auroc", "within_quartile_eem_auroc", "length_matched_eem_auroc"])
    for k, lbl in LABELS.items():
        lm_val = c4c[k].get("length_matched_le2tok_eem")
        if isinstance(lm_val, dict) and "raw_eem_auroc" in lm_val:
            lm_str = f"{float(lm_val['raw_eem_auroc']):.6f}"
        elif isinstance(lm_val, (int, float)):
            lm_str = f"{float(lm_val):.6f}"
        else:
            lm_str = ""
        w.writerow([
            k, lbl,
            f"{float(c4c[k]['raw_eem_auroc']):.6f}",
            f"{float(c4c[k]['within_len_quartile_mean_eem_auroc']):.6f}",
            lm_str,
        ])

# ------------------------------------------------------------------------------
# 3. Figure 6: External Baselines Risk-Coverage (250 TriviaQA Test)
# ------------------------------------------------------------------------------
ext_npz = np.load(os.path.join(BASE_DATA, "external_validation", "external_validation", "external_baseline_predictions.npz"))
with open(os.path.join(BASE_DATA, "external_validation", "external_validation", "external_baselines_report.json"), "r", encoding="utf-8") as f:
    ext_rep = json.load(f)["metrics"]

y = ext_npz["y"].astype(int)
assert len(y) == 250
COVERAGES = [1.00, 0.90, 0.80, 0.70, 0.60, 0.50, 0.46]

FIG6_METHODS = [
    ("tg_4sensor", "TRUEGUARD_4sensor", "TRUEGUARD 4-Sensor"),
    ("tg_isp", "TRUEGUARD_ISP_only", "TRUEGUARD ISP-Only"),
    ("selfcheck_nli", "SelfCheckGPT_NLI", "SelfCheckGPT-NLI (M=10)"),
    ("se_ln", "Semantic_Entropy_LN", "Semantic Entropy (M=10)"),
    ("entropy", "Predictive_Entropy", "Predictive Entropy"),
    ("nll", "NLL", "Length-Normalized NLL"),
]

with open(os.path.join(OUT_DIR, "fig6_external_risk_coverage.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method_key", "method_label", "aurc", "coverage_pct", "selective_accuracy_pct"])
    for npz_key, rep_key, label in FIG6_METHODS:
        risk = ext_npz[npz_key].astype(float)
        order = np.argsort(risk, kind="mergesort")
        y_sorted = y[order]
        aurc = float(ext_rep[rep_key]["aurc"])
        for c in COVERAGES:
            k = max(1, int(round(c * len(y_sorted))))
            acc = float(np.mean(1.0 - y_sorted[:k])) * 100.0
            w.writerow([npz_key, label, f"{aurc:.6f}", f"{c*100.0:.1f}", f"{acc:.4f}"])

# ------------------------------------------------------------------------------
# 4. Figure 7: Matched-Coverage Selective Prediction on TriviaQA (n = 250)
# ------------------------------------------------------------------------------
tq = np.load(os.path.join(BASE_DATA, "predictions", "triviaqa_test_predictions.npz"))
with open(os.path.join(BASE_DATA, "research_improvements", "phase5_mitigation_deep_analysis.json"), "r", encoding="utf-8") as f:
    p5 = json.load(f)

answered = tq["answered"].astype(int)
final_correct = tq["final_correct"].astype(int)
ctrl_cov = 100.0 * int(answered.sum()) / len(answered)
ctrl_acc = 100.0 * int(final_correct[answered == 1].sum()) / int(answered.sum())

COV_KEYS = ["100%", "90%", "80%", "70%", "60%", "50%", "46%"]
COV_VALS = [100.0, 90.0, 80.0, 70.0, 60.0, 50.0, 46.0]
FIG7_METHODS = [
    ("TRUEGUARD_4sensor", "TRUEGUARD 4-Sensor"),
    ("ISP_only", "ISP-Only Ablation"),
    ("Scalars_only", "Scalars-Only (AAS+EEM+DST)"),
    ("Entropy_baseline", "Predictive Entropy"),
    ("NLL_baseline", "Length-Normalized NLL"),
]

mc = p5["matched_coverage_methods"]
with open(os.path.join(OUT_DIR, "fig7_matched_coverage.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method_key", "method_label", "aurc", "coverage_pct", "selective_accuracy_pct"])
    for m_key, m_label in FIG7_METHODS:
        curve = mc[m_key]["risk_coverage_curve"]
        aurc = float(mc[m_key]["aurc"])
        for ck, cv in zip(COV_KEYS, COV_VALS):
            w.writerow([m_key, m_label, f"{aurc:.6f}", f"{cv:.1f}", f"{float(curve[ck])*100.0:.4f}"])

with open(os.path.join(OUT_DIR, "fig7_controller_point.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["label", "coverage_pct", "selective_accuracy_pct"])
    w.writerow(["Full 3-Tier Controller", f"{ctrl_cov:.4f}", f"{ctrl_acc:.4f}"])

print("Exported all 6 verified CSV files to:", OUT_DIR)
