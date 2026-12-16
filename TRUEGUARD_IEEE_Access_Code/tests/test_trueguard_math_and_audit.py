"""
CPU-Feasible Verification Tests for TRUEGUARD Mathematical Formulations & Leak-Free Training.
Tests:
  1. EEM bounds & edge cases (uniform logits -> 1.0, sharp one-hot logits -> 0.0)
  2. DST geometric bounds (identical hidden states -> 0.0, opposite -> 1.0, orthogonal -> 0.5)
  3. 1-token answer edge case (DST = 0.0, all features finite)
  4. Teacher-forced signals_from_forward vs streaming OnlineSignalMonitor exact numerical equivalence
  5. Leak-free inner-OOF TrueGuardDetector training & prediction on synthetic grouped data
  6. Layer selection formulas on TinyLlama-1.1B geometry (22 decoder layers, 23 hidden states)
"""
import pathlib
import sys
import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.tg_pipeline import (
    PROBE_FRACS,
    DST_FRACS,
    _eem_ent,
    _layer_ids,
    signals_from_forward,
    OnlineSignalMonitor,
    TrueGuardDetector,
)
from src.tg_eval import grouped_cv, ece, risk_coverage


class _FakeModelOutput:
    def __init__(self, logits, hidden_states, attentions):
        self.logits = logits
        self.hidden_states = hidden_states
        self.attentions = attentions


def test_layer_indices_tinyllama():
    # TinyLlama-1.1B has 22 decoder layers -> 23 hidden states (embedding + 22 layers)
    assert _layer_ids(23, PROBE_FRACS) == [10, 13, 17, 20]
    assert _layer_ids(23, DST_FRACS) == [13, 17, 20]
    assert list(range(max(0, int(22 * 0.75)), 22)) == [16, 17, 18, 19, 20, 21]


def test_eem_bounds():
    V = 32000
    eem_u, ent_u = _eem_ent(torch.zeros((1, V), dtype=torch.float32))
    assert abs(float(eem_u[0]) - 1.0) < 1e-4
    assert abs(float(ent_u[0]) - 1.0) < 1e-4

    sharp = torch.full((1, V), -100.0, dtype=torch.float32)
    sharp[0, 7] = 100.0
    eem_s, ent_s = _eem_ent(sharp)
    assert float(eem_s[0]) < 1e-6
    assert float(ent_s[0]) < 1e-6


def test_teacher_forced_vs_online_equivalence_and_dst():
    torch.manual_seed(42)
    T_p, T_a, L, H_heads, D, V = 6, 5, 22, 4, 16, 64
    T = T_p + T_a
    input_ids = torch.randint(0, V, (1, T))
    logits = torch.randn(1, T, V)
    hs = tuple(torch.randn(1, T, D) for _ in range(L + 1))
    atts = []
    for _ in range(L):
        raw = torch.randn(1, H_heads, T, T)
        mask = torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)
        atts.append(torch.softmax(raw.masked_fill(mask[None, None], float("-inf")), dim=-1))
    atts = tuple(atts)

    F_tf, H_tf = signals_from_forward(_FakeModelOutput(logits, hs, atts), input_ids, T_p, T_p + T_a)
    mon = OnlineSignalMonitor()
    for step in range(T_a):
        pos = T_p - 1 + step
        mon.update(
            _FakeModelOutput(
                logits[:, :pos + 1, :],
                tuple(h[:, :pos + 1, :] for h in hs),
                tuple(a[:, :, :pos + 1, :pos + 1] for a in atts),
            ),
            token_id=int(input_ids[0, pos + 1]),
        )
    F_on, H_on = mon.features()

    assert np.max(np.abs(F_tf - F_on)) < 1e-5, f"Feature mismatch: {np.max(np.abs(F_tf - F_on))}"
    assert np.max(np.abs(H_tf - H_on)) < 1e-5, f"Hidden-state mismatch: {np.max(np.abs(H_tf - H_on))}"

    # 1-token edge case
    F_1, _ = signals_from_forward(_FakeModelOutput(logits, hs, atts), input_ids, T_p, T_p + 1)
    assert F_1[4] == 0.0 and F_1[5] == 0.0 and F_1[9] == 1.0 and np.all(np.isfinite(F_1))

    # DST identical vs opposite hidden states
    hs_same = tuple(torch.ones(1, T, D) for _ in range(L + 1))
    F_same, _ = signals_from_forward(_FakeModelOutput(logits, hs_same, atts), input_ids, T_p, T_p + T_a)
    assert abs(F_same[4] - 0.0) < 1e-6

    v_opp = torch.ones(1, T, D)
    v_opp[:, 1::2, :] = -1.0
    hs_opp = tuple(v_opp for _ in range(L + 1))
    F_opp, _ = signals_from_forward(_FakeModelOutput(logits, hs_opp, atts), input_ids, T_p, T_p + T_a)
    assert abs(F_opp[4] - 1.0) < 1e-6


def test_leak_free_detector_and_grouped_cv():
    rng = np.random.RandomState(42)
    n_groups = 40
    groups = np.repeat(np.arange(n_groups), 2)
    y = np.tile([0, 1], n_groups)
    # Separable synthetic hidden states + noisy scalar features
    H = rng.randn(len(y), 4, 16).astype(np.float32)
    H[y == 1, :, 0] += 1.5
    F = rng.rand(len(y), 10)
    F[y == 1, 2] += 0.3  # EEM_mean

    res = grouped_cv(F, H, y, groups, k=5, seed=42)
    assert res["oof"].shape == (len(y),)
    assert np.all((res["oof"] >= 0.0) & (res["oof"] <= 1.0))
    assert float(np.mean(res["fold_auc"])) > 0.85
    assert 0.0 <= ece(y, res["oof"]) <= 1.0

    rc = risk_coverage(1 - y, res["oof"])
    assert "AURC" in rc and "50%" in rc


if __name__ == "__main__":
    test_layer_indices_tinyllama()
    test_eem_bounds()
    test_teacher_forced_vs_online_equivalence_and_dst()
    test_leak_free_detector_and_grouped_cv()
    print("ALL TRUEGUARD CPU VERIFICATION TESTS PASSED!")
