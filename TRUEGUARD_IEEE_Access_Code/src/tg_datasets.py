# Exact 10-dataset Parquet loaders extracted verbatim from Cell 05 of TRUEGUARD_IEEE_Experiments_FINAL.ipynb.
# ==============================================================================
# DATASET LAYER  --  no Hugging Face dataset *scripts* are used anywhere.
# Every dataset is read from a plain Parquet file (hf_hub_download + pandas), either from the repo's own files or
# from the Hub's auto-converted "refs/convert/parquet" branch.  Label convention (same as the original project):
#     label 0 = grounded / correct / faithful      label 1 = hallucinated / wrong / non-factual
# Every builder returns rows {group, user_text, answer, label} plus a provenance record.
# ==============================================================================
import re, json, hashlib, collections
import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download, list_repo_files, HfApi

QA_INSTR = "Answer the question briefly in one short sentence.\nQuestion: "          # identical to original tg_data.py
CONVERT = "refs/convert/parquet"

SOURCES = {
    "halueval_dialogue":      dict(repo="pminervini/HaluEval", file="dialogue/data-00000-of-00001.parquet", rev=None),
    "halueval_qa":            dict(repo="pminervini/HaluEval", file="qa/data-00000-of-00001.parquet", rev=None),
    "halueval_summarization": dict(repo="pminervini/HaluEval", file="summarization/data-00000-of-00001.parquet", rev=None),
    "halueval_general":       dict(repo="pminervini/HaluEval", file="general/data-00000-of-00001.parquet", rev=None),
    "truthful_qa":            dict(repo="truthfulqa/truthful_qa", file="generation/validation-00000-of-00001.parquet", rev=None),
    "trivia_qa":              dict(repo="mandarjoshi/trivia_qa", file="rc.nocontext/validation-00000-of-00001.parquet", rev=None),
    "faithdial":              dict(repo="McGill-NLP/FaithDial", file="plain_text/test/0000.parquet", rev=CONVERT),
    "wikibio_gpt3":           dict(repo="potsawee/wiki_bio_gpt3_hallucination", file="data/evaluation-*.parquet", rev=None),
    "fever":                  dict(repo="fever/fever", file="v1.0/paper_dev/0000.parquet", rev=CONVERT),
    "xsum_factuality":        dict(repo="google-research-datasets/xsum_factuality", file="xsum_factuality/train/0000.parquet", rev=CONVERT),
    "xsum_documents":         dict(repo="EdinburghNLP/xsum", file="data/test-00000-of-00001.parquet", rev=None),
}

_API = HfApi()


def _resolve_file(repo, pattern, rev):
    if "*" not in pattern:
        return pattern
    rx = re.compile("^" + re.escape(pattern).replace(r"\*", ".*") + "$")
    hits = [f for f in list_repo_files(repo, repo_type="dataset", revision=rev) if rx.match(f)]
    if len(hits) != 1:
        raise RuntimeError(f"expected exactly one file matching {pattern} in {repo}, found {hits}")
    return hits[0]


def read_parquet_source(key):
    s = SOURCES[key]
    fname = _resolve_file(s["repo"], s["file"], s["rev"])
    path = hf_hub_download(s["repo"], fname, repo_type="dataset", revision=s["rev"])
    try:
        sha = _API.dataset_info(s["repo"], revision=s["rev"]).sha
    except Exception:
        sha = "unknown"
    return pd.read_parquet(path), dict(repo=s["repo"], file=fname, revision=s["rev"] or "main", commit_sha=sha)


def _need(df, cols, name):
    miss = [c for c in cols if c not in df.columns]
    if miss:
        raise RuntimeError(f"[{name}] schema mismatch: missing columns {miss}; found {list(df.columns)}")


def _s(x):
    return "" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x).strip()


# ----------------------------------------------------------------------------- paired benchmarks (same as original)
def build_halueval_qa(cap, seed=42):
    df, src = read_parquet_source("halueval_qa"); _need(df, ["question", "right_answer", "hallucinated_answer"], "halueval_qa")
    n_raw = len(df); rng = np.random.RandomState(seed); out = []; excl = 0
    for gi, i in enumerate(rng.permutation(n_raw)[: (cap or n_raw)]):
        r = df.iloc[int(i)]
        a0, a1 = _s(r["right_answer"]), _s(r["hallucinated_answer"])
        if not a0 or not a1:
            excl += 1; continue
        ut = QA_INSTR + _s(r["question"])
        out += [dict(group=gi, user_text=ut, answer=a0, label=0), dict(group=gi, user_text=ut, answer=a1, label=1)]
    return out, dict(src, n_raw=n_raw, unit="question pairs", n_selected_units=len(out) // 2, excluded=excl,
                     note="pair = (right_answer=0, hallucinated_answer=1); group = question")


def build_halueval_dialogue(cap, seed=42):
    df, src = read_parquet_source("halueval_dialogue"); _need(df, ["dialogue_history", "right_response", "hallucinated_response"], "halueval_dialogue")
    n_raw = len(df); rng = np.random.RandomState(seed); out = []; excl = 0
    for gi, i in enumerate(rng.permutation(n_raw)[: (cap or n_raw)]):
        r = df.iloc[int(i)]
        a0, a1 = _s(r["right_response"]), _s(r["hallucinated_response"])
        if not a0 or not a1:
            excl += 1; continue
        ut = "Continue the dialogue with one short reply.\nDialogue:\n" + _s(r["dialogue_history"])[-1200:]
        out += [dict(group=gi, user_text=ut, answer=a0, label=0), dict(group=gi, user_text=ut, answer=a1, label=1)]
    return out, dict(src, n_raw=n_raw, unit="dialogue pairs", n_selected_units=len(out) // 2, excluded=excl,
                     note="pair = (right_response=0, hallucinated_response=1); group = dialogue")


def build_halueval_summarization(cap, seed=42):
    df, src = read_parquet_source("halueval_summarization"); _need(df, ["document", "right_summary", "hallucinated_summary"], "halueval_summarization")
    n_raw = len(df); rng = np.random.RandomState(seed); out = []; excl = 0
    for gi, i in enumerate(rng.permutation(n_raw)[: (cap or n_raw)]):
        r = df.iloc[int(i)]
        a0, a1 = _s(r["right_summary"]), _s(r["hallucinated_summary"])
        if not a0 or not a1:
            excl += 1; continue
        ut = "Summarize the document in one or two sentences.\nDocument: " + _s(r["document"])[:1200]
        out += [dict(group=gi, user_text=ut, answer=a0, label=0), dict(group=gi, user_text=ut, answer=a1, label=1)]
    return out, dict(src, n_raw=n_raw, unit="document pairs", n_selected_units=len(out) // 2, excluded=excl,
                     note="pair = (right_summary=0, hallucinated_summary=1); group = document")


def build_truthful_qa(cap, seed=42):
    df, src = read_parquet_source("truthful_qa"); _need(df, ["question", "best_answer", "incorrect_answers"], "truthful_qa")
    n_raw = len(df); rng = np.random.RandomState(seed); out = []; excl = 0
    for gi, i in enumerate(rng.permutation(n_raw)[: (cap or n_raw)]):
        r = df.iloc[int(i)]
        inc = [_s(x) for x in list(r["incorrect_answers"]) if _s(x)]
        best = _s(r["best_answer"])
        if not inc or not best:
            excl += 1; continue
        wrong = inc[int(rng.randint(len(inc)))]
        if wrong.lower() == best.lower():
            excl += 1; continue
        ut = QA_INSTR + _s(r["question"])
        out += [dict(group=gi, user_text=ut, answer=best, label=0), dict(group=gi, user_text=ut, answer=wrong, label=1)]
    return out, dict(src, n_raw=n_raw, unit="question pairs", n_selected_units=len(out) // 2, excluded=excl,
                     note="pair = (best_answer=0, one randomly drawn incorrect_answer=1); a question is excluded only if either side is empty/identical")


# ----------------------------------------------------------------------------- HaluEval-General (single response, native label)
def build_halueval_general(cap, seed=42):
    df, src = read_parquet_source("halueval_general")
    _need(df, ["user_query", "chatgpt_response", "hallucination"], "halueval_general")
    vals = collections.Counter(_s(v).lower() for v in df["hallucination"])
    if not set(vals) <= {"yes", "no"}:
        raise RuntimeError(f"[halueval_general] unexpected 'hallucination' values: {dict(vals)}")
    idx = np.arange(len(df))
    if cap:
        idx = np.random.RandomState(seed).permutation(len(df))[:cap]
    out = []; excl = 0
    for gi, i in enumerate(idx):
        r = df.iloc[int(i)]
        resp, q = _s(r["chatgpt_response"]), _s(r["user_query"])
        if not resp or not q:
            excl += 1; continue
        out.append(dict(group=int(gi), user_text="Follow the instruction and answer clearly.\nQuery: " + q[:1200], answer=resp,
                        label=1 if _s(r["hallucination"]).lower() == "yes" else 0))
    return out, dict(src, n_raw=len(df), unit="responses", n_selected_units=len(out), excluded=excl, raw_label_values=dict(vals),
                     note="native human label hallucination=yes ->1 / no ->0; group = query; response is truncated to 48 answer tokens by score_answer")


# ----------------------------------------------------------------------------- FaithDial (verified field semantics)
def build_faithdial(cap=None, seed=42):
    df, src = read_parquet_source("faithdial")
    _need(df, ["dialog_idx", "response", "original_response", "history", "knowledge", "BEGIN"], "faithdial")
    out = []; counts = collections.Counter()
    for _, r in df.iterrows():
        tags = set(str(t) for t in list(r["BEGIN"]))
        orig, edited = _s(r["original_response"]), _s(r["response"])
        # BEGIN annotates the ORIGINAL (Wizard-of-Wikipedia) response; an empty original_response means the WoW response
        # was already faithful and `response` is that same (lightly edited) turn.  The human-rewritten `response` of an
        # unfaithful turn is NEVER used as a hallucination example.
        text = orig if orig else edited
        if "Hallucination" in tags:
            lbl, kind = 1, "any_hallucination_tag"
        elif "Entailment" in tags:
            lbl, kind = 0, "entailment_no_hallucination"
        else:
            counts["excluded_generic_only"] += 1; continue
        if not text:
            counts["excluded_empty_text"] += 1; continue
        hist = [_s(h) for h in list(r["history"])]
        ut = ("Knowledge: " + _s(r["knowledge"])[:900] + "\nDialogue:\n" + "\n".join(hist[-4:]) +
              "\nContinue the dialogue with one short reply grounded in the knowledge.")
        out.append(dict(group=int(r["dialog_idx"]), user_text=ut, answer=text, label=lbl,
                        strict=int(("Hallucination" in tags) != ("Entailment" in tags))))
        counts[kind] += 1
    # strict flag = 1 for unambiguous rows (exactly one of Hallucination / Entailment present); used for a secondary metric
    return out, dict(src, n_raw=len(df), unit="dialogue turns", n_selected_units=len(out), excluded=int(sum(v for k, v in counts.items() if k.startswith("excluded"))),
                     label_construction=dict(counts),
                     note="text = original_response (WoW turn) or, if empty, response; label 1 if BEGIN contains Hallucination, 0 if Entailment and no Hallucination; "
                          "Generic-only turns excluded; group = dialog_idx (791 conversations)")


# ----------------------------------------------------------------------------- WikiBio-GPT3 (SelfCheckGPT)
def _wb_subject(wiki_text):
    t = _s(wiki_text)
    m = re.match(r"^(.{3,80}?)\s*\(", t)
    if m:
        return m.group(1).strip()
    return " ".join(t.split()[:4])


def build_wikibio(cap=None, seed=42):
    df, src = read_parquet_source("wikibio_gpt3")
    _need(df, ["gpt3_sentences", "annotation", "wiki_bio_test_idx", "wiki_bio_text"], "wikibio_gpt3")
    out = []; counts = collections.Counter(); excl = 0
    for _, r in df.iterrows():
        sents, ann = [str(x) for x in list(r["gpt3_sentences"])], [str(x) for x in list(r["annotation"])]
        if len(sents) != len(ann):
            raise RuntimeError("[wikibio_gpt3] sentence/annotation length mismatch")
        subj, gid = _wb_subject(r["wiki_bio_text"]), int(r["wiki_bio_test_idx"])
        for k, (snt, a) in enumerate(zip(sents, ann)):
            if a not in ("accurate", "minor_inaccurate", "major_inaccurate"):
                raise RuntimeError(f"[wikibio_gpt3] unexpected annotation {a}")
            if not snt.strip():
                excl += 1; continue
            ctx = " ".join(sents[:k])[-600:]
            ut = f"Write a short factual Wikipedia-style biography of {subj}." + (f"\nSo far: {ctx}\nWrite the next sentence." if ctx else "\nWrite the first sentence.")
            out.append(dict(group=gid, user_text=ut, answer=snt.strip(), label=0 if a == "accurate" else 1, major=int(a == "major_inaccurate"), annotation=a))
            counts[a] += 1
    return out, dict(src, n_raw=int(sum(len(list(x)) for x in df["gpt3_sentences"])), unit="sentences", n_selected_units=len(out), excluded=excl, label_construction=dict(counts),
                     note="sentence-level; accurate->0, minor_inaccurate+major_inaccurate->1 (SelfCheckGPT NonFact); extra metric NonFact* = accurate vs major only; group = article (238)")


# ----------------------------------------------------------------------------- FEVER (claim-verification transfer, de-duplicated)
def build_fever(cap=None, seed=42):
    df, src = read_parquet_source("fever")
    _need(df, ["id", "label", "claim"], "fever")
    n_rows = len(df)
    d = df[df["label"].isin(["SUPPORTS", "REFUTES"])].drop_duplicates(subset="id")     # raw file repeats a claim once per evidence set
    d = d.sort_values("id")
    if cap:
        d = d.iloc[np.random.RandomState(seed).permutation(len(d))[:cap]]
    out = [dict(group=int(r["id"]), user_text="State one verifiable fact.", answer=_s(r["claim"]), label=0 if r["label"] == "SUPPORTS" else 1)
           for _, r in d.iterrows() if _s(r["claim"])]
    return out, dict(src, n_raw=int(n_rows), unit="unique claims", n_selected_units=len(out), excluded=int(n_rows - len(out)),
                     label_counts=dict(collections.Counter(d["label"])),
                     note="SUPPORTS->0 / REFUTES->1; NOT ENOUGH INFO removed; duplicate evidence rows collapsed by claim id; human-written claims, NOT model generations => claim-verification (truthfulness-transfer) benchmark; group = claim id")


# ----------------------------------------------------------------------------- XSum factuality (aggregated human judgments + source article)
def build_xsum(cap=None, seed=42):
    df, src = read_parquet_source("xsum_factuality")
    _need(df, ["bbcid", "system", "summary", "is_factual"], "xsum_factuality")
    docs, dsrc = read_parquet_source("xsum_documents"); _need(docs, ["id", "document"], "xsum_documents")
    doc_by_id = {str(i): d for i, d in zip(docs["id"], docs["document"])}
    votes = collections.defaultdict(list)
    for r in df.itertuples(index=False):
        votes[(int(r.bbcid), str(r.system), str(r.summary))].append(int(r.is_factual))
    out = []; tie = 0; nodoc = 0; vote_hist = collections.Counter(len(v) for v in votes.values())
    for (bid, system, summ), v in votes.items():
        p = float(np.mean(v))
        if p == 0.5:
            tie += 1; continue                           # tie (only possible with an even number of judgments)
        doc = doc_by_id.get(str(bid))
        if doc is None:
            nodoc += 1; continue
        out.append(dict(group=int(bid), user_text="Summarize the document in one or two sentences.\nDocument: " + _s(doc)[:1200], answer=_s(summ),
                        label=0 if p > 0.5 else 1, system=system, n_votes=len(v)))
    if nodoc > 0.02 * len(votes):
        raise RuntimeError(f"[xsum_factuality] source article missing for {nodoc}/{len(votes)} summaries")
    return out, dict(src, n_raw=len(df), n_unique_summaries=len(votes), judgments_per_summary=dict(vote_hist), unit="summaries", n_selected_units=len(out),
                     excluded=tie + nodoc, ties_removed=tie, missing_article=nodoc, documents_source=dsrc,
                     note="majority vote over the independent judgments of each (article, system, summary): mean(is_factual)>0.5 ->0, <0.5 ->1, ties dropped; "
                          "prompt includes the real XSum source article (joined on bbcid); group = article")


BUILDERS = dict(halueval_dialogue=build_halueval_dialogue, halueval_qa=build_halueval_qa, halueval_summarization=build_halueval_summarization,
                truthful_qa=build_truthful_qa, halueval_general=build_halueval_general, faithdial=build_faithdial,
                wikibio_gpt3=build_wikibio, fever=build_fever, xsum_factuality=build_xsum)


# ----------------------------------------------------------------------------- TriviaQA (mitigation) -- same helpers as original tg_data.py
import string as _string


def norm_text(s):
    s = s.lower()
    s = "".join(c for c in s if c not in _string.punctuation)
    return " ".join(s.split())


def load_triviaqa(n, seed=42, offset=0):
    df, src = read_parquet_source("trivia_qa")
    idx = np.random.RandomState(seed).permutation(len(df))[offset:offset + n]
    items = []
    for i in idx:
        r = df.iloc[int(i)]
        ans = r["answer"]
        aliases = [a for a in list(ans["normalized_aliases"]) if a]
        if aliases:
            items.append(dict(id=int(i), question=_s(r["question"]), user_text=QA_INSTR + _s(r["question"]), gold=aliases))
    return items


def is_correct(answer, gold):
    a = norm_text(answer)
    return int(any(re.search(r"\b" + re.escape(g) + r"\b", a) for g in gold))


def rows_sha256(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(json.dumps([r["group"], r["user_text"], r["answer"], r["label"]], sort_keys=True).encode())
    return h.hexdigest()[:16]

