import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cet6guess import decide, load_bank, score_chars
from cet6guess.rules import decide_longest, decide_shortest


def test_dataset_shape():
    bank = load_bank()
    assert len(bank) == 14, "expected 14 deduplicated papers"
    for pid, paper in bank.items():
        assert len(paper["qs"]) == 25, f"paper {pid} incomplete"
        for n, q in paper["qs"].items():
            assert len(q["opts"]) == 4, f"{pid} q{n} needs 4 options"
            assert q["ans"] in "ABCD", f"{pid} q{n} missing answer"


def test_no_duplicate_papers():
    """The seven reused sets must be gone."""
    bank = load_bank()
    for pid, paper in bank.items():
        for other in bank:
            if other == pid:
                continue
            same = sum(
                1
                for n in range(1, 26)
                if {o.strip() for o in paper["qs"][str(n)]["opts"].values()}
                == {o.strip() for o in bank[other]["qs"][str(n)]["opts"].values()}
            )
            assert same < 25, f"{pid} duplicates {other}"


def test_drops_longest_option():
    """The longest option should never be returned."""
    opts = {
        "A": "It was tiny and noisy.",
        "B": "It was warm and comfortable.",
        "C": "It was spacious, tranquil and beautifully decorated throughout.",
        "D": "It was shabby.",
    }
    assert decide(opts) != "C"


def test_hedge_word_wins():
    opts = {
        "A": "Workers show more emotional intelligence.",
        "B": "People often work in teams.",
        "C": "Workers use brains more than muscles.",
        "D": "The workplace is completely restructured now.",
    }
    assert decide(opts) == "B", "single hedge word should win"


def test_shortest_fallback():
    opts = {
        "A": "It is remarkably promising indeed.",
        "B": "It is full of competition from rivals.",
        "C": "It is quite profitable.",
        "D": "It is a negligible market for his company.",
    }
    assert decide(opts) == "C"


def test_tie_does_not_crash():
    opts = {"A": "It is good.", "B": "It is fine.", "C": "It is nice.", "D": "It is okay."}
    pick, chars, steps = decide(opts, explain=True)
    assert pick in "ABCD"
    assert any("tie" in s for s in steps), "tie should be reported"


def test_explain_returns_trace():
    opts = {
        "A": "Something rather long and wordy indeed.",
        "B": "Short.",
        "C": "Medium length option here.",
        "D": "Another option of medium size.",
    }
    pick, chars, steps = decide(opts, explain=True)
    assert pick == "B"
    assert len(steps) >= 2
    assert chars["B"] == len("Short.")


def test_accuracy_reproduces():
    """Guard against silent regressions in the headline number."""
    bank = load_bank()
    from cet6guess import evaluate

    hits = total = 0
    for paper in bank.values():
        for q in paper["qs"].values():
            hits += decide(q["opts"]) == q["ans"]
            total += 1
    acc = hits / total
    assert total == 350
    assert 0.42 < acc < 0.47, f"accuracy drifted to {acc:.3f}"


def test_longest_is_worse_than_random():
    """Documents the finding that the popular advice backfires."""
    bank = load_bank()
    from cet6guess import evaluate

    hits = total = 0
    for paper in bank.values():
        for q in paper["qs"].values():
            hits += decide_longest(q["opts"]) == q["ans"]
            total += 1
    assert hits / total < 0.25, "longest strategy should underperform random"


def test_shortest_baseline():
    bank = load_bank()
    hits = total = 0
    for paper in bank.values():
        for q in paper["qs"].values():
            hits += decide_shortest(q["opts"]) == q["ans"]
            total += 1
    acc = hits / total
    assert 0.40 < acc < 0.45, f"shortest baseline drifted to {acc:.3f}"