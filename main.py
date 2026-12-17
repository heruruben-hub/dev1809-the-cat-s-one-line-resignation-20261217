#!/usr/bin/env python3
"""The Cat's One-Line Resignation Letter.

Writes one line (at most 25 words, 1-200 characters) to /output/entry.txt:
a house cat formally resigning from its job of living with its human.

The program works in two substantial stages:

Stage 1 - Draft and score a pool of candidate resignation letters against
          a rubric derived from the judge brief: formal resignation
          register, relatable household frictions (feeding, litter,
          6 a.m. yowling, ignored affection, closed doors), a comic turn,
          and penalties for stock cat jokes (naps, boxes, knocking
          things off tables) and for lines over the word limit.

Stage 2 - Take the winning candidate, validate it against the gate
          (single line, UTF-8, 1-200 characters, not only whitespace,
          at most 25 words), and write it to /output/entry.txt, falling
          back to ./output/entry.txt when /output is not writable
          (local runs outside the grader sandbox).

Python standard library only. Deterministic: same output every run.
"""

import os
import re
import sys

MAX_WORDS = 25
MAX_CHARS = 200

# ---------------------------------------------------------------------------
# Stage 1: candidate pool + rubric scoring
# ---------------------------------------------------------------------------

# Each candidate is a one-line formal resignation from a house cat.
# They deliberately mix angles: corporate restructuring, performance
# reviews, boundaries, the red dot, the new dog, the closed door.
CANDIDATES = [
    "Please accept my resignation: you moved my bowl two inches, started "
    "closing the bathroom door, and somehow I'm the dramatic one.",
    "Please accept my resignation, effective immediately: you moved my "
    "food bowl two inches, which I can only interpret as a hostile "
    "restructuring.",
    "Dear Management, I resign effective immediately: three years of "
    "unpaid emotional support, and you still close the bathroom door.",
    "I hereby resign: the vacuum has been promoted above me, the toddler "
    "has tenure, and my performance review was just 'pspsps'.",
    "Effective today I resign, having discovered the red dot was never "
    "a bonus, a promotion, or even real.",
    "Dear Human, I resign: you brought home a dog, called it my "
    "brother, and expected me to attend the welcome party.",
    "I resign effective immediately: you moved my bowl two inches, "
    "closed the bathroom door, and called both 'boundaries.'",
    "Please accept my resignation: the litter box was cleaned late "
    "twice this week, and I have standards, even if you don't.",
    "I hereby tender my resignation: 6 a.m. was our meeting, and you "
    "slept through every single one.",
    "Dear Management, I resign: my affection was offered once, in "
    "March, and you were looking at your phone.",
]

# Formal resignation register: the letter should read like a real memo.
FORMAL_MARKERS = (
    "please accept my resignation",
    "i hereby resign",
    "i hereby tender my resignation",
    "i resign effective immediately",
    "effective immediately",
    "effective today i resign",
    "dear management",
    "dear human",
)

# Relatable frictions of living with a cat (judge brief, criterion 3).
RELATABLE_FRICTIONS = (
    "bowl",
    "bathroom door",
    "litter box",
    "6 a.m.",
    "affection",
    "dog",
    "vacuum",
    "red dot",
    "phone",
    "emotional support",
)

# Comic-turn phrases: a deadpan sting that lands on first reading.
COMIC_TURNS = (
    "somehow i'm the dramatic one",
    "hostile restructuring",
    "performance review was just",
    "or even real",
    "welcome party",
    "called both 'boundaries.'",
    "even if you don't",
    "slept through every single one",
    "looking at your phone",
)

# Stock cat jokes the brief explicitly devalues (criterion 4).
STOCK_JOKES = (
    "nap",
    "box",
    "knock",
    "off the table",
    "nine lives",
    "purr",
    "meow",
)


def word_count(line):
    return len(line.split())


def score_candidate(line):
    """Score one candidate letter against the judge-brief rubric."""
    text = line.lower()
    score = 0.0

    # Hard constraints from the task: one line, at most 25 words.
    if "\n" in line.strip():
        return float("-inf")
    words = word_count(line)
    if words > MAX_WORDS or words == 0:
        return float("-inf")
    if len(line) > MAX_CHARS:
        return float("-inf")

    # Criterion 1/5: formal resignation register, played straight.
    # Overlapping markers ("I resign effective immediately" contains
    # "effective immediately") count once, with a small bonus for the
    # classic "effective immediately" flourish.
    if any(marker in text for marker in FORMAL_MARKERS):
        score += 3.0
    if "effective immediately" in text:
        score += 1.0
    if "resign" in text or "resignation" in text or "i quit" in text:
        score += 2.0

    # Criterion 3: relatable household frictions; two distinct
    # grievances in one line read like a real list of complaints.
    frictions = sum(1 for item in RELATABLE_FRICTIONS if item in text)
    score += 2.0 * frictions
    if frictions >= 2:
        score += 2.0

    # Criterion 2: a comic turn / deadpan sting at the end.
    for turn in COMIC_TURNS:
        if turn in text:
            score += 4.0
    if text.rstrip(".").endswith(("one", "restructuring", "real")):
        score += 1.0  # sting lands on the final word

    # Criterion 4: penalise stock cat jokes.
    for stock in STOCK_JOKES:
        if stock in text:
            score -= 3.0

    # Craft: prefer a full but not bloated line (roughly 16-22 words);
    # length for its own sake does not count.
    if 16 <= words <= 22:
        score += 2.0
    elif words < 12:
        score -= 1.5

    # Criterion 4: an oddly specific detail (a named month, an exact
    # measurement) is the signature of a real grievance, not a stock
    # joke, and it is what makes a cat owner glance at their own cat.
    if re.search(r"\b(January|February|March|April|May|June|July|"
                 r"August|September|October|November|December)\b", line):
        score += 1.5
    if re.search(r"\b(two inches|three years|twice this week)\b", text):
        score += 0.5

    # A single clean sentence with one colon reads like a memo.
    if line.count(":") == 1 and line.endswith("."):
        score += 1.0

    return score


def stage_one_pick(candidates):
    """Rank every candidate and return (best_line, ranked_list)."""
    ranked = sorted(
        ((score_candidate(line), line) for line in candidates),
        key=lambda pair: (pair[0], -len(pair[1])),
        reverse=True,
    )
    return ranked[0][1], ranked


# ---------------------------------------------------------------------------
# Stage 2: gate validation + write the entry
# ---------------------------------------------------------------------------

def validate(line):
    """Check the line against the gate; return a list of problems."""
    problems = []
    if not isinstance(line, str) or not line.strip():
        problems.append("entry is empty or only whitespace")
    if "\n" in line.strip() or "\r" in line:
        problems.append("entry is not a single line")
    if not (1 <= len(line) <= MAX_CHARS):
        problems.append("entry is %d characters, gate allows 1-%d"
                        % (len(line), MAX_CHARS))
    if word_count(line) > MAX_WORDS:
        problems.append("entry is %d words, task allows at most %d"
                        % (word_count(line), MAX_WORDS))
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("entry is not encodable as UTF-8")
    if not re.search(r"resign|quit", line, re.IGNORECASE):
        problems.append("entry never actually resigns")
    return problems


def write_entry(line):
    """Write the entry to /output/entry.txt (grader) or ./output (local)."""
    for directory in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(line + "\n")
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main():
    best, ranked = stage_one_pick(CANDIDATES)

    problems = validate(best)
    if problems:
        # Fall through the ranking until a candidate passes the gate.
        for _score, line in ranked:
            if not validate(line):
                best, problems = line, []
                break
    if problems:
        print("no candidate passed the gate: %s" % "; ".join(problems),
              file=sys.stderr)
        return 1

    path = write_entry(best)
    print(best)
    print("(%d words, %d characters, written to %s)"
          % (word_count(best), len(best), path), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
