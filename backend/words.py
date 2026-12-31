"""How a message is cut into words. The same code is used for training and in the app."""
import re

import numpy as np

LENGTH = 60   # words of a message that are read
UNKNOWN = 1   # 0 is an empty place


def split(text):
    """Pieces as (word for the model, start, end). Every number becomes its length: 07123456789 -> #11, so the model sees "a long number"."""
    pieces = []
    for m in re.finditer(r"\d+|[a-z']+|[^\sa-z\d]", text.lower()):
        word = m.group()
        pieces.append((f"#{len(word)}" if word.isdigit() else word, m.start(), m.end()))
    return pieces[:LENGTH]


def numbers(text, vocabulary):
    ids = [vocabulary.get(w, UNKNOWN) for w, _, _ in split(text)] or [UNKNOWN]
    return np.array([ids], np.int64)
