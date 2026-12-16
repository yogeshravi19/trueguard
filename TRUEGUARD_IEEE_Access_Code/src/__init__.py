"""TRUEGUARD IEEE Access core package (exact verified v2 implementation)."""
from .tg_pipeline import (
    PROBE_FRACS,
    DST_FRACS,
    W_E,
    EPS,
    FEATURE_NAMES,
    SENSOR_COLS,
    SENSORS,
    load_model,
    build_prompt,
    signals_from_forward,
    score_answer,
    OnlineSignalMonitor,
    generate_answer,
    TrueGuardDetector,
)
from .tg_controller import ThreeTierController, WikipediaRetriever, ABSTAIN_TEXT
from .tg_eval import (
    auc_safe,
    bootstrap_auc,
    bootstrap_delta,
    youden_threshold,
    fpr_threshold,
    calibrate_thresholds,
    class_metrics,
    ece,
    raw_baselines,
    grouped_cv,
    pooled_metrics,
    complementarity,
    risk_coverage,
)
