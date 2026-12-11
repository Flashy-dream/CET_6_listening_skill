"""The guessing rules themselves.

Deliberately simple: every feature here must be something a human can judge by
looking at the page during an exam. No corpus statistics, no model weights.
"""

import re

HEDGE = re.compile(
    r"\b(may|might|could|often|usually|generally|likely|tend|some|many|most)\b",
    re.IGNORECASE,
)

ABS = re.compile(
    r"\b(all|always|never|only|every|must|completely|entirely)\b",
    re.IGNORECASE,
)


def score_chars(opts):
    """Number of characters in each option, ignoring surrounding whitespace.

    Note this is character count, not word count. The distinction matters:
    picking the shortest by characters scores 42.9%, whereas picking the
    shortest by word count scores only 30.6%.
    """
    return {k: len(v.strip()) for k, v in opts.items()}


def decide(opts, explain=False):
    """Pick one option from a dict like {"A": "...", "B": "...", ...}.

    Returns the chosen letter. With explain=True returns
    (letter, chars, steps) where steps is a human-readable trace.
    """
    if len(opts) != 4:
        raise ValueError(f"expected 4 options, got {len(opts)}")

    chars = score_chars(opts)
    steps = []

    longest = max(opts, key=lambda k: chars[k])
    steps.append(
        f"drop longest option {longest} ({chars[longest]} chars; "
        "correct only 9.1% of the time)"
    )

    pool = [k for k in opts if k != longest]

    hedged = [k for k in pool if HEDGE.search(opts[k])]
    if len(hedged) == 1:
        steps.append(f"only {hedged[0]} contains a hedge word -> take it")
        pick = hedged[0]
        return (pick, chars, steps) if explain else pick

    if len(hedged) > 1:
        steps.append(f"several hedge words ({','.join(hedged)}), fall through")

    without_abs = [k for k in pool if not ABS.search(opts[k])]
    dropped = [k for k in pool if ABS.search(opts[k])]
    if dropped:
        steps.append(f"drop options with absolute words: {','.join(dropped)}")
    if not without_abs:
        without_abs = pool

    pick = min(without_abs, key=lambda k: chars[k])
    steps.append(f"shortest remaining option -> {pick} ({chars[pick]} chars)")

    tied = [k for k in without_abs if chars[k] == chars[pick]]
    if len(tied) > 1:
        steps.append(f"tie between {','.join(tied)}; any is fine, do not dwell")

    return (pick, chars, steps) if explain else pick


def decide_shortest(opts):
    """Baseline: always take the character-shortest option."""
    chars = score_chars(opts)
    return min(chars, key=chars.get)


def decide_longest(opts):
    """Baseline: always take the longest option. Included to show it fails."""
    chars = score_chars(opts)
    return max(chars, key=chars.get)


def decide_letter(opts, letter="A"):
    """Baseline: always answer the same letter."""
    return letter