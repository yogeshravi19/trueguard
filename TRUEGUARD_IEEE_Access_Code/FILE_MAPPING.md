# Original Project to IEEE Access Submission File Mapping

Every file in `TRUEGUARD_IEEE_Access_Code/` traces directly to the verified IEEE Access experimental codebase (zero legacy Sept 2026 prototype files included, zero original project files modified).

| Submission Package Path | Original Source Location | Derivation |
|---|---|---|
| `src/tg_pipeline.py` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` (Cell 04, `_EMBEDDED_SRC["tg_pipeline.py"]`) | Exact base64-decoded verbatim copy (331 lines) |
| `src/tg_controller.py` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` (Cell 04, `_EMBEDDED_SRC["tg_controller.py"]`) | Exact base64-decoded verbatim copy (126 lines) |
| `src/tg_eval.py` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` (Cell 04, `_EMBEDDED_SRC["tg_eval.py"]`) | Exact base64-decoded verbatim copy (223 lines) |
| `src/tg_datasets.py` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` (Cell 05) | Exact verbatim extraction of all 10 Parquet dataset loaders |
| `config/experiment_config.py` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` (Cell 03) + `TRUEGUARD_External_Baselines_Colab.ipynb` | Exact experimental constants (`SEED=42`, model IDs, caps, split sizes) |
| `notebooks/TRUEGUARD_IEEE_Experiments_FINAL.ipynb` | `E:\trueguard\ieee\colab\TRUEGUARD_IEEE_Experiments_FINAL.ipynb` | Verbatim copy |
| `notebooks/TRUEGUARD_External_Baselines_Colab.ipynb` | `E:\trueguard\ieee\TRUEGUARD_External_Baselines_Colab.ipynb` | Verbatim copy |
| `scripts/verify_10_datasets.py` | `E:\trueguard\ieee\verify_10_datasets.py` | Verbatim copy |
| `scripts/independent_reproducibility_audit.py` | `E:\trueguard\ieee\TRUEGUARD_IEEE_FINAL\external_validation\independent_reproducibility_audit.py` | Verbatim copy |
| `scripts/export_data_for_R.py` | `E:\trueguard\ieee\overleaf\ieee_figures_R\data\export_data_for_R.py` | Verbatim copy |
| `scripts/run_cpu_audit_and_recalc.py` | Newly added read-only audit runner | Independently recomputes Tables 1–5 from raw `.npz` artifacts |
| `figures_R/plot_fig4_fewshot.R` | `E:\trueguard\ieee\overleaf\ieee_figures_R\scripts\plot_fig4_fewshot.R` | Verbatim copy |
| `figures_R/plot_fig5_domain_shift.R` | `E:\trueguard\ieee\overleaf\ieee_figures_R\scripts\plot_fig5_domain_shift.R` | Verbatim copy |
| `figures_R/plot_fig6_external_risk_coverage.R` | `E:\trueguard\ieee\overleaf\ieee_figures_R\scripts\plot_fig6_external_risk_coverage.R` | Verbatim copy |
| `figures_R/plot_fig7_matched_coverage.R` | `E:\trueguard\ieee\overleaf\ieee_figures_R\scripts\plot_fig7_matched_coverage.R` | Verbatim copy |
| `tests/test_trueguard_math_and_audit.py` | Newly added CPU verification test suite | Unit-tests ISP/AAS/EEM/DST math, teacher-forced vs. online equivalence, and grouped CV |

## Excluded Legacy Directories (Not Used in IEEE Access Paper)
The following older prototype/capstone directories in `E:\trueguard\` were intentionally excluded:
`TRUEGUARD_FINAL/`, `TRUEGUARD_SUBMISSION/`, `TRUEGUARD_PORTABLE_DEMO/`, `CAPSTONE/`, `interactive_ui/`, `tools/`, and backup notebooks (`TRUEGUARD_IEEE_Experiments.ipynb`, `TRUEGUARD_IEEE_Experiments_backup.ipynb`).
