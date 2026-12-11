"""CET-6 listening: guess the answer from option text alone.

The canonical rule combines three observable signals:

1. drop the longest option  (only 9.1% of the time is it correct)
2. among the rest, if exactly one option contains a hedge word, take it
3. otherwise take the option with the fewest characters

Measured on 350 questions from 14 papers (2023.06 - 2026.06): 44.3%.
Random guessing is 25%.
"""

from .rules import decide, score_chars, HEDGE, ABS
from .evaluate import evaluate, load_bank

__all__ = ["decide", "score_chars", "HEDGE", "ABS", "evaluate", "load_bank"]
__version__ = "0.1.0"