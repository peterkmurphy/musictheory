# -*- coding: UTF-8 -*-
# chords.py: Defines (and contains) the classes for chords.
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

"""Defines Western chords and generators for them."""

from __future__ import annotations

from collections.abc import Sequence

from .musutility import enl_seq
from .scales import noteseq
from .temperament import NSEQ_CHORD, WestTemp, temperament


class noteseq_chord(noteseq):
    """``noteseq`` specialised for chords (especially heptatonic-related ones)."""

    def __init__(
        self,
        nseq_name: str,
        nseq_temp: temperament,
        nseq_posn: Sequence[int],
        nseq_nat_posns: Sequence[int],
        nseq_abbrev: str,
    ) -> None:
        """Creates and register a chord pattern.

        Args:
            nseq_name: Name of the chord.
            nseq_temp: Temperament for the chord.
            nseq_posn: Semitone positions of the chord tones.
            nseq_nat_posns: Natural-letter offsets for those tones.
            nseq_abbrev: Primary abbreviation for the chord.
        """
        noteseq.__init__(
            self,
            nseq_name,
            NSEQ_CHORD,
            nseq_temp,
            nseq_posn,
            nseq_nat_posns,
            nseq_abbrev,
        )

    def __str__(self) -> str:
        return (
            str(self.nseq_name)
            + ":"
            + str(self.nseq_abbrev)
            + ":"
            + str(self.nseq_posn)
        )


# Spelling catalog only: maps pattern names → ``nseq_nat_posns`` used when
# registering chords in ``generate_west_chords``. Arrays are 0-based
# (a seventh is [0, 2, 4, 6], not [1, 3, 5, 7]).
#
# Scale-table row slices and display labels live in
# ``chordgenerator.SONORITY_SLICES`` / ``HEPTATONIC_SONORITIES`` /
# ``DIMINISHED_SONORITIES`` — do not use this dict for table generation.

CHORDTYPE_DICT: dict[str, list[int]] = {
    "Triad": [0, 2, 4],
    "Seventh": [0, 2, 4, 6],
    "Ninth": [0, 2, 4, 6, 8],
    "Eleventh": [0, 2, 4, 6, 8, 10],
    "Thirteenth": [0, 2, 4, 6, 8, 10, 12],
    "Added Ninth": [0, 2, 4, 8],
    "Suspended": [0, 3, 4],
    "Suspended Second": [0, 1, 4],
    "Suspended Seventh": [0, 3, 4, 6],
    "Sixth": [0, 2, 4, 5],
    "Sixth/Seventh": [0, 2, 4, 5, 6],
    "Sixth/Ninth": [0, 2, 4, 5, 8],
    "Added Eleventh": [0, 2, 4, 10],
    "Fifth": [0, 4],
    "Fourth": [0, 3],
}


def generate_west_chords() -> list[noteseq_chord]:
    """Builds most Western-tradition chords (plus a few edge cases).

    Returns:
        Newly constructed ``noteseq_chord`` instances (also registered on
        ``WestTemp`` via their constructors).
    """
    chordseq: list[noteseq_chord] = []
    bases = [[0, 3], [0, 4]]
    triads = enl_seq(bases, [6, 7, 8])

    # PKM2014 - add two pseudo suspended chords
    suspendeds = [[0, 5, 6], [0, 5, 7], [0, 5, 8], [0, 6, 7], [0, 6, 8]]
    sevenths = enl_seq(triads, [10, 11])
    suspended_sevenths = enl_seq(suspendeds, [9, 10, 11])
    ninths = enl_seq(sevenths, [13, 14, 15])
    elevenths = enl_seq(ninths, [17, 18])
    thirteenths = enl_seq(elevenths, [20, 21])
    sevenths_and_above = (
        sevenths + ninths + elevenths + thirteenths + suspended_sevenths
    )

    # We add the power chords (and the related two-note stacks).
    chordseq.append(
        noteseq_chord("Power Fourth", WestTemp, [0, 5], CHORDTYPE_DICT["Fourth"], "4")
    )
    chordseq.append(
        noteseq_chord("Power Fifth", WestTemp, [0, 7], CHORDTYPE_DICT["Fifth"], "5")
    )
    chordseq.append(
        noteseq_chord("Tritone", WestTemp, [0, 6], CHORDTYPE_DICT["Fifth"], "T")
    )
    chordseq.append(
        noteseq_chord(
            "Power Sharp Fifth", WestTemp, [0, 8], CHORDTYPE_DICT["Fifth"], "+5"
        )
    )
    # Extra dyads in the same family as the power stacks.
    chordseq.append(
        noteseq_chord("Power Sixth", WestTemp, [0, 9], [0, 5], "6")
    )
    chordseq.append(
        noteseq_chord("Power Third", WestTemp, [0, 4], [0, 2], "3")
    )
    chordseq.append(
        noteseq_chord("Power Minor Third", WestTemp, [0, 3], [0, 2], "-3")
    )
    # Power / tritone stacks with an added sixth (no third).
    chordseq.append(
        noteseq_chord(
            "Tritone Add 6th", WestTemp, [0, 6, 9], CHORDTYPE_DICT["Triad"], "T add6"
        )
    )
    chordseq.append(
        noteseq_chord(
            "Power Fifth Add 6th",
            WestTemp,
            [0, 7, 9],
            CHORDTYPE_DICT["Suspended"],
            "5 add6",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Power Fourth Add 6th",
            WestTemp,
            [0, 5, 9],
            CHORDTYPE_DICT["Suspended"],
            "4 add6",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Power Fifth Add Flat 6th",
            WestTemp,
            [0, 7, 8],
            CHORDTYPE_DICT["Suspended"],
            "5 add-6",
        )
    )

    # Deferred — not registered. Uncomment to re-enable once names are settled.
    # CURSOR_CHORDS_DEFERRED: list[tuple[str, list[int], list[int], str]] = [
    #     ("Suspend 2nd Add 6th No 5th", [0, 2, 9], CHORDTYPE_DICT["Suspended Second"], "sus2 add6 no5"),
    #     ("Major Add 11th No 5th", [0, 4, 5], CHORDTYPE_DICT["Triad"], "maj add11 no5"),
    #     ("Flat 2nd Add 11th No 5th", [0, 1, 5], CHORDTYPE_DICT["Suspended Second"], "b2 add11 no5"),
    #     ("Minor Add 6th Add 11th No 5th", [0, 3, 5, 9], CHORDTYPE_DICT["Sixth"], "min add6 add11 no5"),
    #     ("Flat 2nd Add 11th Add 6th No 5th", [0, 1, 5, 9], CHORDTYPE_DICT["Seventh"], "b2 add11 add6 no5"),
    # ]

    # We add the diminished chords, as they take special handling.
    chordseq.append(
        noteseq_chord(
            "Diminish 7th", WestTemp, [0, 3, 6, 9], CHORDTYPE_DICT["Seventh"], "dim7"
        )
    )
    chordseq.append(
        noteseq_chord(
            "Diminish 7th Add Flat 6th",
            WestTemp,
            [0, 3, 6, 8, 9],
            CHORDTYPE_DICT["Sixth/Seventh"],
            "dim7 add -6",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Diminish 9th",
            WestTemp,
            [0, 3, 6, 9, 13],
            CHORDTYPE_DICT["Ninth"],
            "dim9",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Diminish 11th",
            WestTemp,
            [0, 3, 6, 9, 13, 16],
            CHORDTYPE_DICT["Eleventh"],
            "dim11",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Diminish 13th",
            WestTemp,
            [0, 3, 6, 9, 13, 16, 20],
            CHORDTYPE_DICT["Thirteenth"],
            "dim13",
        )
    )

    # We loop over the triads and the added ninths together. For this reason, we
    # set up some maps for the ease of iteration.
    triad_names = {
        3: {6: "Diminish 5th", 7: "Minor", 8: "Minor Sharp 5th"},
        4: {6: "Major Flat 5th", 7: "Major", 8: "Augment"},
    }
    triad_abbrv = {
        3: {6: "dim5", 7: "min", 8: "min+5"},
        4: {6: "-5", 7: "maj", 8: "+"},
    }
    add9_names = {13: " Add Flat 9th", 14: " Add 9th", 15: " Add Sharp 9th"}
    add9_abbrv = {13: " add-9", 14: " add9", 15: " add+9"}

    add11_names = {17: " Add 11th", 18: " Add Sharp 11th"}
    add11_abbrv = {17: " add11", 18: " add+11"}

    add6_names = {20: " Add Flat 6th", 21: " Add 6th"}
    add6_abbrv = {20: " add-6", 21: " add6"}

    for i in [3, 4]:
        for j in [6, 7, 8]:
            our_tname = triad_names[i][j]
            our_tabbr = triad_abbrv[i][j]
            chordseq.append(
                noteseq_chord(
                    our_tname,
                    WestTemp,
                    [0, i, j],
                    CHORDTYPE_DICT["Triad"],
                    our_tabbr,
                )
            )
            for k in [13, 14, 15]:
                if i == 3 and k == 15:
                    pass
                else:
                    chordseq.append(
                        noteseq_chord(
                            our_tname + add9_names[k],
                            WestTemp,
                            [0, i, j, k],
                            CHORDTYPE_DICT["Added Ninth"],
                            our_tabbr + add9_abbrv[k],
                        )
                    )
            for k in [17, 18]:
                if k == 18 and j == 6:
                    pass
                else:
                    chordseq.append(
                        noteseq_chord(
                            our_tname + add11_names[k],
                            WestTemp,
                            [0, i, j, k],
                            CHORDTYPE_DICT["Added Eleventh"],
                            our_tabbr + add11_abbrv[k],
                        )
                    )
                    # Perfect-fifth minor: add11 with no 5th.
                    if i == 3 and j == 7 and k == 17:
                        chordseq.append(
                            noteseq_chord(
                                "Minor Add 11th No 5th",
                                WestTemp,
                                [0, 3, 17],
                                CHORDTYPE_DICT["Added Eleventh"],
                                "min add11 no5",
                            )
                        )
            for k in [20, 21]:
                if i == 3 and j == 6 and k == 21:
                    pass  # Pattern already taken by Diminished 7 chord.
                else:
                    chordseq.append(
                        noteseq_chord(
                            our_tname + add6_names[k],
                            WestTemp,
                            [0, i, j, k],
                            CHORDTYPE_DICT["Sixth"],
                            our_tabbr + add6_abbrv[k],
                        )
                    )
                    # Perfect-fifth maj/min: add6 with no 5th (6 stored as 9).
                    if j == 7 and k == 21 and i in (3, 4):
                        no5_name = (
                            "Minor Add 6th No 5th"
                            if i == 3
                            else "Major Add 6th No 5th"
                        )
                        no5_abbr = "min6 no5" if i == 3 else "maj6 no5"
                        chordseq.append(
                            noteseq_chord(
                                no5_name,
                                WestTemp,
                                [0, i, 9],
                                CHORDTYPE_DICT["Triad"],
                                no5_abbr,
                            )
                        )

                for l in [13, 14, 15]:
                    if i == 3 and l == 15:
                        pass
                    else:
                        chordseq.append(
                            noteseq_chord(
                                our_tname + add6_names[k] + add9_names[l],
                                WestTemp,
                                [0, i, j, k, l],
                                CHORDTYPE_DICT["Sixth/Ninth"],
                                our_tabbr + add6_abbrv[k] + add9_abbrv[l],
                            )
                        )

    # Major 6th + maj7 with no 5th (from major triad + 6 + maj7 tones).
    chordseq.append(
        noteseq_chord(
            "Major 6th / 7th No 5th",
            WestTemp,
            [0, 4, 9, 11],
            CHORDTYPE_DICT["Sixth"],
            "maj6/7 no5",
        )
    )
    # Full 6/7 stacks (1–3–5–6–7), including ♭6 / ♭5 / ♯5 variants.
    # Omit *-6 / 7 +5 (♭6 and ♯5 are the same PC → 4-note collapse).
    for qname, qabbr, third, seventh in (
        ("", "", 4, 10),
        ("Major ", "maj ", 4, 11),
        ("Minor ", "min ", 3, 10),
        ("Major/Minor ", "maj/min ", 3, 11),
    ):
        for six_word, six_abbr, sixth_pc in (
            ("Sixth", "6", 9),
            ("Flat Sixth", "-6", 8),
        ):
            for f_suffix, f_abbr, fifth_pc in (
                ("", "", 7),
                (" Flat Fifth", " -5", 6),
                (" Sharp Fifth", " +5", 8),
            ):
                pcs = sorted({0, third, fifth_pc, sixth_pc, seventh})
                if len(pcs) != 5:
                    continue
                chordseq.append(
                    noteseq_chord(
                        f"{qname}{six_word} / Seventh{f_suffix}".strip(),
                        WestTemp,
                        pcs,
                        CHORDTYPE_DICT["Sixth/Seventh"],
                        f"{qabbr}{six_abbr} / 7{f_abbr}".strip(),
                    )
                )
    # Minor 7th + 11 with no 5th and no 9th.
    chordseq.append(
        noteseq_chord(
            "Minor 11th No 9th No 5th",
            WestTemp,
            [0, 3, 10, 17],
            CHORDTYPE_DICT["Eleventh"],
            "m11 no9 no5",
        )
    )

    # Then we add the suspended chords. They are treated differently from other
    # chords, as one can't put 9th, 11th or 13th on there.
    chordseq.append(
        noteseq_chord(
            "Suspend Flat 5th",
            WestTemp,
            [0, 5, 6],
            CHORDTYPE_DICT["Suspended"],
            "sus-5",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend Flat 5th Add Flat 6th",
            WestTemp,
            [0, 5, 6, 8],
            CHORDTYPE_DICT["Suspended Seventh"],
            "sus-5 add-6",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend", WestTemp, [0, 5, 7], CHORDTYPE_DICT["Suspended"], "sus"
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend Sharp 5th",
            WestTemp,
            [0, 5, 8],
            CHORDTYPE_DICT["Suspended"],
            "sus+5",
        )
    )

    # PKM2014 - add two pseudo suspended chords
    chordseq.append(
        noteseq_chord(
            "Suspend Sharp 4th",
            WestTemp,
            [0, 6, 7],
            CHORDTYPE_DICT["Suspended"],
            "sus+4",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend Sharp 4th Sharp 5th",
            WestTemp,
            [0, 6, 8],
            CHORDTYPE_DICT["Suspended"],
            "sus+4+5",
        )
    )

    # PKM2026 - suspended second chords (triads + selected adds, parallel to sus).
    sus2_triads = [
        ([0, 2, 5], "Suspend 2nd No 5th", "sus2 no5"),
        ([0, 2, 6], "Suspend 2nd Flat 5th", "sus2-5"),
        ([0, 2, 7], "Suspend 2nd", "sus2"),
        ([0, 2, 8], "Suspend 2nd Sharp 5th", "sus2+5"),
    ]
    for posn, sname, sabbr in sus2_triads:
        chordseq.append(
            noteseq_chord(
                sname, WestTemp, posn, CHORDTYPE_DICT["Suspended Second"], sabbr
            )
        )
    # Sus2 with an added fourth tone (flat/sharp 5 as cluster, or 6 / 11).
    sus2_adds = [
        ([0, 2, 5, 6], "Suspend 2nd Add Flat 5th", "sus2 add-5", "Seventh"),
        ([0, 2, 5, 8], "Suspend 2nd Add Sharp 5th", "sus2 add+5", "Seventh"),
        ([0, 2, 6, 9], "Suspend 2nd Flat 5th Add 6th", "sus2-5 add6", "Seventh"),
        ([0, 2, 7, 9], "Suspend 2nd Add 6th", "sus2 add6", "Suspended Seventh"),
        ([0, 2, 7, 17], "Suspend 2nd Add 11th", "sus2 add11", "Suspended Seventh"),
    ]
    for posn, sname, sabbr, ctype in sus2_adds:
        chordseq.append(
            noteseq_chord(sname, WestTemp, posn, CHORDTYPE_DICT[ctype], sabbr)
        )

    # Flat-2nd suspended triads (unchanged set).
    chordseq.append(
        noteseq_chord(
            "Suspend Flat 2nd Flat 5th",
            WestTemp,
            [0, 1, 6],
            CHORDTYPE_DICT["Suspended Second"],
            "sus-2-5",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend Flat 2nd",
            WestTemp,
            [0, 1, 7],
            CHORDTYPE_DICT["Suspended Second"],
            "sus-2",
        )
    )
    chordseq.append(
        noteseq_chord(
            "Suspend Flat 2nd Sharp 5th",
            WestTemp,
            [0, 1, 8],
            CHORDTYPE_DICT["Suspended Second"],
            "sus-2+5",
        )
    )

    # Afterwards, we add the 7th (including sus 7th), 9th, 11th and 13th chords.
    # Selected 9th/11th/13th parents also yield a "No 3rd" sibling (third omitted).
    no3rd_parent_abbrevs = {
        "9-5",
        "maj9",
        "9",
        "11",
        "maj / min11",
        "13",
        "maj / min13",
    }
    seen_no3rd_pcs: set[tuple[int, ...]] = set()

    for i in sevenths_and_above:
        suspendsharpfourth = False
        abbrev = ""
        name = ""
        if 5 in i:
            abbrev += "sus / "
            name += "Suspend "

        # PKM2014 - add code for two pseudo suspended 7th chords
        if len(i) == 4 and 6 in i and ((7 in i) or (8 in i)):
            abbrev += "sus+4 / "
            name += "Suspend Sharp 4th "
            suspendsharpfourth = True
        if 3 in i:
            if 11 in i:
                abbrev += "maj / min"
                name += "Major / Minor "
            else:
                abbrev += "min"
                name += "Minor "
        else:
            if 11 in i:
                abbrev += "maj"
                name += "Major "

            # PKM2014 - this is for suspended diminished chords.
            elif (
                9 in i
                and len(i) == 4
                and ((5 in i) or (6 in i and ((7 in i) or (8 in i))))
            ):
                abbrev += "dim"
                name += "Diminish "
        if 21 in i:
            abbrev += "13"
            name += "13th "
        elif 17 in i:
            abbrev += "11"
            name += "11th "
        elif 14 in i:
            abbrev += "9"
            name += "9th "
        else:
            abbrev += "7"
            name += "7th "
        if 20 in i:
            abbrev += "-13"
            name += "Flat 13th "
        if 18 in i:
            abbrev += "+11"
            name += "Sharp 11th "
        if 15 in i:
            abbrev += "+9"
            name += "Sharp 9th "
        if 13 in i:
            abbrev += "-9"
            name += "Flat 9th "
        if 8 in i:
            abbrev += "+5"
            name += "Sharp 5th "
        if 6 in i and not suspendsharpfourth:
            abbrev += "-5"
            name += "Flat 5th "

        # We eliminate chords that consist of the same note seperated by an
        # octave!
        if (
            3 in i
            and 15 in i
            or 5 in i
            and 17 in i
            or 6 in i
            and 18 in i
            or 8 in i
            and 20 in i
        ):
            pass
        else:
            name = name.rstrip()
            if 5 in i:
                our_chordtype = CHORDTYPE_DICT["Suspended Seventh"]
            elif 20 in i or 21 in i:
                our_chordtype = CHORDTYPE_DICT["Thirteenth"]
            elif 17 in i or 18 in i:
                our_chordtype = CHORDTYPE_DICT["Eleventh"]
            elif 13 in i or 14 in i or 15 in i:
                our_chordtype = CHORDTYPE_DICT["Ninth"]
            else:
                our_chordtype = CHORDTYPE_DICT["Seventh"]
            chordseq.append(noteseq_chord(name, WestTemp, i, our_chordtype, abbrev))

            # No-3rd sibling for curated 9th / 11th / 13th parents.
            if abbrev in no3rd_parent_abbrevs and (3 in i or 4 in i):
                no3_posn = [p for p in i if p not in (3, 4)]
                pc = tuple(sorted(p % 12 for p in no3_posn))
                if pc not in seen_no3rd_pcs:
                    seen_no3rd_pcs.add(pc)
                    chordseq.append(
                        noteseq_chord(
                            name + " No 3rd",
                            WestTemp,
                            no3_posn,
                            our_chordtype,
                            abbrev + " no 3",
                        )
                    )

    return chordseq


ourchords = generate_west_chords()
