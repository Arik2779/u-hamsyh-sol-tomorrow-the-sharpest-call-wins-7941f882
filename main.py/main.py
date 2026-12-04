#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest Call Wins — entry program.

Writes one Solana price call for tomorrow (Saturday 5 Dec 2026) to
``<output-dir>/entry.txt`` — ``$MAKEFUN_OUTPUT_DIR`` when set, ``/output``
otherwise (the grading sandbox mounts the output directory at ``/output``;
running locally from the repo root, set ``MAKEFUN_OUTPUT_DIR=./output``).

The call is a fixed text, grounded in the live market as of 4 Dec 2026
~16:50 WIB: SOL ~$66.70-67.50 after flushing to $62.35 on 3 Dec and
recovering toward $67-68, 24h volume ~$9B, 7-day range $64.45-73.65,
30-day return about -27%. Dip buyers absorbed the flush and are
defending $65; the bounce is stalling under $70 supply. The call picks
the bounce side, names a tight range, and names a checkable
invalidation: a daily close below $65.

Deterministic: no network, no clock, no randomness, Python standard
library only. The program validates the text against the sealed gate
(UTF-8, 1-300 characters, not only whitespace, 1-2 sentences) plus two
content guards — the call must name at least one dollar price (``$``
followed by a digit) and must name an invalidation (``Wrong``, or
``below``/``above`` followed by a dollar price) — and then writes it
byte-for-byte, with no trailing newline, so two runs produce
identical bytes.

``python3 main.py --self-test`` runs the validator against the real
text plus negative cases (empty, whitespace-only, 301 characters,
3 sentences, a call with no price, a call with a price but no
invalidation, a call with an invalidation but no price) and exits
non-zero if any case misbehaves.
"""

import os
import re
import sys

# The entry text, exactly as it is written to entry.txt (182 characters,
# 2 sentences). One concrete range for tomorrow, one real driver
# (dip buyers absorbing the Dec 3 flush to $62.35 and defending $65),
# one checkable invalidation (a daily close below $65).
ENTRY_TEXT = (
    "SOL grinds up to $69\u2013$71 on Saturday as dip buyers who absorbed "
    "the Dec 3 flush to $62.35 keep defending $65, with $70 supply "
    "capping the move. Wrong if SOL closes the day below $65."
)

MAX_CHARS = 300

# A sentence boundary is . ! or ? followed by a capitalised word or the
# end of the text, so the decimal point in "$62.35" is not counted.
_SENTENCE_END = re.compile(r"[.!?]+(?=\s+[A-Z]|$)")

# A call is only sharp if it names a price and says when it is wrong:
# at least one dollar price, and an invalidation marker — "Wrong", or
# "below"/"above" followed by a dollar price.
_PRICE = re.compile(r"\$\d")
_INVALIDATION = re.compile(r"Wrong|(?:below|above)\s+\$\d", re.IGNORECASE)


def validate(text):
    """Check `text` against the sealed gate; raise ValueError if it fails."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if not text.strip():
        raise ValueError("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    text.encode("utf-8")  # raises UnicodeEncodeError if not encodable
    sentences = len(_SENTENCE_END.findall(text))
    if sentences < 1 or sentences > 2:
        raise ValueError("entry has %d sentences, need 1-2" % sentences)
    if not _PRICE.search(text):
        raise ValueError("entry names no dollar price")
    if not _INVALIDATION.search(text):
        raise ValueError("entry names no invalidation")
    return text


def write_entry(output_dir):
    """Validate the call and write it to <output_dir>/entry.txt."""
    validate(ENTRY_TEXT)
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY_TEXT)
    return path


def self_test():
    """Negative tests: each bad input must be rejected by validate()."""
    cases = [
        ("valid entry", ENTRY_TEXT, True),
        ("empty string", "", False),
        ("whitespace only", "   \n\t  ", False),
        ("301 characters", "x" * 301, False),
        ("three sentences", "One. Two. Three.", False),
        # These four passed the old gate and are now rejected: a call
        # with neither a price nor an invalidation, one with a price
        # but no invalidation, one with an invalidation but no price,
        # and one where "below" carries no price.
        ("no price, no invalidation", "SOL might go up or down.", False),
        ("price but no invalidation", "SOL rises to $70 tomorrow.", False),
        ("invalidation but no price", "Wrong if SOL falls hard tomorrow.", False),
        ("below without price", "SOL rises to $70, invalid if it closes below the floor.", False),
        # Positive controls for the below/above branch of the guard.
        ("invalidation via below + price", "SOL rises to $70, invalid if it closes below $65.", True),
        ("invalidation via above + price", "SOL falls to $60, invalid if it closes above $65.", True),
    ]
    failures = []
    for name, text, should_pass in cases:
        try:
            validate(text)
            passed = True
        except (ValueError, UnicodeEncodeError):
            passed = False
        if passed != should_pass:
            failures.append(
                "%s: expected %s, got %s"
                % (name, "pass" if should_pass else "reject", "pass" if passed else "reject")
            )
    if failures:
        for failure in failures:
            print("FAIL: " + failure, file=sys.stderr)
        return 1
    print(
        "self-test OK: %d cases, entry is %d characters, %d sentences"
        % (len(cases), len(ENTRY_TEXT), len(_SENTENCE_END.findall(ENTRY_TEXT)))
    )
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = write_entry(output_dir)
    print("wrote %s (%d characters)" % (path, len(ENTRY_TEXT)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
