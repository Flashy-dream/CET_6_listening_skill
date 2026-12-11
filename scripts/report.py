"""Reproduce every number quoted in the README."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cet6guess import decide, evaluate, load_bank, score_chars
from cet6guess.evaluate import by_exam
from cet6guess.rules import decide_letter, decide_longest, decide_shortest


def main():
    bank = load_bank()
    n_papers = len(bank)
    n_questions = sum(len(p["qs"]) for p in bank.values())

    print("=" * 64)
    print(f"{n_papers} papers, {n_questions} questions")
    print("=" * 64)

    strategies = [
        ("always A", lambda o: decide_letter(o, "A")),
        ("longest option", decide_longest),
        ("shortest option", decide_shortest),
        ("this rule", decide),
    ]

    results = {}
    for name, fn in strategies:
        hits, total, acc, per = evaluate(fn, bank)
        results[name] = (hits, total, acc, per)
        print(f"{name:18s} {hits:3d}/{total} = {acc:.3f}")

    print("\nper exam session")
    print(f"{'exam':10s}{'sets':>5s}{'questions':>11s}{'hits':>6s}{'acc':>8s}{'score':>7s}")
    per_exam = by_exam(results["this rule"][3], bank)
    for exam, (h, t, sets) in per_exam.items():
        print(f"{exam:10s}{sets:5d}{t:11d}{h:6d}{h/t:8.1%}{h/t*248.5:7.0f}")

    print("\nper paper")
    per_paper = results["this rule"][3]
    for pid in sorted(per_paper, key=int):
        h, t = per_paper[pid]
        a = results["always A"][3][pid][0]
        s = results["shortest option"][3][pid][0]
        l = results["longest option"][3][pid][0]
        print(f"  {bank[pid]['title'][:22]:24s} rule {h:2d}  "
              f"short {s:2d}  long {l:2d}  A {a:2d}")

    print("\nanswer position by character length")
    bank_pos = {0: 0, 1: 0, 2: 0, 3: 0}
    for p in bank.values():
        for q in p["qs"].values():
            chars = score_chars(q["opts"])
            rank = sum(1 for k in chars if chars[k] < chars[q["ans"]])
            bank_pos[rank] += 1
    for rank, label in enumerate(["shortest", "2nd", "3rd", "longest"]):
        c = bank_pos[rank]
        print(f"  {label:10s} {c:3d}  {c/n_questions:.1%}")

    total_score = results["this rule"][2] * 248.5
    print(f"\nexpected listening score: {total_score:.0f} / 248.5")


if __name__ == "__main__":
    main()