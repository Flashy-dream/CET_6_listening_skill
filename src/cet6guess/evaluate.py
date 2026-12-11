"""Scoring helpers: run any rule over the bundled dataset."""

import json
import os
from collections import defaultdict

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")


def load_bank(path=None):
    """Load the cleaned question bank (14 papers, 350 questions)."""
    path = path or os.path.join(DATA_DIR, "bank_clean.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def evaluate(rule, bank=None):
    """Run a rule over every question.

    The rule receives an options dict and returns a letter.
    Returns (hits, total, accuracy, per_paper) where per_paper maps
    paper id to a (hits, total) tuple.
    """
    bank = bank or load_bank()
    hits = total = 0
    per_paper = {}
    for pid, paper in bank.items():
        ph = pt = 0
        for q in paper["qs"].values():
            pick = rule(q["opts"])
            ph += pick == q["ans"]
            pt += 1
        per_paper[pid] = (ph, pt)
        hits += ph
        total += pt
    return hits, total, hits / total, per_paper


def by_exam(per_paper, bank=None):
    """Group per-paper results by exam session (e.g. '2023.12')."""
    import re

    bank = bank or load_bank()
    out = defaultdict(lambda: [0, 0, 0])
    for pid, (h, t) in per_paper.items():
        title = bank[pid]["title"]
        m = re.search(r"(\d{4})年(\d{1,2})月", title)
        key = f"{m.group(1)}.{int(m.group(2)):02d}"
        out[key][0] += h
        out[key][1] += t
        out[key][2] += 1
    return dict(sorted(out.items()))