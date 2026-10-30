# -*- coding: UTF-8 -*-
# temperament.py: Representing musical temperaments (and storing sequences
# associated with them).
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

"""Musical temperaments and multi-key maps for note sequences."""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

# Too many ideas, so let's work on the fundamentals.
# A musical temperament consists of the following things - keys, and their
# positions within it. For example, we will start with the 12 chromatic
# scale. We only need to specify the seven natural keys, and their position
# within it. Doing anymore is overkill. For example, this code does not concern
# itself with the frequencies of notes in Hz.

# Unicode string constants for music notation.

M_SHARP = "\u266f"
M_NATURAL = "\u266e"
M_FLAT = "\u266d"
M_HALFSHARP = "\U0001d12c"
M_ONEHALFSHARP = "\U0001d12e"
M_HALFFLAT = "\U0001d12d"
M_ONEHALFLAT = "\U0001d12f"
M_DOUBLESHARP = "\U0001d12a"
M_DOUBLEFLAT = "\U0001d12b"
M_UPARROW = "\u2191"
M_DOWNARROW = "\u2193"


# Since this may not display on browsers, there are non-Unicode equivalents.

MNU_SHARP = "#"
MNU_FLAT = "b"
MNU_NATURAL = "n"
MNU_HALFSHARP = "+"  # up a quarter tone
MNU_HALFFLAT = (
    "d"  # down a quarter tone (mirrored 'b', as the real glyph is a reversed flat)
)
MNU_ONEHALFSHARP = "#+"  # sharp + half-sharp = 1.5 sharps
MNU_ONEHALFLAT = "bd"  # flat + half-flat = 1.5 flats
MNU_DOUBLESHARP = "##"  # or "x" (the classical Figured-bass style)
MNU_DOUBLEFLAT = "bb"
MNU_UPARROW = "^"  # alias for half-sharp
MNU_DOWNARROW = "v"  # alias for half-flat

NOTESYMBOL_UNICODE_TO_ASCII = {
    M_SHARP: MNU_SHARP,
    M_NATURAL: MNU_NATURAL,
    M_FLAT: MNU_FLAT,
    M_HALFSHARP: MNU_HALFSHARP,
    M_ONEHALFSHARP: MNU_ONEHALFSHARP,
    M_HALFFLAT: MNU_HALFFLAT,
    M_ONEHALFLAT: MNU_ONEHALFLAT,
    M_DOUBLESHARP: MNU_DOUBLESHARP,
    M_DOUBLEFLAT: MNU_DOUBLEFLAT,
    M_UPARROW: MNU_UPARROW,
    M_DOWNARROW: MNU_DOWNARROW,
}

NOTESYMBOL_INCREMENTS = {
    M_NATURAL: 0,
    M_SHARP: 1,
    M_FLAT: -1,
    M_DOUBLESHARP: 2,
    M_DOUBLEFLAT: -2,
    M_HALFSHARP: 0.5,
    M_HALFFLAT: -0.5,
    M_ONEHALFSHARP: 1.5,
    M_ONEHALFLAT: -1.5,
    # arrows are aliases of half sharp/flat:
    M_UPARROW: 0.5,
    M_DOWNARROW: -0.5,
}

# ASCII spellings share the same pitch offsets as their Unicode forms.
NOTESYMBOL_INCREMENTS.update(
    {
        ascii_form: NOTESYMBOL_INCREMENTS[uni]
        for uni, ascii_form in NOTESYMBOL_UNICODE_TO_ASCII.items()
    }
)

# --- derived: every accepted spelling, longest-first, escaped ---
NOTESYMBOL_SPELLINGS = sorted(
    set(NOTESYMBOL_UNICODE_TO_ASCII) | set(NOTESYMBOL_UNICODE_TO_ASCII.values()),
    key=len,
    reverse=True,
)

ACCIDENTALS = re.compile("|".join(re.escape(s) for s in NOTESYMBOL_SPELLINGS))

# This constant is used for parsing note names into keys.

RE_NOTEPARSE = re.compile(
    rf"^(?P<letter>[A-G])(?P<inflect>(?:{ACCIDENTALS.pattern})*)$"
)

# Constants used for the nseq_type arguments in noteseqs. See scales.py for
# more information.

NSEQ_SCALE = 0  # Used for specifying scales.
NSEQ_CHORD = 1  # Used for specifying chords.

# Several competing approaches were timed for character replacement in Python
# strings.  The quickest result came from using the replace function. For more
# information, see:
# http://stackoverflow.com/questions/2484156/ \
#    is-str-replace-replace-ad-nauseam-a-standard-idiom-in-python


def un_unicode_accdtls(str_note: str) -> str:
    """Returns *str_note* with Unicode accidentals replaced by ASCII forms.

    Maps ♭/♯/♮ to ``b`` / ``#`` / ``n``. Intended for environments that cannot
    display the Unicode music characters reliably.

    Note: The function is intended for viewing musical scales through
    deficient browsers like IE 6 and 7. Characters may appear as blocks
    in these environments.

    Args:
        str_note: A note name that may contain Unicode accidentals.

    Returns:
        The same name using ASCII accidental characters only.

    """

    retval = str_note
    for k, v in NOTESYMBOL_UNICODE_TO_ASCII.items():
        retval = retval.replace(k, v)
    return retval


# The following class seq_dict is used as a multiple key map to noteseq
# instances, which are defined in scales.py. However, seq_dict instances are
# stored with temperament objects, which is why they are stored here.


class seq_dict:
    """A multi-key dictionary for note-sequence objects.

    Looks up registered objects by their name, abbreviation, or integral position
    pattern. Each instance belongs to one temperament.

    """

    class nseqtype_ins_dict:
        """A sub-dictionary of note sequences sharing one ``nseq_type``.

        It is useful to split up noteseqs by nseq_type, lest property lookup
        return the "wrong" object. For example, a major 13 chord has the same
        pattern of integral positions as the major scale; i.e.,
        ``[0, 2, 4, 5, 7, 9, 11]``. To look up the correct object of the two by
        pattern, the nseq_type must be specified.
        """

        def __init__(self, nseq_type: int) -> None:
            """Creates empty name, abbreviation, and position maps.

            Args:
                nseq_type: A sequence kind (for example ``NSEQ_SCALE``).

            """
            self.nseq_type = nseq_type
            self.name_dict: dict[str, Any] = {}
            self.abbrv_dict: dict[str, Any] = {}
            self.seqpos_dict: dict[tuple[int, ...], Any] = {}

    def __init__(self, nseq_types: Sequence[int], nseq_temp: temperament) -> None:
        """Creates a ``seq_dict`` for the given types and temperament.

        Args:
            nseq_types: A list of ``nseq_type`` values for lookups.
            nseq_temp: The owning temperament (used for modulus when indexing).

        """
        self.nseq_temp = nseq_temp
        self.nseqtype_maps: dict[int, seq_dict.nseqtype_ins_dict] = {}
        for i in nseq_types:
            self.nseqtype_maps[i] = seq_dict.nseqtype_ins_dict(i)

    def add_elem(
        self,
        elem: Any,
        nseq_type: int,
        name_s: str | Sequence[str],
        abbrv_s: str | Sequence[str],
        seqpos: Sequence[int],
    ) -> bool:
        """Registers *elem* under names, abbreviations, and position pattern.

        Args:
            elem: The object to store (typically a ``noteseq`` instance).
            nseq_type: The kind of element (scale, chord, …).
            name_s: A name key, or sequence of name keys.
            abbrv_s: An abbreviation key, or a sequence of abbreviation keys.
            seqpos: A sequence of integral positions; it is stored as a sorted residue tuple
                modulo the temperament size.

        Returns:
            ``True`` if registered; ``False`` if *nseq_type* has no sub-map.

        """
        if nseq_type not in self.nseqtype_maps:
            return False
        sub_dictionary = self.nseqtype_maps[nseq_type]

        ourmod = self.nseq_temp.no_keys
        ourtuple = tuple(sorted([i % ourmod for i in seqpos]))
        sub_dictionary.seqpos_dict[ourtuple] = elem

        if isinstance(name_s, str):
            sub_dictionary.name_dict[name_s] = elem
        else:
            for s in name_s:
                sub_dictionary.name_dict[s] = elem
        if isinstance(abbrv_s, str):
            sub_dictionary.abbrv_dict[abbrv_s] = elem
        else:
            for s in abbrv_s:
                sub_dictionary.abbrv_dict[s] = elem
        return True

    def check_nseqby_subdict(self, nseq_type: int) -> bool:
        """Returns whether a sub-dictionary exists for *nseq_type*.

        Args:
            nseq_type: A sequence kind to look up.

        Returns:
            ``True`` if that sub-map is present.

        """
        return nseq_type in self.nseqtype_maps

    def check_nseqby_name(self, nseq_type: int, name: str) -> bool:
        """Returns whether a note sequence is registered under *name*.

        Args:
            nseq_type: A sequence kind.
            name: A full name key.

        Returns:
            ``True`` if *name* is present in that sub-map.

        """
        return name in self.nseqtype_maps[nseq_type].name_dict

    def check_nseqby_abbrv(self, nseq_type: int, abbrv: str) -> bool:
        """Returns whether a note sequence is registered under *abbrv*.

        Args:
            nseq_type: A sequence kind.
            abbrv: An abbreviation key.

        Returns:
            ``True`` if *abbrv* is present in that sub-map.

        """
        return abbrv in self.nseqtype_maps[nseq_type].abbrv_dict

    def check_nseqby_seqpos(self, nseq_type: int, seqpos: Sequence[int]) -> bool:
        """Returns whether a note sequence matches the sorted *seqpos* pattern.

        Args:
            nseq_type: A sequence kind.
            seqpos: Integral positions (order does not matter).

        Returns:
            ``True`` if that pattern is registered.

        """
        sortedseqpos = tuple(sorted(seqpos))
        return sortedseqpos in self.nseqtype_maps[nseq_type].seqpos_dict

    def get_nseqby_name(self, name: str, nseq_type: int) -> Any:
        """Looks up a registered object by name.

        Args:
            name: A full name key.
            nseq_type: A sequence kind.

        Returns:
            The registered object.

        """
        return self.nseqtype_maps[nseq_type].name_dict[name]

    def get_nseqby_abbrv(self, abbrv: str, nseq_type: int) -> Any:
        """Looks up a registered object by abbreviation.

        Args:
            abbrv: An abbreviation key.
            nseq_type: A sequence kind.

        Returns:
            The registered object.

        """
        return self.nseqtype_maps[nseq_type].abbrv_dict[abbrv]

    def get_nseqby_seqpos(self, seqpos: Sequence[int], nseq_type: int) -> Any:
        """Looks up a registered object by sequence position pattern.

        Args:
            seqpos: Integral positions (order does not matter).
            nseq_type: A sequence kind.

        Returns:
            The registered object.

        """
        sortedseqpos = tuple(sorted(seqpos))
        return self.nseqtype_maps[nseq_type].seqpos_dict[sortedseqpos]


class temperament:
    """A musical temperament is used to define the possible keys in music,
    and also the positions of keys relevant to each other. Our primary
    example is the western or chromatic temperament, with 12 possible keys.
    A temperament also defines which of the keys can be represented as
    naturals (like "C", "D" and "E"), and which need to be represented with
    accidentals (like "C#" and "Db".
    """

    def __init__(
        self,
        no_keys: int,
        nat_keys: Sequence[str],
        nat_key_posn: Sequence[int],
    ) -> None:
        """Initialises a temperament.

        Args:
            no_keys: The number of distinct pitch classes in the temperament.
            nat_keys: The names of the natural (unaltered) keys.
            nat_key_posn: Zero-based positions of those naturals; it must
                correspond one-to-one with *nat_keys*.

        """
        self.no_keys = no_keys
        self.nat_keys = list(nat_keys)
        self.nat_key_posn = list(nat_key_posn)

        # Extra variable: no_nat_keys: number of natural keys.
        self.no_nat_keys = min(len(nat_keys), len(nat_key_posn))

        # Extra variable: nat_key_pos_lookup: key -> position (e.g. A -> 9, C->0).
        self.nat_key_pos_lookup: dict[str, int] = {}

        # Extra variable: pos_lookup_nat_key: position -> key/None (e.g., 9->A, 0->C).
        self.pos_lookup_nat_key: dict[int, str] = {}

        # Extra variable: nat_key_lookup_order: looks up order of nat_keys (e.g, C->0,
        # D->1... B->6). Reverse translation available by self.nat_keys[order].
        self.nat_key_lookup_order: dict[str, int] = {}

        for i in range(self.no_nat_keys):
            self.nat_key_pos_lookup[nat_keys[i]] = nat_key_posn[i]
            self.pos_lookup_nat_key[nat_key_posn[i]] = nat_keys[i]
            self.nat_key_lookup_order[nat_keys[i]] = i
        self.parsenote = RE_NOTEPARSE

        # Useful for dictionary lookup later.
        self.seq_maps = seq_dict([NSEQ_SCALE, NSEQ_CHORD], self)

    def note_parse(self, key: str) -> tuple[str, int] | None:
        """Parses a key name into ``(natural_name, accidental_count)``.

        Sharps count positive, flats negative. Examples: ``"C#"`` →
        ``("C", 1)``, ``"Db"`` → ``("D", -1)``, ``"E"`` → ``("E", 0)``.

        Args:
            key: A key name to parse.

        Returns:
            ``(base_note, flat_sharp_adjustment)``, or ``None`` if *key* does
            not match the note grammar.

        """
        noteMatch = self.parsenote.match(key)
        if noteMatch is None:
            return None
        baseNote = noteMatch.group("letter")
        inflect = noteMatch.group("inflect") or ""
        flatSharpAdj = 0
        pos = 0
        while pos < len(inflect):
            token_match = ACCIDENTALS.match(inflect, pos)
            if token_match is None:
                return None
            token = token_match.group(0)
            try:
                flatSharpAdj = flatSharpAdj + NOTESYMBOL_INCREMENTS[token]
            except KeyError:
                return None
            pos = token_match.end()
        return (baseNote, flatSharpAdj)

    def get_pos_of_key(self, key: str) -> int:
        """Returns the temperament position of *key*.

        Args:
            key: A key name (for example ``"C#"`` or ``"Db"``).

        Returns:
            Integer position in the temperament.

        Raises:
            ValueError: If *key* cannot be parsed.

        """
        key_parsed = self.note_parse(key)
        if key_parsed is None:
            raise ValueError(f"Invalid key: {key!r}")
        return self.nat_key_pos_lookup[key_parsed[0]] + key_parsed[1]

    def get_key_of_pos(
        self,
        pos: int,
        desired_nat_note: str | None = None,
        sharp_not_flat: bool = True,
    ) -> str | None:
        """Returns a preferred key name for temperament position *pos*.

        It is not a pure inverse of ``get_pos_of_key``: the same pitch may have
        several spellings (``C#`` vs ``Db``). The preference is controlled by the
        other arguments.

        Args:
            pos: A position inside the temperament.
            desired_nat_note: The preferred natural letter to start the spelling
                (for example ``"C"`` yields ``"C#"`` rather than ``"Db"``). If
                ``None``, preference follows *sharp_not_flat*.
            sharp_not_flat: When *desired_nat_note* is ``None``, prefer sharp
                spellings if ``True``, flat spellings if ``False``.

        Returns:
            Chosen key name, or ``None`` if no spelling can be formed.

        """
        # accdtls: number of sharps or flats to add to the output string.
        if desired_nat_note:
            accdtls = pos - self.nat_key_pos_lookup[desired_nat_note]
            accdtls = accdtls % self.no_keys
            if accdtls > (self.no_keys / 2):
                accdtls = accdtls - self.no_keys
            if accdtls > 0:
                return desired_nat_note + (M_SHARP * accdtls)
            elif accdtls < 0:
                return desired_nat_note + (M_FLAT * (-1 * accdtls))
            else:
                return desired_nat_note
        else:
            accdtls = 0
            if (pos % self.no_keys) in self.pos_lookup_nat_key:
                return self.pos_lookup_nat_key[pos % self.no_keys]
            elif sharp_not_flat:
                while accdtls < self.no_keys:
                    accdtls = accdtls - 1
                    if ((pos + accdtls) % self.no_keys) in self.pos_lookup_nat_key:
                        return self.pos_lookup_nat_key[
                            (pos + accdtls) % self.no_keys
                        ] + (M_SHARP * (-1 * accdtls))
            else:
                while accdtls < self.no_keys:
                    accdtls = accdtls + 1
                    if ((pos + accdtls) % self.no_keys) in self.pos_lookup_nat_key:
                        return self.pos_lookup_nat_key[
                            (pos + accdtls) % self.no_keys
                        ] + (M_FLAT * accdtls)
        return None

    def get_note_sequence(
        self,
        key: str,
        pos_seq: Sequence[int],
        nat_pos_seq: Sequence[int] | None = None,
        sharp_not_flat: bool = True,
    ) -> list[str | None]:
        """Returns note names for *key* plus relative positions *pos_seq*.

        Args:
            key: The starting key (for example ``"C"``, ``"C#"``, ``"Db"``).
            pos_seq: Positions relative to *key* (base 0). For western
                chromatic, ``key="C"`` and ``[0, 1]`` yields ``["C", "C#"]``.
            nat_pos_seq: Optional natural-letter offsets for each entry in
                *pos_seq* (``0`` = same letter as *key*, ``1`` = next natural,
                …). If ``None``, spellings follow *sharp_not_flat*.
            sharp_not_flat: When *nat_pos_seq* is ``None``, prefer sharps
                (``True``) or flats (``False``) for accidentals.

        Returns:
            List of note-name strings (entries may be ``None`` if a position
            cannot be spelled).

        """
        base_key_pos = self.get_pos_of_key(key)
        result_pos_seq = [((base_key_pos + i) % self.no_keys) for i in pos_seq]
        if nat_pos_seq:
            result_seq: list[str | None] = []
            key_parsed = self.note_parse(key)
            if key_parsed is None:
                raise ValueError(f"Invalid key: {key!r}")
            desired_nat_key = key_parsed[0]
            desired_nat_key_posn = self.nat_keys.index(desired_nat_key)
            for i in range(min(len(nat_pos_seq), len(result_pos_seq))):
                des_nat_note = self.nat_keys[
                    (desired_nat_key_posn + nat_pos_seq[i]) % self.no_nat_keys
                ]
                des_key = self.get_key_of_pos(result_pos_seq[i], des_nat_note)
                result_seq.append(des_key)
            return result_seq
        else:
            return [
                self.get_key_of_pos(i, None, sharp_not_flat) for i in result_pos_seq
            ]

    def get_keyseq_notes(self, note_seq: Sequence[str]) -> list[str | list[int]]:
        """Converts note names to ``[base_key, relative_positions]``.

        This is the inverse of ``get_note_sequence`` (without natural-letter constraints).

        Args:
            note_seq: Sequence of note names; first entry is the base key.

        Returns:
            ``[base_key, pos_seq]`` where *pos_seq* is relative to the first note.

        """
        base_key = note_seq[0]
        base_pos = self.get_pos_of_key(base_key)
        pos_seq = [
            ((self.get_pos_of_key(i) - base_pos) % self.no_keys) for i in note_seq
        ]
        return [base_key, pos_seq]

    def add_elem(
        self,
        elem: Any,
        nseq_type: int,
        name_s: str | Sequence[str],
        abbrv_s: str | Sequence[str],
        seqpos: Sequence[int],
    ) -> bool:
        """Registers *elem* in this temperament's sequence map.

        Args:
            elem: The object to store.
            nseq_type: The kind of element (scale, chord, …).
            name_s: A name key, or a sequence of name keys.
            abbrv_s: An abbreviation key, or a sequence of abbreviation keys.
            seqpos: An integral position pattern used as a lookup key.

        Returns:
            ``True`` if registered; ``False`` if *nseq_type* has no sub-map.

        """
        return self.seq_maps.add_elem(elem, nseq_type, name_s, abbrv_s, seqpos)

    def check_nseqby_subdict(self, nseq_type: int) -> bool:
        """Returns whether a sub-dictionary exists for *nseq_type*.

        Args:
            nseq_type: A sequence kind.

        Returns:
            ``True`` if that sub-map is present.

        """
        return self.seq_maps.check_nseqby_subdict(nseq_type)

    def check_nseqby_name(self, nseq_type: int, name: str) -> bool:
        """Returns whether a note sequence is registered under *name*.

        Args:
            nseq_type: A sequence kind.
            name: A full name key.

        Returns:
            ``True`` if found.

        """
        return self.seq_maps.check_nseqby_name(nseq_type, name)

    def check_nseqby_abbrv(self, nseq_type: int, abbrv: str) -> bool:
        """Returns whether a note sequence is registered under *abbrv*.

        Args:
            nseq_type: A sequence kind.
            abbrv: An abbreviation key.

        Returns:
            ``True`` if found.

        """
        return self.seq_maps.check_nseqby_abbrv(nseq_type, abbrv)

    def check_nseqby_seqpos(self, nseq_type: int, seqpos: Sequence[int]) -> bool:
        """Returns whether a note sequence matches *seqpos*.

        Args:
            nseq_type: A sequence kind.
            seqpos: Integral positions.

        Returns:
            ``True`` if found.

        """
        return self.seq_maps.check_nseqby_seqpos(nseq_type, seqpos)

    def get_nseqby_name(self, name: str, nseq_type: int) -> Any | None:
        """Looks up a registered object by name, or ``None`` if missing.

        Args:
            name: A full name key.
            nseq_type: A sequence kind.

        Returns:
            The registered object, or ``None``.

        """
        if self.seq_maps.check_nseqby_name(nseq_type, name):
            return self.seq_maps.get_nseqby_name(name, nseq_type)
        else:
            return None

    def get_nseqby_abbrv(self, abbrv: str, nseq_type: int) -> Any | None:
        """Looks up a registered object by abbreviation, or ``None`` if missing.

        Args:
            abbrv: An abbreviation key.
            nseq_type: A sequence kind.

        Returns:
            The registered object, or ``None``.

        """
        if self.seq_maps.check_nseqby_abbrv(nseq_type, abbrv):
            return self.seq_maps.get_nseqby_abbrv(abbrv, nseq_type)
        else:
            return None

    def get_nseqby_seqpos(self, seqpos: Sequence[int], nseq_type: int) -> Any | None:
        """Looks up a registered object by position pattern, or ``None``.

        Args:
            seqpos: Integral positions.
            nseq_type: A sequence kind.

        Returns:
            The registered object, or ``None``.

        """
        if self.seq_maps.check_nseqby_seqpos(nseq_type, seqpos):
            return self.seq_maps.get_nseqby_seqpos(seqpos, nseq_type)
        else:
            return None


# We immediately use this class to define a Western or Chromatic temperament
# object. Apart from useful for understanding the class, the object is used in
# testing. We also have an example TET24Temp, although we don't use it in this
# version of this library.

CHROM_NAT_NOTES = ["C", "D", "E", "F", "G", "A", "B"]
CHROM_NAT_NOTE_POS = [0, 2, 4, 5, 7, 9, 11]
CHROM_SIZE = 12
WestTemp = temperament(CHROM_SIZE, CHROM_NAT_NOTES, CHROM_NAT_NOTE_POS)
CHROM_NAT_NOTE_POS = [0, 2, 4, 5, 7, 9, 11]
CHROM_24_TET_SIZE = 24
CHROM_24_TET_NAT_NOTE_POS = [0, 4, 8, 10, 14, 18, 22]
TET24Temp = temperament(CHROM_24_TET_SIZE, CHROM_NAT_NOTES, CHROM_24_TET_NAT_NOTE_POS)
