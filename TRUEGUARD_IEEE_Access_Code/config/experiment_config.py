"""
Master experimental configuration for TRUEGUARD (IEEE Access).
Extracted verbatim from Cell 03 of TRUEGUARD_IEEE_Experiments_FINAL.ipynb.
"""

SEED = 42
PIPELINE_VERSION = "TRUEGUARD_v2_IEEE_FINAL_2026_11"
MODEL_NAME = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

# External baseline NLI models (TRUEGUARD_External_Baselines_Colab.ipynb)
SELFCHECK_NLI_MODEL = "potsawee/deberta-v3-large-mnli"
SEMANTIC_ENTROPY_NLI_MODEL = "microsoft/deberta-large-mnli"

IN_DOMAIN_DATASETS = [
    "halueval_dialogue",
    "halueval_qa",
    "halueval_summarization",
    "truthful_qa",
    "halueval_general",
]

UNSEEN_ZEROSHOT_DATASETS = [
    "faithdial",
    "wikibio_gpt3",
    "fever",             # Claim-verification / truthfulness-transfer benchmark
    "xsum_factuality",
]

DATASET_CAPS = {
    "halueval_dialogue":      2000,   # pairs (-> 4,000 sequences)
    "halueval_qa":            2000,   # pairs (-> 4,000 sequences)
    "halueval_summarization": 2000,   # pairs (-> 4,000 sequences)
    "truthful_qa":            None,   # 100% (817 pairs -> 1,634 sequences)
    "halueval_general":       None,   # 100% (4,507 responses)
    "faithdial":              None,   # 100% valid grounded turns (3,507 turns across 791 dialogs)
    "wikibio_gpt3":           None,   # 100% (1,908 sentences across 238 articles)
    "fever":                  None,   # 100% deduplicated SUPPORTS/REFUTES (6,666 unique claims)
    "xsum_factuality":        None,   # 100% non-tie consensus summaries (1,868 summaries across 498 articles)
}

# Closed-book TriviaQA mitigation splits (strictly disjoint)
TRIVIAQA_N_CAL = 250
TRIVIAQA_N_TEST = 250

# Teacher-forced & online decoding limits
MAX_PROMPT_TOKENS = 384
MAX_ANSWER_TOKENS = 48
TRIVIAQA_MAX_NEW_TOKENS = 24
TIER1_K_SAMPLES = 4
SAMPLING_TEMPERATURE = 0.7
SAMPLING_TOP_P = 0.9
EXTERNAL_BASELINE_M_SAMPLES = 10

# Detector & statistical testing defaults
ISP_C_GRID = (0.001, 0.01, 0.1)
FUSION_C = 1.0
N_INNER_FOLDS = 5
N_OUTER_FOLDS = 5
BOOTSTRAP_B = 2000
