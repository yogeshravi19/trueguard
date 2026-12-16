# TRUEGUARD — Independent Scientific & Implementation Audit Report

**Audit Scope:** Complete line-by-line inspection of the final IEEE Access codebase (`TRUEGUARD_IEEE_Experiments_FINAL.ipynb`, `TRUEGUARD_External_Baselines_Colab.ipynb`, embedded `tg_pipeline.py` / `tg_controller.py` / `tg_eval.py`, `independent_reproducibility_audit.py`, and R plotting scripts), raw saved `.npz` checkpoints (32,590 sequences), saved `.joblib` detectors, and raw prediction archives against `main_final_clean.tex`.

**Overall Scientific Verdict:** **VALID & REPRODUCIBLE (0 Critical Errors, 0 Data Leakage, 0 Fabricated Results).**  
Two moderate documentation/script-completeness items and five minor technical observations are documented transparently below.

---

## 1. Plain-English Overview of TRUEGUARD
- **Problem:** Estimating hallucination risk in a small, **frozen** open-weight LLM (`TinyLlama/TinyLlama-1.1B-Chat-v1.0`, 0 trainable weights) in a single forward pass without auxiliary NLI models, while rigorously controlling for benchmark length/style artifacts, cross-domain shift, few-shot target refitting, and selective prediction vs. active correction.
- **Methodology:** Extract four internal signals — **ISP** (4-layer L2 logistic probes over answer-mean hidden states), **AAS** (normalized causal attention entropy in final-quartile layers), **EEM** (`0.6` Shannon + `0.4` Rényi-2 normalized logit entropy), and **DST** (adjacent-token hidden-state cosine drift) — and fuse them via L2 logistic regression (`C=1.0`) trained strictly on **inner out-of-fold (OOF)** ISP log-odds to prevent probe-to-fusion leakage.
- **Evaluation:** 32,590 usable sequences across 10 public Hugging Face benchmarks in 3 tracks (Track 1: 5 in-domain 5-fold GroupKFold datasets; Track 2: 4 unseen zero-shot / few-shot refitting datasets; Track 3: 250-cal / 250-test closed-book TriviaQA with `ThreeTierController` and external baselines SelfCheckGPT-NLI & Semantic Entropy).

---

## 2. Dataset & Preprocessing Verification (Table 1)
All 11 raw `.npz` checkpoints were independently loaded and verified:
- **Total usable sequences:** **32,590** (exact match to Table 1), **0 NaN/Inf values** across all `F` `(N, 10)` and `H` `(N, 4, 2048)` arrays.
- **Exact counts & prevalences:** HaluEval-Dial `4,000 (2,000 grp, 0.500)`, HaluEval-QA `4,000 (2,000 grp, 0.500)`, HaluEval-Summ `4,000 (2,000 grp, 0.500)`, TruthfulQA `1,634 (817 grp, 0.500)`, HaluEval-Gen `4,507 (4,507 grp, 0.1808)`, FaithDial `3,507 (791 grp, 0.7303)`, WikiBio-GPT3 `1,908 (238 grp, 0.7296)`, XSum-Factuality `1,868 (498 grp, 0.9010)`, FEVER `6,666 (6,666 grp, 0.500)`, TriviaQA Cal `250 (0.6920)`, TriviaQA Test `250 (0.6600)`.
- **Split hygiene:** Paired benchmarks retain only complete pairs (`cnt == 2`); FEVER deduplicates by `id` and excludes `NOT ENOUGH INFO`; XSum aggregates votes per `(bbcid, system, summary)` and drops 0.5 ties; TriviaQA cal/test slices (`offset=0` vs. `offset=250` on a single `RandomState(42)` permutation) are asserted strictly disjoint (`0` overlap).

---

## 3. Mathematical Verification of ISP, AAS, EEM, DST & Fusion
Every formula in Section III of `main_final_clean.tex` matches `src/tg_pipeline.py`:
- **Layer selection on TinyLlama-1.1B (22 layers, 23 hidden states):**
  - `ISP`: `int(23 * f)` for `f in (0.45, 0.60, 0.75, 0.90)` = `{10, 13, 17, 20}`.
  - `DST`: `int(23 * f)` for `f in (0.60, 0.75, 0.90)` = `{13, 17, 20}`.
  - `AAS`: `range(int(22 * 0.75), 22)` = `{16, 17, 18, 19, 20, 21}`.
- **Synthetic unit tests (all passed):**
  - EEM on uniform logits = `1.000000`, on one-hot sharp logits = `0.000000`.
  - DST on identical consecutive hidden states = `0.000000`, on opposite states = `1.000000`, on 1-token answers = `0.0` (finite).
  - Exact numerical equivalence between teacher-forced `signals_from_forward` and streaming `OnlineSignalMonitor`: `max|dF| = 1.19e-07`, `max|dH| = 0.00e+00`.
- **Saved `.joblib` model weights independently inspected:**
  - `trueguard_pooled_in_domain.joblib` (`probe_C_=0.01`, `fusion_C=1.0`): `ISP_logit` coef = `+2.9353` (**96.47%** of L1 weight magnitude — matches manuscript `>96%`).
  - `trueguard_triviaqa_mitigation.joblib` (`probe_C_=0.001`, `fusion_C=1.0`): `ISP_logit` = `25.26%`, `EEM` = `27.79%`, `DST` = `26.08%`, `AAS` = `20.86%`.

---

## 4. Independent Recalculation of Manuscript Tables 2–5
All metrics were recalculated directly from raw `.npz` files without importing TRUEGUARD evaluation summaries:
- **Table 2 (In-Domain 5-Fold GroupKFold OOF):** Exact 4-decimal parity on all 5 datasets (`0.9218 / 0.0220`, `0.9880 / 0.0095`, `0.9936 / 0.0099`, `0.8773 / 0.0251`, `0.7204 / 0.0055`).
- **Table 3 (Zero-Shot Collapse):** Full 100% zero-shot AUROCs (`0.4940, 0.5185, 0.5038, 0.4478`) confirm near-chance collapse; Table 3 reports the matching 40% group-disjoint test split (`0.4929, 0.5205, 0.4883, 0.4597`) for apples-to-apples comparison with $K=250$ refitting.
- **Table 4 (TriviaQA 250 Test):** Exact 4-decimal parity on every method: `TG 4-Sensor` (`0.7876 / 0.4360 / 55.65%`), `TG ISP-Only` (`0.7706 / 0.4473 / 53.91%`), `TG Pooled ZS` (`0.5504 / 0.6342 / 37.39%`), `SelfCheckGPT-NLI` (`0.7477 / 0.4659 / 50.43%`), `Semantic Ent. LN` (`0.6859 / 0.5411 / 49.57%`), `Semantic Ent. Disc` (`0.6856 / 0.5414 / 48.70%`), `Predictive Ent.` (`0.6583 / 0.5309 / 45.22%`), `Length-Norm. NLL` (`0.4678 / 0.6843 / 31.30%`).
- **Table 5 (Matched 46% Coverage = 115/250):** Exact parity: `Greedy` (`85/250 = 34.00%`), `TG Pure Abstain` (`64/115 = 55.65%`, sys. halluc. `20.40%`), `TG 3-Tier Controller` (`63/115 = 54.78%`, sys. halluc. `20.80%`), `TG ISP-Only` (`62/115 = 53.91%`), `Pred. Entropy` (`52/115 = 45.22%`), `NLL` (`36/115 = 31.30%`).

---

## 5. Issues & Observations Identified (Classified by Severity)

| Severity | ID | Location | Finding |
|---|---|---|---|
| **CRITICAL** | — | — | **None found.** No data leakage, no sign inversion bugs, no fabricated numbers. |
| **MAJOR** | — | — | **None found.** All core models, sensors, and splits match the paper. |
| **MODERATE** | M1 | `main_final_clean.tex` (Line 339, Conclusion) | Prose typo: repeats `"Third,"` instead of `"Second,"` and states `"ties with length on WikiBio"` instead of **XSum** (Table 3 and Section V-B correctly show TRUEGUARD beats all baselines on FaithDial, FEVER, and WikiBio, and ties 1D length on XSum). Recommend fixing before camera-ready proof. |
| **MODERATE** | M2 | `E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\reviewer_response\` & `research_improvements/` | The post-hoc CPU analysis JSONs (`reviewer_controls_results.json`, `cosine_and_eem_controls.json`, `phase3_fewshot_adaptation_results.json`) are saved, but their standalone CPU runner scripts were not committed to `E:\trueguard\ieee\`. All primary GPU notebooks, raw `.npz` checkpoints, and R plotting scripts are complete. |
| **MINOR** | m1 | `TRUEGUARD_External_Baselines_Colab.ipynb` (Cell 08) vs. Eq. (4) | The notebook's inline bootstrap used `2 * min((da <= 0).mean(), ...)` without `+1/(B+1)`, whereas Eq. (4) and the final pre-manuscript audit applied the more conservative `(1 + 2*min)/(B+1)` finite-sample correction. All significance conclusions at $\alpha = 0.05$ are identical. |
| **MINOR** | m2 | `src/tg_pipeline.py` (Lines 99–102) | `_aas_rows(attn_rows)` is an unused stub; AAS is computed directly inline in `signals_from_forward` and `OnlineSignalMonitor.update`. Zero effect on results. |
| **MINOR** | m3 | `models/*.joblib` | Serialized on Colab under NumPy 2.x (`numpy._core`) and `scikit-learn==1.6.1`; pinned in `requirements.txt` for clean loading. |
| **MINOR** | m4 | `src/tg_eval.py` (Line 116) | Per-fold Youden threshold `fold_thr` is computed on `det.train_risk_` (inner-OOF ISP, in-sample 7-param fusion fit); AUROC and ECE do not depend on `fold_thr`. |
| **MINOR** | m5 | `src/tg_pipeline.py` (Line 256) | `GroupKFold` is deterministic in scikit-learn and ignores `seed` (`seed` applies only when `groups is None`). |

---

## 6. Verification Scope Statement
- **Verified directly from source code:** All 10 dataset loaders, ISP/AAS/EEM/DST formulas, `TrueGuardDetector`, `ThreeTierController`, `grouped_cv`, external NLI baselines, and R figure scripts.
- **Independently recalculated on local CPU:** All 32,590 checkpoint rows, saved `.joblib` weights, Tables 1–5 metrics, paired bootstrap Holm-Bonferroni $p$-values, and synthetic tensor mathematical unit tests.
- **Not re-executed locally (requires CUDA GPU):** Full `TinyLlama-1.1B` forward passes over 32,590 sequences and `DeBERTa-Large` NLI inference over $250 \times 10$ TriviaQA samples (originally run on Google Colab NVIDIA T4 GPU; raw `.npz` outputs verified intact).
