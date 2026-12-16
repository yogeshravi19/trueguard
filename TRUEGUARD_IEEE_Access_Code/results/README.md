# Expected Experimental Outputs (`results/`)

Running the GPU Colab notebooks (`notebooks/TRUEGUARD_IEEE_Experiments_FINAL.ipynb` and `notebooks/TRUEGUARD_External_Baselines_Colab.ipynb`) writes the following artifacts to the configured output directory (`TRUEGUARD_IEEE_FINAL/`):

- `checkpoints/*.npz` & `*.meta.json`: 11 verified raw feature checkpoints (`F` shape `(N, 10)` float32, `H` shape `(N, 4, 2048)` float16, `y`, `groups`) totaling **32,590** usable sequences across all 10 benchmarks.
- `models/trueguard_pooled_in_domain.joblib`: Pooled 5-dataset detector (`ISP_logit` weight = 96.47% of L1 magnitude).
- `models/trueguard_triviaqa_mitigation.joblib`: Closed-book TriviaQA detector calibrated on 250 disjoint calibration generations.
- `predictions/in_domain_oof_*.npz`: Leakage-free 5-fold GroupKFold OOF predictions (Table 2).
- `predictions/unseen_zeroshot_*.npz`: Zero-shot predictions on 4 unseen datasets (Table 3).
- `predictions/triviaqa_test_predictions.npz` & `external_baseline_predictions.npz`: Held-out 250-question TriviaQA test predictions for TRUEGUARD, 3-Tier Controller, SelfCheckGPT-NLI, Semantic Entropy (LN/Disc), Predictive Entropy, and NLL (Tables 4–5).
- `results/*.json`: `dataset_manifest.json`, `final_experiment_report.json`, `mitigation_report.json`, `real_latency.json`.

To independently verify all Tables 1–5 from saved raw `.npz` files on CPU:
```bash
python scripts/run_cpu_audit_and_recalc.py --artifacts-root <path-to-TRUEGUARD_IEEE_FINAL>
```
