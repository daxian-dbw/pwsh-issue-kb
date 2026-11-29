#!/usr/bin/env python3
"""BM25 retrieval for the PS-KB, shared by the eval scripts and mirrored in
the MVP page's JavaScript (build_mvp.py embeds the same logic).

Okapi BM25, k1=1.2, b=0.75, Robertson-Sparck-Jones IDF:
    IDF(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))
Fielded scoring: score = 3.0 * BM25(title) + 1.0 * BM25(body),
where body = summary + " " + detail. A single document-level df (term in
title OR body) feeds one IDF map for both fields.

Tokenizer mirrors the old keyword scorer (split on [^a-z0-9_-]+, lowercase,
drop 1-char tokens and the English stopword list) so results stay
comparable with the pre-BM25 eval.
"""
import json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STOP = set('to of in on for a an the is are was were be by with and or not no why what how does do did can could should would it its this that from at as per like than then when where which who will has have had my your his her their our i you he she we they me him us them but if so very just about into over under after before between through during without within upon via am been being'.split())

K1 = 1.2
B = 0.75
# Title-field weight. Swept 0.5/1.0/1.5/2.0/3.0/5.0 on formal (60) + sample
# (20) evals: 1.0 gives the best combined pass count (72/80) with balanced
# MRR (formal 0.87, sample 0.84). Higher boosts let generic title words
# ("Web Cmdlets") outrank specific body matches (sample #23879 fails at
# 2.0+); lower boosts hurt formal MRR (0.78 at 0.5). 1.0 = no boost, just
# field-separated BM25 (title still matters via its own length norm).
TITLE_BOOST = 1.0
BODY_BOOST = 1.0
# Minimum BM25 score to return a hit: a noise floor only, not an abstention
# mechanism. (Tried: a score threshold cannot separate "no good answer"
# from "a weak answer" — the Haiku query's top hit scores 21.2, above the
# weakest real hit at 15.5. A coverage rule — matched/query tokens ≥ 0.4 —
# was also tried and does not separate them either: Haiku matches 2 of 4
# generic tokens, the same coverage as the weakest legit hit. Abstention
# needs a semantic check (reranker / vector similarity threshold), which is
# the vector-retrieval stage, not this one. Both dead ends are recorded
# here so nobody re-tries them blindly.)
MIN_SCORE = 1.0


def stem(w):
    """Light suffix stemmer, applied identically to queries and documents.
    Unifies the morphology the corpus actually has (fix/fixed, crash/crashes/
    crashing, newline/newlines, wildcard/wildcards, issue/issues) without a
    full Porter implementation. Consistent application matters more than
    linguistic correctness: two spellings of the same word must land on the
    same stem, and different words must not collide."""
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 5 and w.endswith('ing') and w != 'string':
        s = w[:-3]
        if len(s) >= 2 and s[-1] == s[-2] and s[-1] not in 'aeiou':
            s = s[:-1]
        return s if len(s) >= 3 else w
    if len(w) > 4 and w.endswith('ed'):
        return w[:-2]
    if len(w) > 3 and w.endswith('es'):
        # true -es plural only when the stem ends in s/x/z/ch/sh, else -s
        base = w[:-2]
        if base.endswith(('s', 'x', 'z', 'ch', 'sh')):
            return base
        return w[:-1]
    if len(w) > 3 and w.endswith('s') and not w.endswith(('ss', 'us')):
        return w[:-1]
    return w


def toks(s):
    # Split on anything except [a-z0-9_-]; strip leading/trailing dashes so
    # a parameter written "-ProgressAction" tokenizes as "progressaction"
    # (the old tokenizer kept the dash, so the query token never matched).
    out = []
    for t in re.split(r'[^a-z0-9_-]+', s.lower()):
        t = t.strip('-')
        if len(t) > 1 and t not in STOP:
            out.append(stem(t))
    return out


class BM25Index:
    def __init__(self, records):
        self.records = records
        self.n = len(records)
        self.title_tokens = []
        self.body_tokens = []
        df = {}
        total_title_len = 0
        total_body_len = 0
        for r in records:
            tt = toks(r['issue_title'])
            bt = toks(r['summary'] + ' ' + r['detail'])
            self.title_tokens.append(tt)
            self.body_tokens.append(bt)
            total_title_len += len(tt)
            total_body_len += len(bt)
            for t in set(tt) | set(bt):
                df[t] = df.get(t, 0) + 1
        self.avgdl_title = total_title_len / self.n if self.n else 0
        self.avgdl_body = total_body_len / self.n if self.n else 0
        self.idf = {t: math.log(1 + (self.n - d + 0.5) / (d + 0.5))
                    for t, d in df.items()}

    def _field_score(self, qt, tokens, avgdl):
        # term frequencies in this field
        tf = {}
        for t in tokens:
            if t in qt:
                tf[t] = tf.get(t, 0) + 1
        if not tf:
            return 0.0
        dl = len(tokens)
        s = 0.0
        for t, f in tf.items():
            idf = self.idf.get(t, 0.0)
            denom = f + K1 * (1 - B + B * dl / avgdl) if avgdl else f + K1
            s += idf * (f * (K1 + 1)) / denom
        return s

    def search(self, q, top=5, min_score=MIN_SCORE):
        qt = set(toks(q))
        if not qt:
            return []
        out = []
        for i, r in enumerate(self.records):
            s = (TITLE_BOOST * self._field_score(qt, self.title_tokens[i], self.avgdl_title)
                 + BODY_BOOST * self._field_score(qt, self.body_tokens[i], self.avgdl_body))
            if s < min_score:
                continue
            matched = sorted(t for t in qt
                             if t in self.title_tokens[i] or t in self.body_tokens[i])
            out.append((s, r, matched))
        out.sort(key=lambda x: -x[0])
        return out[:top]


def load_kb():
    return json.load(open(os.path.join(ROOT, 'data', 'knowledge_base.json')))
