# -*- coding: UTF-8 -*-
# scales.py: Defines the classes for note sequences and scales.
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

"""Defines note-sequence patterns and Western heptatonic scales."""

from __future__ import annotations

from collections.abc import Sequence

from .musutility import multislice, rotate, rotate_and_zero
from .temperament import (
    CHROM_NAT_NOTE_POS,
    M_FLAT,
    M_SHARP,
    NSEQ_SCALE,
    WestTemp,
    temperament,
)


class noteseq:
    """A scale or chord pattern of relative pitch positions.

    Positions are semitone offsets from an unspecified tonic (for example, the
    major scale ``[0, 2, 4, 5, 7, 9, 11]``, or the major triad ``[0, 4, 7]``). Methods
    supply concrete note names once a key is chosen.

    The preference is ``noteseq_scale`` (this module) for scales and ``noteseq_chord``
    (in ``chords``) for chords.

    [* If this doesn't make sense, consider the first note of a major scale
    is 0 semitones from the first note of a major scale, the second note is
    2 semitones (a tone) from the first note, the third note is 4 semitones
    from the first note... and so on to the final note of the scale, which
    is 11 tones from the first note. Exercise for the reader: try this
    concept with a _major_ chord. ]
    """

    def __init__(
        self,
        nseq_name: str,
        nseq_type: int,
        nseq_temp: temperament,
        nseq_posn: Sequence[int],
        nseq_nat_posns: Sequence[int],
        nseq_abbrev: str = "",
        nseq_synonyms: Sequence[str] | None = None,
        nseq_other_abbrevs: Sequence[str] | None = None,
    ) -> None:
        """Creates and register a note sequence.

        Args:
            nseq_name: The full name of the pattern.
            nseq_type: The kind of sequence (``NSEQ_SCALE`` or ``NSEQ_CHORD``).
            nseq_temp: The temperament that owns the pitch classes.
            nseq_posn: Semitone positions relative to the first note
                (typically starting at ``0``).
            nseq_nat_posns: Per-entry natural-letter offsets from the tonic's
                letter (same length as *nseq_posn*). For a major triad this is
                ``[0, 2, 4]``.
            nseq_abbrev: The primary abbreviation, if any.
            nseq_synonyms: Extra names (for example ``"Ionian"`` for Major).
                Defaults to an empty list.
            nseq_other_abbrevs: Extra abbreviations (for example ``"m"`` for
                minor). Defaults to an empty list.
        """
        if nseq_synonyms is None:
            nseq_synonyms = []
        if nseq_other_abbrevs is None:
            nseq_other_abbrevs = []
        self.nseq_name = nseq_name
        self.nseq_type = nseq_type
        self.nseq_temp = nseq_temp
        self.nseq_posn = list(nseq_posn)
        self.nseq_nat_posns = list(nseq_nat_posns)
        self.nseq_abbrev = nseq_abbrev
        self.nseq_synonyms = list(nseq_synonyms)
        self.nseq_other_abbrevs = list(nseq_other_abbrevs)
        self.register_with_temp()

    def register_with_temp(self) -> None:
        """Registers this sequence on its temperament for name/abbr/pattern lookup.

        Returns:
            ``None``.
        """
        if self.nseq_synonyms:
            if self.nseq_name not in self.nseq_synonyms:
                our_names = [self.nseq_name] + self.nseq_synonyms
            else:
                our_names = self.nseq_synonyms
        else:
            our_names = [self.nseq_name]
        if self.nseq_other_abbrevs:
            if self.nseq_abbrev not in self.nseq_other_abbrevs:
                our_abbrevs = [self.nseq_abbrev] + self.nseq_other_abbrevs
            else:
                our_abbrevs = self.nseq_other_abbrevs
        else:
            our_abbrevs = [self.nseq_abbrev]
        self.nseq_temp.seq_maps.add_elem(
            self, self.nseq_type, our_names, our_abbrevs, self.nseq_posn
        )

    def get_notes_for_key(
        self,
        key: str,
        rotate_by: int = 0,
        indices: Sequence[int] | None = None,
    ) -> Sequence[str | None]:
        """Returns note names for this pattern starting at *key*.

        Builds the default spelling, optionally rotates left by *rotate_by*,
        then optionally keeps only the entries listed in *indices* (via
        ``multislice``).

        Args:
            key: The tonic / starting key.
            rotate_by: The number of places to rotate left before slicing (``0`` = none).
            indices: If not ``None``, indices into the (rotated) sequence;
                ``None`` keeps every note after rotation only.

        Returns:
            Note names for the requested subset or rotation.
        """
        default_seq = self.nseq_temp.get_note_sequence(
            key, self.nseq_posn, self.nseq_nat_posns
        )
        # Wrap slice indices by this pattern's length (7 for Major, 8 for
        # Diminished, etc.) — not by temperament letter count (always 7).
        modulus = len(self.nseq_posn)
        if indices:
            return multislice(default_seq, indices, offset=rotate_by, mod=modulus)
        else:
            return rotate(default_seq, rotate_by)

    def get_posn_for_offset(
        self,
        rotate_by: int = 0,
        indices: Sequence[int] | None = None,
        raz: bool = False,
    ) -> Sequence[int]:
        """Returns integral positions after rotate / slice / optional zeroing.

        Args:
            rotate_by: The number of places to rotate left (``0`` = none).
            indices: If not ``None``, keep only these indices after rotation;
                ``None`` keeps the full pattern.
            raz: If ``True``, rotate-and-zero so the first kept value is ``0``
                (modulo the temperament size).

        Returns:
            Transformed list of integral positions.
        """
        if indices:
            modulus = len(self.nseq_posn)
            multisliced = multislice(
                self.nseq_posn, indices, offset=rotate_by, mod=modulus
            )
            if raz:
                return rotate_and_zero(multisliced, 0, self.nseq_temp.no_keys)
            else:
                return multisliced
        else:
            if raz:
                return rotate_and_zero(
                    self.nseq_posn, rotate_by, self.nseq_temp.no_keys
                )
            else:
                return rotate(self.nseq_posn, rotate_by)


class noteseq_scale(noteseq):
    """``noteseq`` specialised for scales (especially heptatonic modes)."""

    def __init__(
        self,
        nseq_name: str,
        nseq_temp: temperament,
        nseq_posn: Sequence[int],
        nseq_nat_posns: Sequence[int],
        nseq_modes: Sequence[str] | None = None,
    ) -> None:
        """Creates a scale and optionally register each mode.

        Args:
            nseq_name: The name of the parent scale.
            nseq_temp: The temperament for the scale.
            nseq_posn: The semitone positions of the notes.
            nseq_nat_posns: The natural-letter offsets for those notes.
            nseq_modes: Mode names in rotational order. If empty or ``None``,
                only the parent scale is registered. Otherwise the first name
                is a synonym for the parent, and further rotations are
                registered as their own scales.
        """
        if nseq_modes is None:
            nseq_modes = []
        if not nseq_modes:
            noteseq.__init__(
                self, nseq_name, NSEQ_SCALE, nseq_temp, nseq_posn, nseq_nat_posns
            )
            return
        noteseq.__init__(
            self,
            nseq_name,
            NSEQ_SCALE,
            nseq_temp,
            nseq_posn,
            nseq_nat_posns,
            "",
            [nseq_modes[0]],
        )
        new_nseq_pos = list(nseq_posn)
        new_nseq_nat_pos = list(nseq_nat_posns)

        # This creates more instances of noteseq_scales - all for the different
        # modes. By creating them, they will be automatically connected to the
        # appropriate temperament's dictionary.
        for i in range(1, len(nseq_posn)):
            new_nseq_pos = list(rotate_and_zero(new_nseq_pos, 1, nseq_temp.no_keys))
            new_nseq_nat_pos = list(
                rotate_and_zero(new_nseq_nat_pos, 1, nseq_temp.no_nat_keys)
            )
            noteseq_scale(nseq_modes[i], nseq_temp, new_nseq_pos, new_nseq_nat_pos)

    def __str__(self) -> str:
        return str(self.nseq_name)


# The following scales and names are derived from:
# http://docs.solfege.org/3.9/C/scales/modes.html

# The only exception is the "Discordant Minor", which I invented for shit and
# giggles.

# Note: MelMinScale represents a melodic minor scale _ascending_. See the
# Aeolian mode of the Major scale for melodic minor scale _descending_.

HEPT_NAT_POSNS = list(range(7))
MEL_MIN_NOTE_POS = [0, 2, 3, 5, 7, 9, 11]
HARM_MIN_NOTE_POS = [0, 2, 3, 5, 7, 8, 11]
HARM_MAJ_NOTE_POS = [0, 2, 4, 5, 7, 8, 11]
DISC_MIN_NOTE_POS = [0, 2, 3, 5, 6, 9, 11]
HUNGARIAN_NOTE_POS = [0, 3, 4, 6, 7, 9, 10]

# For ease of comprehension, we have the list of modes as arrays which can be
# browsed from outside.

MAJORMODES = [
    "Ionian",
    "Dorian",
    "Phrygian",
    "Lydian",
    "Mixolydian",
    "Aeolian",
    "Locrian",
]

MELMINORMODES = [
    "Jazz Minor",
    "Dorian " + M_FLAT + "9",
    "Lydian Augmented",
    "Lydian Dominant",
    "Mixolydian " + M_FLAT + "13",
    "Semilocrian",
    "Superlocrian",
]

HARMINORMODES = [
    "Harmonic Minor",
    "Locrian " + M_SHARP + "6",
    "Ionian Augmented",
    "Romanian",
    "Phrygian Dominant",
    "Lydian " + M_SHARP + "2",
    "Ultralocrian",
]

HARMMAJORMODES = [
    "Harmonic Major",
    "Dorian " + M_FLAT + "6",
    "Phrygian " + M_FLAT + "4",
    "Lydian " + M_FLAT + "3",
    "Mixolydian " + M_FLAT + "9",
    "Lydian " + M_SHARP + "2 " + M_SHARP + "5",
    "Locrian " + M_FLAT + M_FLAT + "7",
]

DISCORDMINMODES = [
    "Melodic Minor " + M_FLAT + "5",
    "Dorian " + M_FLAT + "9 " + M_FLAT + "4",
    "Minor Lydian Augmented",
    "Lydian Dominant " + M_FLAT + "9",
    "Lydian Augmented " + M_SHARP + "2 " + M_SHARP + "3",
    "Semilocrian " + M_FLAT + M_FLAT + "7",
    "Superlocrian " + M_FLAT + M_FLAT + "6",
]

HUNGARIANMODES = [
    "Hungarian",
    "Superlocrian " + M_FLAT + M_FLAT + "6 " + M_FLAT + M_FLAT + "7",
    "Harmonic Minor " + M_FLAT + "5",
    "Superlocrian " + M_SHARP + "6",
    "Melodic Minor " + M_SHARP + "5",
    "Dorian " + M_FLAT + "9 " + M_SHARP + "11",
    "Lydian Augmented " + M_SHARP + "3",
]

MajorScale = noteseq_scale(
    "Major", WestTemp, CHROM_NAT_NOTE_POS, HEPT_NAT_POSNS, MAJORMODES
)

# Natural Minor is the common name for the Aeolian mode of the Major scale.
aeolian = WestTemp.get_nseqby_name("Aeolian", NSEQ_SCALE)
assert aeolian is not None
WestTemp.seq_maps.add_elem(aeolian, NSEQ_SCALE, "Natural Minor", "", aeolian.nseq_posn)

MelMinorScale = noteseq_scale(
    "Melodic Minor", WestTemp, MEL_MIN_NOTE_POS, HEPT_NAT_POSNS, MELMINORMODES
)

HarmMinorScale = noteseq_scale(
    "Harmonic Minor", WestTemp, HARM_MIN_NOTE_POS, HEPT_NAT_POSNS, HARMINORMODES
)

HarmMajorScale = noteseq_scale(
    "Harmonic Major", WestTemp, HARM_MAJ_NOTE_POS, HEPT_NAT_POSNS, HARMMAJORMODES
)

DiscMinorScale = noteseq_scale(
    "Discordant Minor", WestTemp, DISC_MIN_NOTE_POS, HEPT_NAT_POSNS, DISCORDMINMODES
)

HungarianScale = noteseq_scale(
    "Hungarian", WestTemp, HUNGARIAN_NOTE_POS, HEPT_NAT_POSNS, HUNGARIANMODES
)

# PKM2026 - Construct the Diminished Scale

OCT_NAT_POSNS = list(range(8))
DIM_SCALE_NOTE_POS = [0, 2, 3, 5, 6, 8, 9, 11]

wholeHalfDiminishedScale = "Whole Half Diminished Scale"
halfWholeDiminishedScale = "Half Whole Diminished Scale"


DIMINISHEDMODES = [
    wholeHalfDiminishedScale,
    halfWholeDiminishedScale,
    wholeHalfDiminishedScale,
    halfWholeDiminishedScale,
    wholeHalfDiminishedScale,
    halfWholeDiminishedScale,
    wholeHalfDiminishedScale,
    halfWholeDiminishedScale,
]

DiminishedScale = noteseq_scale(
    "Diminished", WestTemp, DIM_SCALE_NOTE_POS, OCT_NAT_POSNS, DIMINISHEDMODES
)

MODE_FAMILIES: list[list[str]] = [
    MAJORMODES,
    MELMINORMODES,
    HARMINORMODES,
    HARMMAJORMODES,
    DISCORDMINMODES,
    HUNGARIANMODES,
    DIMINISHEDMODES,
]

MODE_NAME_ALIASES: dict[str, str] = {
    "Major": "Ionian",
    "Ionian": "Ionian",
    "Natural Minor": "Aeolian",
    "Aeolian": "Aeolian",
    "Melodic Minor": "Jazz Minor",
    "Jazz Minor": "Jazz Minor",
    "Discordant Minor": "Melodic Minor " + M_FLAT + "5",
    "Melodic Minor " + M_FLAT + "5": DISCORDMINMODES[0],
    "Diminished": wholeHalfDiminishedScale,
    wholeHalfDiminishedScale: wholeHalfDiminishedScale,
    halfWholeDiminishedScale: halfWholeDiminishedScale,
}


def canonical_mode_name(scale_name: str) -> str:
    return MODE_NAME_ALIASES.get(scale_name, scale_name)


def resolve_mode_step(
    scale_name: str, direction: int, current_index: int | None = None
) -> tuple[str, bool] | None:
    """Returns (neighbour name, wrapped) for a one-step mode rotation.

    ``current_index`` is the position within the family. It matters only for
    families with repeated names (Diminished); it is used when
    ``family[current_index]`` equals the scale name, otherwise the first
    matching index is used.
    """
    if direction not in (+1, -1):
        raise ValueError("direction must be +1 or -1")
    name = canonical_mode_name(scale_name)
    for family in MODE_FAMILIES:
        if name not in family:
            continue
        idx = family.index(name)
        if (
            current_index is not None
            and 0 <= current_index < len(family)
            and family[current_index] == name
        ):
            idx = current_index
        new_idx = (idx + direction) % len(family)
        wrapped = (direction == +1 and new_idx < idx) or (
            direction == -1 and new_idx > idx
        )
        return family[new_idx], wrapped
    return None
