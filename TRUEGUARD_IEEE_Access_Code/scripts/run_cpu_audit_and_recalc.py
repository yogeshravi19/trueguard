"""
Independent CPU Verification & Metric Recalculation Script for TRUEGUARD (IEEE Access).
Reads raw saved .npz checkpoints and prediction archives (read-only) and independently
recalculates all core metrics reported in Tables 1-5 of the manuscript.

Usage:
    python scripts/run_cpu_audit_and_recalc.py --artifacts-root E:/trueguard/ieee/TRUEGUARD_IEEE_FINAL
"""
import argparse
import pathlib
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def ece_10(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    edges = np.linspace(0.0, 1.0, 11)
    e = 0.0
    for i in range(10):
        m = (p >= edges[i]) & (p < edges[i + 1] if i < 9 else p <= edges[i + 1])
        if m.any():
            e += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(e)


def aurc(correct, risk):
    order = np.argsort(risk, kind="stable")
    cum_err = np.cumsum(1 - correct[order]) / np.arange(1, len(order) + 1)
    return float(cum_err.mean())


def acc_at_k(correct, risk, k=115):
    order = np.argsort(risk, kind="stable")
    return int(correct[order[:k]].sum()), float(correct[order[:k]].mean())


def holm_bonferroni(pvals):
    pvals = np.asarray(pvals, float)
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.zeros(m)
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, pvals[idx] * (m - rank)))
        adj[idx] = val
        prev = val
    return adj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--artifacts-root", type=str, required=True,
                    help="Path to TRUEGUARD_IEEE_FINAL directory containing checkpoints/ and predictions/")
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    root = pathlib.Path(args.artifacts_root)

    print("=== TABLE 1: CHECKPOINT SAMPLE COUNTS & INTEGRITY ===")
    ckpts = [
        "halueval_dialogue", "halueval_qa", "halueval_summarization",
        "truthful_qa", "halueval_general", "faithdial", "wikibio_gpt3",
        "xsum_factuality", "fever", "triviaqa_cal_250", "triviaqa_test_250",
    ]
    total = 0
    for name in ckpts:
        d = np.load(root / "checkpoints" / f"{name}.npz")
        F, H = d["F"], d["H"]
        y = d["y"] if "y" in d.files else (1 - d["correct"])
        g = d["groups"] if "groups" in d.files else np.arange(len(y))
        if name in ("halueval_dialogue", "halueval_qa", "halueval_summarization", "truthful_qa"):
            ug, cnt = np.unique(g, return_counts=True)
            keep = np.isin(g, ug[cnt == 2])
            F, H, y, g = F[keep], H[keep], y[keep], g[keep]
        assert np.all(np.isfinite(F)) and np.all(np.isfinite(H)), f"Non-finite values in {name}"
        total += len(y)
        print(f"  {name:24s} | n={len(y):5d} | groups={len(np.unique(g)):5d} | prev={y.mean():.4f}")
    print(f"  TOTAL USABLE SEQUENCES = {total}")
    assert total == 32590, f"Expected 32590 sequences, got {total}"

    print("\n=== TABLE 2: IN-DOMAIN 5-FOLD GROUP-CV (RAW OOF .NPZ) ===")
    for name in ["halueval_dialogue", "halueval_qa", "halueval_summarization", "truthful_qa", "halueval_general"]:
        p = np.load(root / "predictions" / f"in_domain_oof_{name}.npz")
        y, oof, isp = p["y"], p["oof_full"], p["oof_isp"]
        print(f"  {name:24s} | TG AUROC={roc_auc_score(y, oof):.4f} | ISP={roc_auc_score(y, isp):.4f} "
              f"| ECE={ece_10(y, oof):.4f} | AUPRC={average_precision_score(y, oof):.4f}")

    print("\n=== TABLE 3: UNSEEN ZERO-SHOT COLLAPSE (FULL 100% TARGETS) ===")
    for name in ["faithdial", "fever", "wikibio_gpt3", "xsum_factuality"]:
        p = np.load(root / "predictions" / f"unseen_zeroshot_{name}.npz")
        y, r = p["y"], p["risk_full"]
        print(f"  {name:18s} | ZS AUROC={roc_auc_score(y, r):.4f} | ZS ECE={ece_10(y, r):.4f} | n={len(y)}")

    print("\n=== TABLES 4 & 5: TRIVIAQA 250 TEST & EXTERNAL BASELINES ===")
    tqa = np.load(root / "predictions" / "triviaqa_test_predictions.npz")
    y_tqa = tqa["y"].astype(int)
    c_tqa = 1 - y_tqa
    ans = tqa["answered"].astype(bool)
    fc = tqa["final_correct"].astype(int)
    print(f"  Greedy Baseline     | 100% | {c_tqa.sum()}/250 ({c_tqa.mean()*100:.2f}%) | Sys Halluc={y_tqa.mean()*100:.2f}%")
    c_pa, a_pa = acc_at_k(c_tqa, tqa["risk_calibrated"], 115)
    print(f"  TG Pure Abstain     |  46% | {c_pa}/115 ({a_pa*100:.2f}%) | Sys Halluc={(115-c_pa)/250*100:.2f}%")
    print(f"  TG 3-Tier Controller|  46% | {fc[ans].sum()}/{ans.sum()} ({fc[ans].mean()*100:.2f}%) "
          f"| Sys Halluc={(ans & (fc == 0)).sum()/250*100:.2f}%")

    ext_candidates = list(root.rglob("external_baseline_predictions.npz"))
    if ext_candidates:
        ext = np.load(ext_candidates[0])
        y_e = ext["y"].astype(int)
        c_e = 1 - y_e
        assert np.array_equal(y_e, y_tqa), "TriviaQA label mismatch between prediction files!"
        for k in ["tg_4sensor", "tg_isp", "selfcheck_nli", "se_ln", "se_disc", "entropy", "nll"]:
            arr = ext[k]
            ck, ak = acc_at_k(c_e, arr, 115)
            print(f"  {k:16s} | AUROC={roc_auc_score(y_e, arr):.4f} | AURC={aurc(c_e, arr):.4f} | Acc@46%={ck:2d}/115 ({ak*100:5.2f}%)")

        # Paired bootstrap with conservative finite-sample (1 + 2*min)/(B+1) and Holm-Bonferroni
        tg = ext["tg_4sensor"]
        comps = ["tg_isp", "selfcheck_nli", "se_ln", "se_disc", "entropy", "nll"]
        p_auc_list, p_aurc_list = [], []
        for comp in comps:
            b = ext[comp]
            rng = np.random.RandomState(args.seed)
            da, dr = [], []
            for _ in range(args.n_boot):
                idx = rng.randint(0, len(y_e), len(y_e))
                if len(np.unique(y_e[idx])) < 2:
                    continue
                da.append(roc_auc_score(y_e[idx], tg[idx]) - roc_auc_score(y_e[idx], b[idx]))
                dr.append(aurc(c_e[idx], tg[idx]) - aurc(c_e[idx], b[idx]))
            da, dr = np.array(da), np.array(dr)
            p_auc_list.append((1 + 2 * min((da <= 0).sum(), (da >= 0).sum())) / (len(da) + 1))
            p_aurc_list.append((1 + 2 * min((dr <= 0).sum(), (dr >= 0).sum())) / (len(dr) + 1))
        h_auc = holm_bonferroni(p_auc_list)
        h_aurc = holm_bonferroni(p_aurc_list)
        print("\n  Holm-Bonferroni Paired Bootstrap (Eq. 4):")
        for comp, ha, hr in zip(comps, h_auc, h_aurc):
            print(f"    TG_4Sensor vs {comp:14s} | p_Holm(AUROC)={ha:.4f} | p_Holm(AURC)={hr:.4f}")

    print("\nALL INDEPENDENT RECALCULATIONS COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
