# TRUEGUARD — Official IEEE Access Reproducibility Package

Official verified research code package accompanying:

> **TRUEGUARD: An Empirical Study of White-Box Hallucination Detection, Domain Shift, and Selective Prediction in Large Language Models**  
> Yogesh Ravi M, T. S. Pradeep Kumar (Senior Member, IEEE) — School of Computer Science and Engineering, Vellore Institute of Technology, Chennai, India.

---

## 1. Repository Overview

This submission package contains **only the actual verified implementations** used to produce the results, tables, and figures in the IEEE Access manuscript:

```text
TRUEGUARD_IEEE_Access_Code/
├── README.md                                  # Setup, reproduction workflow, and manuscript-to-code map
├── SCIENTIFIC_AUDIT_REPORT.md                 # Full independent scientific & implementation audit
├── FILE_MAPPING.md                            # Exact Original Project -> Submission Package file map
├── requirements.txt                           # Pinned Python dependencies (Colab T4 GPU + CPU audit)
├── environment.json                           # Recorded GPU & R execution environment metadata
├── config/
│   └── experiment_config.py                   # Master configuration (SEED=42, model IDs, dataset caps)
├── src/
│   ├── __init__.py
│   ├── tg_pipeline.py                         # Four internal signals (ISP, AAS, EEM, DST), OnlineSignalMonitor, TrueGuardDetector
│   ├── tg_controller.py                       # ThreeTierController & WikipediaRetriever
│   ├── tg_eval.py                             # Leak-free grouped CV, bootstrap CIs, ECE, risk-coverage (AURC)
│   └── tg_datasets.py                         # 10 Hugging Face Parquet dataset loaders & TriviaQA alias scoring
├── notebooks/
│   ├── TRUEGUARD_IEEE_Experiments_FINAL.ipynb # End-to-end Tracks 1-3 GPU experiment notebook (NVIDIA T4)
│   └── TRUEGUARD_External_Baselines_Colab.ipynb # Track 3 external baselines (SelfCheckGPT-NLI, Semantic Entropy)
├── scripts/
│   ├── verify_10_datasets.py                  # Quick Parquet availability check for all 10 HF benchmarks
│   ├── run_cpu_audit_and_recalc.py            # Independent CPU recalculation of Tables 1-5 from raw .npz files
│   ├── independent_reproducibility_audit.py   # Zero-import read-only reproducibility audit script
│   └── export_data_for_R.py                   # Exports verified CSVs for R publication figures
├── figures_R/
│   ├── plot_fig4_fewshot.R                    # Target-domain few-shot refitting (Fig. 4)
│   ├── plot_fig5_domain_shift.R               # Cross-domain probe cosine & length-controlled EEM (Fig. 5)
│   ├── plot_fig6_external_risk_coverage.R     # TriviaQA external baseline risk-coverage curves (Fig. 6)
│   └── plot_fig7_matched_coverage.R           # TriviaQA 46% matched-coverage comparison
├── tests/
│   └── test_trueguard_math_and_audit.py       # CPU unit tests for ISP/AAS/EEM/DST math & equivalence
└── results/
    └── README.md                              # Description of expected .npz/.json/.joblib outputs
```

---

## 2. Environment Setup

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows:     .venv\Scripts\activate
pip install -r requirements.txt
```

- **GPU experiments** (feature extraction over 32,590 sequences on `TinyLlama/TinyLlama-1.1B-Chat-v1.0` in `float16` with `attn_implementation="eager"`, plus external NLI baselines on `potsawee/deberta-v3-large-mnli` and `microsoft/deberta-large-mnli`): executed on **Google Colab (NVIDIA T4, 15 GB VRAM)**, `SEED = 42`.
- **CPU verification & unit tests**: run on any standard CPU machine in `< 15 seconds`.
- **Publication figures**: generated in **R 4.6.2** (`ggplot2`, `patchwork`, `scales`, `grid`).

---

## 3. Reproduction Workflow

### Step A — CPU Mathematical & Pipeline Unit Tests (No GPU Required)
```bash
python tests/test_trueguard_math_and_audit.py
```
Verifies TinyLlama layer indices (`{10, 13, 17, 20}`, `{13, 17, 20}`, `{16..21}`), EEM/DST bounds, 1-token edge cases, exact numerical equivalence (`< 1e-5`) between teacher-forced `signals_from_forward` and streaming `OnlineSignalMonitor`, and leak-free inner-OOF `TrueGuardDetector` training.

### Step B — Independent Metric Recalculation from Saved Raw `.npz` Artifacts (No GPU Required)
```bash
python scripts/run_cpu_audit_and_recalc.py --artifacts-root <path-to-TRUEGUARD_IEEE_FINAL>
```
Independently recomputes all sample counts (32,590), in-domain 5-fold GroupKFold OOF AUROC/ECE (Table 2), zero-shot AUROC/ECE (Table 3), TriviaQA AUROC/AURC/Acc@46%/Holm-Bonferroni $p$-values (Table 4), and 46% matched-coverage selective accuracy (Table 5).

### Step C — Full GPU End-to-End Reproduction (Google Colab T4 GPU)
1. Open `notebooks/TRUEGUARD_IEEE_Experiments_FINAL.ipynb` in Google Colab (T4 GPU) and run all cells to extract all 32,590 4-sensor sequences, run Track 1 (5-fold GroupKFold CV + pooled model), Track 2 (zero-shot transfer), Track 3 (TriviaQA 250-cal / 250-test + `ThreeTierController`), and latency profiling.
2. Open `notebooks/TRUEGUARD_External_Baselines_Colab.ipynb` in Google Colab (T4 GPU) and run all cells to reproduce SelfCheckGPT-NLI ($M=10$), Semantic Entropy LN/Disc ($M=10$), Predictive Entropy, and Length-Normalized NLL on the exact same 250 held-out TriviaQA questions.

### Step D — Publication Figures (R 4.6.2)
```bash
python scripts/export_data_for_R.py
Rscript figures_R/plot_fig4_fewshot.R
Rscript figures_R/plot_fig5_domain_shift.R
Rscript figures_R/plot_fig6_external_risk_coverage.R
```

---

## 4. Manuscript-to-Code Traceability Map

| Manuscript Element | Implementation Location |
|---|---|
| Frozen `TinyLlama-1.1B-Chat-v1.0` (`float16`, eager attention) | `src/tg_pipeline.py` (`load_model`) |
| Four internal signals (ISP, AAS, EEM, DST) & `OnlineSignalMonitor` | `src/tg_pipeline.py` (`_eem_ent`, `signals_from_forward`, `score_answer`, `OnlineSignalMonitor`) |
| Leak-free inner-OOF ISP probes + L2 fusion (Eq. 1) | `src/tg_pipeline.py` (`TrueGuardDetector`) |
| Three-tier selective response controller (Eq. 2) | `src/tg_controller.py` (`ThreeTierController`, `WikipediaRetriever`) |
| 10-dataset Parquet loaders & TriviaQA alias scoring (Table 1, Eq. 3) | `src/tg_datasets.py`, `config/experiment_config.py` |
| 5-fold GroupKFold CV, bootstrap CIs, ECE, AURC (Tables 2–3, Eq. 4) | `src/tg_eval.py`, `notebooks/TRUEGUARD_IEEE_Experiments_FINAL.ipynb` |
| External baselines (SelfCheckGPT-NLI, Semantic Entropy, Table 4) | `notebooks/TRUEGUARD_External_Baselines_Colab.ipynb` |
| Matched-coverage abstention vs. 3-tier controller (Table 5) | `notebooks/TRUEGUARD_IEEE_Experiments_FINAL.ipynb`, `scripts/run_cpu_audit_and_recalc.py` |
| Publication figures (Figs. 4, 5, 6) | `figures_R/plot_fig4_fewshot.R`, `plot_fig5_domain_shift.R`, `plot_fig6_external_risk_coverage.R` |
