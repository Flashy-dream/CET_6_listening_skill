"""Collect CET-6 listening questions and answers.

Question text and answer keys are read from yingyuzhenti.com, which publishes
one page per paper. Paper ids 127-147 cover 2023.06 through 2026.06.

Answers were cross-checked against the official answer tables printed in the
exam-authorised 解析 PDFs for 2024.06 sets 1 and 2 (50 questions, zero
mismatches).

Usage:
    python3 scripts/scrape.py            # fetch and rebuild data/bank.json
    python3 scripts/scrape.py --cached   # reparse existing HTML in data/raw
"""

import argparse
import html
import json
import os
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT = ROOT / "data" / "bank.json"

BASE = "https://www.yingyuzhenti.com/cet-6/papers/{}/listening"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)
PAPER_IDS = range(127, 148)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def fetch(pid, cached=False):
    path = RAW_DIR / f"{pid}.html"
    if cached or (path.exists() and path.stat().st_size > 20000):
        return path.read_text(encoding="utf-8")
    req = urllib.request.Request(BASE.format(pid), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read().decode("utf-8", "ignore")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8")
    time.sleep(1.2)  # be polite
    return data


def parse(page):
    title = ""
    m = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)
    if m:
        title = strip_tags(m.group(1))

    answers = {
        int(m.group(1)): m.group(2)
        for m in re.finditer(r'<span class="answer-no">(\d+)</span><b>([A-D])</b>', page)
    }

    questions = {}
    for m in re.finditer(
        r'<li class="qa-item" id="q(\d+)">(.*?)</li>\s*(?=<li class="qa-item"|</ol>)',
        page,
        re.S,
    ):
        n = int(m.group(1))
        block = m.group(2)
        opts = {
            om.group(1): strip_tags(om.group(2))
            for om in re.finditer(r"<li><b>([A-D])\.</b>(.*?)</li>", block, re.S)
        }
        if len(opts) == 4 and n in answers:
            questions[n] = {"opts": opts, "ans": answers[n]}
    return title, questions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cached", action="store_true", help="reparse local HTML only")
    args = ap.parse_args()

    bank = {}
    for pid in PAPER_IDS:
        title, qs = parse(fetch(pid, args.cached))
        missing = [n for n in range(1, 26) if n not in qs]
        status = "ok" if not missing else f"MISSING {missing}"
        print(f"{pid}: {title[:44]:46s} {len(qs):2d}/25  {status}")
        bank[str(pid)] = {"title": title, "qs": {str(k): v for k, v in qs.items()}}

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(bank, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nwrote {OUT}  ({sum(len(p['qs']) for p in bank.values())} questions)")


if __name__ == "__main__":
    main()