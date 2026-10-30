# -*- coding: UTF-8 -*-
# chordgenerator.py: Generating tables of chords associated with scales.
#
# Copyright (c) 2008-2026 Peter Murphy <peterkmurphy@gmail.com>
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright
#       notice, this list of conditions and the following disclaimer in the
#       documentation and/or other materials provided with the distribution.
#     * The names of its contributors may not be used to endorse or promote
#       products derived from this software without specific prior written
#       permission.
#
# THIS SOFTWARE IS PROVIDED BY THE CONTRIBUTORS ''AS IS'' AND ANY
# EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE CONTRIBUTORS BE LIABLE FOR ANY
# DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
# ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
#
# This software was originally written by Peter Murphy (2008). It has been
# updated in 2011 to use the associated musictheory classes. Updated for 2011.
#
# The goal of this utility is to find all the possible chords (major, minor,
# 7th) in common diatonic scales (such as Major and Harmonic Minor).  The
# results are tables that can be displayed in an HTML file.

"""Builds HTML-oriented tables of chords belonging to a scale."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Literal

from . import chords as _chords  # noqa: F401 — registers chords on WestTemp
from .musutility import seqtostr
from .temperament import M_FLAT, M_SHARP, NSEQ_CHORD, NSEQ_SCALE, WestTemp

# ---------------------------------------------------------------------------
# Scale-table sonorities (slice catalog)
#
# Distinct from ``CHORDTYPE_DICT`` in ``chords.py``, which supplies
# ``nseq_nat_posns`` for *chord spelling* at registration time.
#
# ``SONORITY_SLICES`` maps a **display row label** → 0-based degree indices
# used to subslice a scale. Indices ≥ ``len(scale)`` wrap via ``% len(scale)``.
# Sonority labels use 1-based degrees plus a gloss
# (e.g. ``1–3–5 (Triad chords)``, ``1–3–5–7 (Four Notes IV)``).
# ---------------------------------------------------------------------------


def sonority_label(indices_0: Sequence[int], gloss: str) -> str:
    """Builds ``1–3–5 (gloss)`` from 0-based indices."""
    degrees = "\u2013".join(str(i + 1) for i in indices_0)
    return f"{degrees} ({gloss})"


# http://code.activestate.com/recipes/81611-roman-numerals/
def int_to_roman(value: int) -> str:
    """Converts a positive integer to Roman numerals.

    Adapted from Paul Winkler's ActiveState recipe.

    Example::

        int_to_roman(1999) == "MCMXCIX"

    Args:
        value: Integer to convert (historically expected in ``1..3999``).

    Returns:
        Uppercase Roman numeral string for *value*.
    """
    ints = (1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1)
    nums = ("M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I")
    result = ""
    remaining = value
    for i in range(len(ints)):
        count = int(remaining / ints[i])
        result += nums[i] * count
        remaining -= ints[i] * count
    return result


OCTATONIC_SIZE_NAME: dict[int, str] = {
    2: "Interval",
    3: "Triad",
    4: "Four Notes",
    5: "Five Notes",
    6: "Six Notes",
    7: "Seven Notes",
}


def octatonic_sonority_gloss(indices_0: Sequence[int], ordinal: int) -> str:
    """Builds the gloss ``Interval II`` / ``Four Notes V`` from slice length."""
    size_name = OCTATONIC_SIZE_NAME[len(indices_0)]
    return f"{size_name} {int_to_roman(ordinal)}"


# Heptatonic slices. Ordered by ascending slice length, then lexicographic
# 0-based indices (labels/glosses unchanged).
HEPTATONIC_DEFS: list[tuple[list[int], str]] = [
    ([0, 2], "Power Third"),
    ([0, 3], "Power Fourth"),
    ([0, 4], "Power chords"),
    ([0, 5], "Power Sixth"),
    ([0, 1, 3], "Suspended Fourth chords"),
    ([0, 1, 4], "Suspended Second chords"),
    ([0, 1, 5], "Suspended Sixth chords"),
    ([0, 2, 4], "Triad chords"),
    ([0, 2, 6], "Seventh no fifth chords"),
    ([0, 3, 4], "Suspended chords"),
    ([0, 4, 6], "Seventh no third chords"),
    ([0, 1, 2, 5], "Thirteenth no fifth no seventh no eleventh chords"),
    ([0, 1, 3, 5], "Thirteenth no third no fifth no seventh chords"),
    ([0, 2, 3, 5], "Eleventh no fifth no seventh no ninth chords"),
    ([0, 2, 4, 5], "Sixth chords"),
    ([0, 2, 4, 6], "Seventh chords"),
    ([0, 2, 4, 8], "Added Ninth chords"),
    ([0, 2, 4, 10], "Added Eleventh chords"),
    ([0, 2, 5, 6], "Sixth / Seventh no fifth chords"),
    ([0, 2, 6, 10], "Eleventh no fifth no ninth chords"),
    ([0, 2, 8, 10], "Eleventh no fifth no seventh chords"),
    ([0, 3, 4, 5], "Suspended added sixth chords"),
    ([0, 3, 4, 6], "Suspended Seventh chords"),
    ([0, 4, 5, 6], "Sixth / Seventh no third chords"),
    ([0, 4, 5, 8], "Ninth no third no seventh chords"),
    ([0, 4, 6, 8], "Ninth no third chords"),
    ([0, 4, 8, 10], "Eleventh no third no seventh chords"),
    ([0, 6, 8, 10], "Eleventh no third no fifth chords"),
    ([0, 2, 4, 5, 6], "Sixth / Seventh chords"),
    ([0, 2, 4, 5, 8], "Sixth/Ninth chords"),
    ([0, 2, 4, 6, 8], "Ninth chords"),
    ([0, 2, 4, 6, 10], "Eleventh no ninth chords"),
    ([0, 2, 4, 8, 10], "Eleventh no seventh chords"),
    ([0, 2, 4, 10, 12], "Thirteenth no seventh no ninth chords"),
    ([0, 2, 6, 8, 10], "Eleventh no fifth chords"),
    ([0, 2, 6, 8, 12], "Thirteenth no fifth no eleventh chords"),
    ([0, 2, 6, 10, 12], "Thirteenth no fifth no ninth chords"),
    ([0, 2, 8, 10, 12], "Thirteenth no fifth no seventh chords"),
    ([0, 4, 6, 8, 10], "Eleventh no third chords"),
    ([0, 4, 8, 10, 12], "Thirteenth no third no seventh chords"),
    ([0, 6, 8, 10, 12], "Thirteenth no third no fifth chords"),
    ([0, 2, 4, 6, 8, 10], "Eleventh chords"),
    ([0, 2, 4, 6, 8, 12], "Thirteenth no eleventh chords"),
    ([0, 2, 4, 6, 10, 12], "Thirteenth no ninth chords"),
    ([0, 2, 6, 8, 10, 12], "Thirteenth no fifth chords"),
    ([0, 4, 6, 8, 10, 12], "Thirteenth no third chords"),
    ([0, 2, 4, 6, 8, 10, 12], "Thirteenth chords"),
]

# Reserve — not used in tables.
HEPTATONIC_RESERVE: list[tuple[list[int], str]] = [
    ([0, 2, 3], "Diminish 5th / Major Flat 5th / Suspend Flat 5th"),
    ([0, 2, 5], "Augment / Minor / Minor Sharp 5th"),
    ([0, 3, 5], "Augment / Major / Suspend Sharp 5th"),
    ([0, 3, 6], "Power Fourth Add 6th / Major Add 6th No 5th"),
    ([0, 4, 5], "Suspend Sharp 4th / Suspend Sharp 4th Sharp 5th"),
    ([0, 5, 6], "Sixths / Sevenths no third fifth chords"),
    ([0, 3, 5, 6], "7th Sharp 5th / Suspend 7th Sharp 5th"),
    ([0, 2, 4, 8, 10, 12], "Thirteenth no seventh chords"),
]

# Diminished / octatonic slices. Ordered by ascending slice length, then
# lexicographic 0-based indices. Extension tones use compound indices
# (9, 11, 12, 14, …); ``% 8`` unchanged. Labels are
# ``1–… (Interval II)`` / ``1–… (Four Notes V)`` via ``sonority_label`` and
# ``octatonic_sonority_gloss``.
DIMINISHED_IDXS: list[list[int]] = [
    [0, 3],
    [0, 4],
    [0, 5],
    [0, 1, 3],
    [0, 1, 4],
    [0, 1, 5],
    [0, 2, 4],
    [0, 2, 5],
    [0, 2, 6],
    [0, 2, 11],
    [0, 3, 4],
    [0, 3, 5],
    [0, 3, 6],
    [0, 4, 5],
    [0, 4, 6],
    [0, 5, 6],
    [0, 1, 3, 4],
    [0, 1, 3, 5],
    [0, 1, 4, 6],
    [0, 2, 4, 6],
    [0, 2, 4, 7],
    [0, 2, 4, 9],
    [0, 2, 4, 13],
    [0, 2, 5, 6],
    [0, 2, 5, 7],
    [0, 2, 5, 9],
    [0, 3, 4, 6],
    [0, 3, 4, 7],
    [0, 3, 4, 9],
    [0, 3, 4, 10],
    [0, 3, 4, 13],
    [0, 3, 5, 6],
    [0, 3, 5, 7],
    [0, 3, 5, 9],
    [0, 3, 5, 10],
    [0, 4, 5, 6],
    [0, 4, 5, 7],
    [0, 2, 4, 5, 9],
    [0, 2, 4, 6, 9],
    [0, 2, 4, 7, 9],
    [0, 2, 5, 6, 9],
    [0, 2, 5, 7, 9],
    [0, 3, 4, 6, 9],
    [0, 3, 4, 6, 10],
    [0, 3, 4, 7, 9],
    [0, 3, 4, 7, 10],
    [0, 3, 5, 6, 9],
    [0, 3, 5, 6, 10],
    [0, 3, 5, 7, 9],
    [0, 3, 5, 7, 10],
    [0, 2, 4, 6, 9, 11],
    [0, 2, 4, 7, 9, 11],
    [0, 2, 5, 7, 9, 11],
    [0, 2, 5, 7, 9, 12],
    [0, 3, 5, 7, 9, 12],
    [0, 3, 5, 7, 10, 12],
    [0, 2, 4, 7, 9, 11, 13],
    [0, 2, 4, 7, 9, 11, 14],
    [0, 2, 5, 7, 9, 11, 14],
    [0, 2, 5, 7, 9, 12, 14],
    [0, 3, 5, 7, 9, 12, 14],
    [0, 3, 5, 7, 10, 12, 14],
]

# Reserve — not used in tables (no named chords for these slices).
DIMINISHED_RESERVE: list[tuple[list[int], str]] = [
    ([0, 1, 6], "Triad Reserve"),
    ([0, 2, 3, 6], "Four Notes Reserve"),
]

SONORITY_SLICES: dict[str, list[int]] = {}
HEPTATONIC_SONORITIES: list[str] = []
HEPTATONIC_SONORITIES_RESERVE: list[str] = []
DIMINISHED_SONORITIES: list[str] = []
DIMINISHED_SONORITIES_RESERVE: list[str] = []

for idxs, gloss in HEPTATONIC_DEFS:
    label = sonority_label(idxs, gloss)
    SONORITY_SLICES[label] = list(idxs)
    HEPTATONIC_SONORITIES.append(label)

for idxs, gloss in HEPTATONIC_RESERVE:
    label = sonority_label(idxs, gloss)
    SONORITY_SLICES[label] = list(idxs)
    HEPTATONIC_SONORITIES_RESERVE.append(label)

octatonic_ordinal_by_size: dict[int, int] = {}
for idxs in DIMINISHED_IDXS:
    size = len(idxs)
    octatonic_ordinal_by_size[size] = octatonic_ordinal_by_size.get(size, 0) + 1
    gloss = octatonic_sonority_gloss(idxs, octatonic_ordinal_by_size[size])
    label = sonority_label(idxs, gloss)
    SONORITY_SLICES[label] = list(idxs)
    DIMINISHED_SONORITIES.append(label)

for idxs, gloss in DIMINISHED_RESERVE:
    label = sonority_label(idxs, gloss)
    SONORITY_SLICES[label] = list(idxs)
    DIMINISHED_SONORITIES_RESERVE.append(label)

# Backward-compatible alias (prefer ``DIMINISHED_SONORITIES``).
OCTATONIC_SONORITIES = DIMINISHED_SONORITIES

# Display-priority bands for Chord Generator (Essential / Important / All).
# Priority is keyed by 0-based slice idxs so label renames do not drift.
HEPTATONIC_PRIORITY_1_IDXS: frozenset[tuple[int, ...]] = frozenset(
    {
        (0, 2),
        (0, 3),
        (0, 4),
        (0, 5),
        (0, 1, 4),
        (0, 2, 4),
        (0, 3, 4),
        (0, 2, 4, 5),
        (0, 2, 4, 6),
        (0, 2, 4, 8),
        (0, 2, 4, 10),
        (0, 3, 4, 6),
        (0, 2, 4, 5, 6),
        (0, 2, 4, 5, 8),
        (0, 2, 4, 6, 8),
        (0, 2, 4, 6, 8, 10),
        (0, 2, 4, 6, 8, 10, 12),
    }
)
HEPTATONIC_PRIORITY_2_IDXS: frozenset[tuple[int, ...]] = frozenset(
    {
        (0, 3, 4, 5),
        (0, 2, 3, 5),
        (0, 1, 3),
        (0, 2, 5, 6),
        (0, 4, 6, 8),
        (0, 4, 8, 10),
        (0, 1, 3, 5),
        (0, 2, 6, 10),
        (0, 1, 5),
        (0, 1, 2, 5),
        (0, 2, 6, 8, 12),
        (0, 4, 6, 8, 10),
        (0, 4, 5, 8),
        (0, 2, 6, 10, 12),
    }
)
OCTATONIC_PRIORITY_1_IDXS: frozenset[tuple[int, ...]] = frozenset(
    {
        (0, 4),
        (0, 2, 4),
        (0, 2, 6),
        (0, 4, 6),
        (0, 2, 4, 6),
        (0, 3),
        (0, 5),
        (0, 2, 5),
        (0, 3, 4),
        (0, 3, 5),
        (0, 3, 6),
        (0, 4, 5),
        (0, 2, 4, 7),
        (0, 2, 5, 6),
        (0, 2, 5, 7),
        (0, 3, 4, 7),
        (0, 3, 5, 7),
        (0, 2, 4, 7, 9),
        (0, 2, 5, 7, 9),
    }
)
OCTATONIC_PRIORITY_2_IDXS: frozenset[tuple[int, ...]] = frozenset(
    {
        (0, 1, 4),
        (0, 1, 5),
        (0, 1, 3, 4),
        (0, 1, 3, 5),
        (0, 2, 4, 9),
        (0, 2, 4, 13),
        (0, 2, 5, 9),
        (0, 3, 4, 6),
        (0, 3, 4, 9),
        (0, 3, 4, 10),
        (0, 3, 4, 13),
        (0, 3, 5, 6),
        (0, 3, 5, 9),
        (0, 3, 5, 10),
        (0, 4, 5, 6),
        (0, 4, 5, 7),
        (0, 2, 4, 6, 9),
        (0, 2, 5, 6, 9),
        (0, 2, 5, 7, 9, 12),
        (0, 2, 5, 7, 9, 12, 14),
    }
)

SONORITY_PRIORITY: dict[str, int] = {}
for label in HEPTATONIC_SONORITIES:
    idxs = tuple(SONORITY_SLICES[label])
    if idxs in HEPTATONIC_PRIORITY_1_IDXS:
        SONORITY_PRIORITY[label] = 1
    elif idxs in HEPTATONIC_PRIORITY_2_IDXS:
        SONORITY_PRIORITY[label] = 2
    else:
        SONORITY_PRIORITY[label] = 3
for label in DIMINISHED_SONORITIES:
    idxs = tuple(SONORITY_SLICES[label])
    if idxs in OCTATONIC_PRIORITY_1_IDXS:
        SONORITY_PRIORITY[label] = 1
    elif idxs in OCTATONIC_PRIORITY_2_IDXS:
        SONORITY_PRIORITY[label] = 2
    else:
        SONORITY_PRIORITY[label] = 3

# UI / API names → maximum included priority band.
SONORITY_PRIORITY_LEVELS: dict[str, int] = {
    "essential": 1,
    "important": 2,
    "all": 3,
}


def resolve_sonority_priority_level(level: str | int | None) -> int:
    """Maps ``essential`` / ``important`` / ``all`` (or 1–3) to a max priority."""
    if level is None:
        return 3
    if isinstance(level, int):
        if level not in (1, 2, 3):
            raise ValueError(f"priority must be 1, 2, or 3; got {level!r}")
        return level
    key = str(level).strip().lower()
    if key not in SONORITY_PRIORITY_LEVELS:
        raise ValueError(
            f"priority must be one of {sorted(SONORITY_PRIORITY_LEVELS)}; got {level!r}"
        )
    return SONORITY_PRIORITY_LEVELS[key]


def filter_sonorities_by_priority(
    labels: Sequence[str],
    level: str | int | None = "all",
) -> list[str]:
    """Keeps sonority labels whose priority is ≤ the resolved *level*."""
    max_priority = resolve_sonority_priority_level(level)
    return [
        name
        for name in labels
        if SONORITY_PRIORITY.get(name, 3) <= max_priority
    ]


def sonorities_for_nseq_len(
    n: int,
    priority: str | int | None = "all",
) -> list[str]:
    """Returns the sonority display-label list for a scale with *n* degrees.

    Eight-note (diminished / octatonic) scales use ``DIMINISHED_SONORITIES``.
    All other lengths fall back to ``HEPTATONIC_SONORITIES``.

    *priority* is ``essential`` (1), ``important`` (1–2), or ``all`` (1–3).
    """
    if n == 8:
        labels = list(DIMINISHED_SONORITIES)
    else:
        labels = list(HEPTATONIC_SONORITIES)
    return filter_sonorities_by_priority(labels, priority)


def sonorities_for_scale(
    scale: object,
    priority: str | int | None = "all",
) -> list[str]:
    """Returns sonorities for *scale* from ``len(scale.nseq_posn)``."""
    return sonorities_for_nseq_len(
        len(scale.nseq_posn), priority=priority  # type: ignore[attr-defined]
    )


# Roman numerals are used for the table headers.

# Following routine comes from "Roman Numerals (Python recipe)".
# Author: Paul Winkler on Sun, 14 Oct 2001. See:
def make_roman_numeral_list(num: int) -> list[str]:
    """Returns Roman numerals from ``I`` through the numeral for *num*.

    Args:
        num: Inclusive upper bound (Arabic).

    Returns:
        List of Roman numeral strings of length *num*.
    """
    return [int_to_roman(i) for i in range(1, num + 1)]


# In Django, do we print out abbreviations or full chord names?

PRINT_ABBRV = 0
PRINT_FNAME = 1
PRINT_BOTH = 2


class scale_chords:
    """All chords associated with one scale, for tabular display."""

    def __init__(
        self,
        full_name: str,
        key: str,
        full_notes: Sequence[str | None],
        table_title: Sequence[str],
    ) -> None:
        """Creates an empty chord table for a scale.

        Args:
            full_name: Scale name (for example ``"Dorian"``).
            key: A key used for the table.
            full_notes: Note names of the full scale in *key*.
            table_title: Column headers (typically Roman numerals).
        """
        self.full_name = full_name
        self.key = key
        self.full_notes = list(full_notes)
        self.table_title = list(table_title)
        self.rows: list[scale_chordrow] = []


class scale_chordrow:
    """One row (one sonority) in a scale-chord table."""

    def __init__(self, chord_type: str) -> None:
        """Creates an empty row for *chord_type*.

        Args:
            chord_type: Display sonority label (key of ``SONORITY_SLICES``).
        """
        self.chord_type = chord_type
        self.notes: list[scale_chordcell] = []


class scale_chordcell:
    """One cell in a scale-chord table: names plus chord tones."""

    def __init__(
        self,
        chordname_1: str,
        chordname_2: str,
        notes: Sequence[str | None],
    ) -> None:
        """Creates a cell.

        Args:
            chordname_1: Full chord name (may be empty if unmatched).
            chordname_2: Chord abbreviation (may be empty).
            notes: Note names in the cell.
        """
        self.chordname_1 = chordname_1
        self.chordname_2 = chordname_2
        self.notes = list(notes)


def makebaserep(notex: str, base: int = 0) -> str:
    """Maps a note name to a numeric degree string with accidentals.

    Example::

        makebaserep("C", base=1) uses C as degree 1.

    Args:
        notex: Note name to convert.
        base: Offset added to the natural-letter index (``0`` keeps
            zero-based numbering).

    Returns:
        Degree string such as ``"1"``, ``"2♭"``, or ``"2#"``.

    Raises:
        ValueError: If *notex* cannot be parsed.
    """
    notexparsed = WestTemp.note_parse(notex)
    if notexparsed is None:
        raise ValueError(f"Invalid note: {notex!r}")
    pos_rep = str(WestTemp.nat_key_lookup_order[notexparsed[0]] + base)
    if notexparsed[1] > 0:
        return pos_rep + (M_SHARP * notexparsed[1])
    elif notexparsed[1] < 0:
        return pos_rep + (M_FLAT * (-1 * notexparsed[1]))
    else:
        return pos_rep


def populate_scale_chords(
    scale_name: str,
    key: str,
    possiblechords: Sequence[str] | None = None,
    *,
    priority: str | int | None = "all",
) -> scale_chords:
    """Builds a ``scale_chords`` table for *scale_name* in *key*.

    Args:
        scale_name: Registered scale name (for example ``"Dorian"``).
        key: Pitch letter/name, or a digit string treated as a numeric base.
        possiblechords: Sonority display labels (keys of ``SONORITY_SLICES``).
            If omitted, chosen via ``sonorities_for_scale``.
        priority: ``essential`` / ``important`` / ``all`` (or 1–3) when
            *possiblechords* is omitted.

    Returns:
        Populated ``scale_chords`` instance.
    """
    our_scale = WestTemp.get_nseqby_name(scale_name, NSEQ_SCALE)
    num_elem = len(our_scale.nseq_posn)
    if possiblechords is None:
        possiblechords = sonorities_for_scale(our_scale, priority=priority)
    try:
        int_of_key = int(key)
    except ValueError:
        is_key_an_int = False
        int_of_key = 0
    else:
        is_key_an_int = True
    if is_key_an_int:
        our_scale_notes = [
            makebaserep(x, int_of_key) for x in our_scale.get_notes_for_key("C")
        ]
    else:
        our_scale_notes = our_scale.get_notes_for_key(key)
    our_chord_data = scale_chords(
        scale_name, key, our_scale_notes, make_roman_numeral_list(num_elem)
    )
    for i in possiblechords:
        ourchordrow = scale_chordrow(i)
        our_chord_data.rows.append(ourchordrow)
        for j in range(num_elem):
            our_slice = SONORITY_SLICES[i]
            if is_key_an_int:
                our_chord_notes = [
                    makebaserep(x, int_of_key)
                    for x in our_scale.get_notes_for_key("C", j, our_slice)
                ]
            else:
                our_chord_notes = our_scale.get_notes_for_key(key, j, our_slice)
            our_posn = our_scale.get_posn_for_offset(j, our_slice, True)
            our_chord = WestTemp.get_nseqby_seqpos(our_posn, NSEQ_CHORD)
            if our_chord:
                ourchordrow.notes.append(
                    scale_chordcell(
                        our_chord.nseq_name, our_chord.nseq_abbrev, our_chord_notes
                    )
                )
            else:
                ourchordrow.notes.append(scale_chordcell("", "", our_chord_notes))
    return our_chord_data


ThFactory = Callable[[str, int, "scale_chords"], str]
TdFactory = Callable[["scale_chordcell", int, "scale_chords"], str]
TableAttrsFactory = Callable[["scale_chords"], str]
CaptionFactory = Callable[["scale_chords"], str]


def default_table_attrs(scale: scale_chords) -> str:
    return f'id="{scale.key}" class="chordtable"'


def default_caption(scale: scale_chords) -> str:
    text = f"{scale.key} {scale.full_name}: {seqtostr(scale.full_notes)}"
    return f"<caption>{text}</caption>\n"


def default_th_factory(text: str, col_index: int, scale: scale_chords) -> str:
    return f"<th>{text}</th>\n"


def default_td_factory(
    cell: scale_chordcell, col_index: int, scale: scale_chords
) -> str:
    if not cell.chordname_1:
        inner = (
            f"<p>{cell.chordname_1!s}<br />"
            f"<i>{cell.chordname_2!s}</i><br />"
            f"<b>{seqtostr(cell.notes)}</b></p>"
        )
    else:
        root = str(cell.notes[0])
        inner = (
            f"<p>{root} {cell.chordname_1!s}<br />"
            f"<i>{root}{cell.chordname_2!s}</i><br />"
            f"<b>{seqtostr(cell.notes)}</b></p>"
        )
    return f"<td>{inner}</td>"


DEFAULT_MODE_PREV_HTML = (
    '<button type="button" class="mode-nav-btn" data-mode-dir="-1" '
    'aria-label="Previous mode">◀</button>'
)
DEFAULT_MODE_NEXT_HTML = (
    '<button type="button" class="mode-nav-btn" data-mode-dir="1" '
    'aria-label="Next mode">▶</button>'
)


def chordgentable(
    scales: Sequence[scale_chords],
    *,
    column_headers: Literal["roman", "notes"] = "roman",
    include_h2: bool = True,
    row_label: str = "Sonorities",
    table_attrs_factory: TableAttrsFactory | None = None,
    caption_factory: CaptionFactory | None = None,
    label_th_html: str | None = None,
    th_factory: ThFactory | None = None,
    td_factory: TdFactory | None = None,
    mode_nav: bool = False,
    mode_prev_html: str = DEFAULT_MODE_PREV_HTML,
    mode_next_html: str = DEFAULT_MODE_NEXT_HTML,
) -> str:
    """Renders *scales* as HTML tables.

    Column count follows each scale's degree count (``full_notes`` /
    ``table_title``), not a hardcoded 7. Callers (for example Django's
    ``chordgentableneu``) may inject Bootstrap / Web Audio markup via the
    factory hooks; defaults emit plain library HTML.

    Args:
        scales: One or more populated ``scale_chords`` instances.
        column_headers: ``"roman"`` uses ``table_title``; ``"notes"`` uses
            ``full_notes``.
        include_h2: Whether to emit an ``<h2>`` before each table.
        row_label: Text for the corner header cell (sonority column).
        table_attrs_factory: Builds the ``<table …>`` attribute string.
        caption_factory: Builds the caption element HTML.
        label_th_html: Full HTML for the corner ``<th>`` (including tags).
        th_factory: ``(header_text, col_index, scale) ->`` header cell HTML.
        td_factory: ``(cell, col_index, scale) ->`` body cell HTML.
        mode_nav: When true, emit full-height ◀/▶ chrome ``<th>`` cells
            (``rowspan`` = header row + body rows) on the left and right of
            the header row. The header row and body rows share a single
            ``<tbody>`` (no ``<thead>``) so rowspan spans the full table;
            body rows get no extra chrome cells.
        mode_prev_html: Inner HTML of the left chrome cell.
        mode_next_html: Inner HTML of the right chrome cell.

    Returns:
        HTML fragment with optional heading and table per scale.
    """
    table_attrs_factory = table_attrs_factory or default_table_attrs
    caption_factory = caption_factory or default_caption
    th_factory = th_factory or default_th_factory
    td_factory = td_factory or default_td_factory
    if label_th_html is None:
        label_th_html = f"<th>{row_label}</th>\n"

    startrow = "<tr>\n"
    endrow = "</tr>\n"
    thestring = ""
    for scale in scales:
        if include_h2:
            thestring += f"<h2>{scale.key} {scale.full_name}</h2>\n"
        thestring += f"<table {table_attrs_factory(scale)}>\n"
        thestring += caption_factory(scale)
        # mode_nav: browsers cannot rowspan from <thead> into <tbody>, so the
        # header row and body rows share one <tbody> and the chrome cells
        # span the whole table.
        thestring += ("<tbody>\n" if mode_nav else "<thead>\n") + startrow + label_th_html
        rowspan = 1 + len(scale.rows)
        if mode_nav:
            thestring += (
                f'<th class="mode-nav-col mode-nav-prev" rowspan="{rowspan}">'
                f"{mode_prev_html}</th>\n"
            )
        if column_headers == "notes":
            headers = list(scale.full_notes)
        else:
            headers = list(scale.table_title)
        for q, header in enumerate(headers):
            thestring += th_factory(str(header) if header is not None else "", q, scale)
        if mode_nav:
            thestring += (
                f'<th class="mode-nav-col mode-nav-next" rowspan="{rowspan}">'
                f"{mode_next_html}</th>\n"
            )
        thestring += endrow
        if not mode_nav:
            thestring += "</thead>\n<tbody>\n"

        for row in scale.rows:
            thestring += startrow
            thestring += f"<td>{row.chord_type}</td>\n"
            for col_index, cell in enumerate(row.notes):
                thestring += td_factory(cell, col_index, scale)
            thestring += endrow
        thestring += "\n</tbody>\n</table>\n"
    return thestring
