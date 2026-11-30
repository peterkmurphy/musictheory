import sys
import unittest
from os import path

from musictheory.musutility import (
    enl_seq,
    multislice,
    norm_seq,
    repseq,
    rotate,
    rotate_and_zero,
    scalar_addition,
)
from musictheory.scales import (
    HARM_MAJ_NOTE_POS,
    HARM_MIN_NOTE_POS,
    MEL_MIN_NOTE_POS,
    DiminishedScale,
    HarmMajorScale,
    HarmMinorScale,
    MajorScale,
    MelMinorScale,
    noteseq,
    resolve_mode_step,
)
from musictheory.temperament import (
    CHROM_NAT_NOTE_POS,
    CHROM_NAT_NOTES,
    CHROM_SIZE,
    M_FLAT,
    M_NATURAL,
    M_SHARP,
    NSEQ_CHORD,
    NSEQ_SCALE,
    WestTemp,
    seq_dict,
)


class TestMusutility(unittest.TestCase):
    """This only tests functions in this module."""

    def setUp(self):
        self.eseq = []
        self.one_elem_seq = ["0"]
        self.one_elem_seq_one = ["1"]
        self.two_elem_seq = ["0", "1"]
        self.two_elem_seq_rot = ["1", "0"]
        self.three_elem_seq = ["0", "1", "2", "3"]
        self.three_elem_seq_left = ["1", "2", "3", "0"]
        self.three_elem_seq_right = ["3", "0", "1", "2"]
        self.all_test_seq = [
            [],
            ["0"],
            ["0", "1"],
            ["1", "0"],
            ["0", "1", "2", "3"],
            ["1", "2", "3", "0"],
            ["3", "0", "1", "2"],
        ]

    def test_rotate(self):
        self.assertEqual(rotate(self.eseq, 0), self.eseq)
        self.assertEqual(rotate(self.eseq, 1), self.eseq)
        self.assertEqual(rotate(self.eseq, -1), self.eseq)
        self.assertEqual(rotate(self.one_elem_seq, 0), self.one_elem_seq)
        self.assertEqual(rotate(self.one_elem_seq, 1), self.one_elem_seq)
        self.assertEqual(rotate(self.one_elem_seq, -1), self.one_elem_seq)
        self.assertEqual(rotate(self.two_elem_seq, 0), self.two_elem_seq)
        self.assertEqual(rotate(self.two_elem_seq, 1), self.two_elem_seq_rot)
        self.assertEqual(rotate(self.two_elem_seq, -1), self.two_elem_seq_rot)
        self.assertEqual(rotate(self.three_elem_seq, 0), self.three_elem_seq)
        self.assertEqual(rotate(self.three_elem_seq, 1), self.three_elem_seq_left)
        self.assertEqual(rotate(self.three_elem_seq, -1), self.three_elem_seq_right)

    def test_scalar_addition(self):

        # Tests on small sequences.

        self.assertEqual(scalar_addition([], 0, 0), [])
        self.assertEqual(scalar_addition([], 0, 5), [])
        self.assertEqual(scalar_addition([], 5, 0), [])
        self.assertEqual(scalar_addition([], 5, 5), [])
        self.assertEqual(scalar_addition([1], 0, 0), [1])
        self.assertEqual(scalar_addition([1], 0, 5), [1])
        self.assertEqual(scalar_addition([1], 5, 0), [6])
        self.assertEqual(scalar_addition([1], 5, 5), [1])
        self.assertEqual(scalar_addition([-1], 0, 0), [-1])
        self.assertEqual(scalar_addition([-1], 0, 5), [4])
        self.assertEqual(scalar_addition([-1], 5, 0), [4])
        self.assertEqual(scalar_addition([-1], 5, 5), [4])
        # Tests on sequences used in the representation of the major chord.

        self.assertEqual(scalar_addition([4, 7, 0], -4, 12), [0, 3, 8])
        self.assertEqual(scalar_addition([3, 8, 0], -3, 12), [0, 5, 9])
        self.assertEqual(scalar_addition([5, 9, 0], -5, 12), [0, 4, 7])
        self.assertEqual(scalar_addition([2, 4, 0], -2, 7), [0, 2, 5])
        self.assertEqual(scalar_addition([2, 5, 0], -2, 7), [0, 3, 5])
        self.assertEqual(scalar_addition([3, 5, 0], -3, 7), [0, 2, 4])

    def test_rotate_and_zero(self):

        # Tests on small sequences.

        self.assertEqual(rotate_and_zero([], 0, 0), [])
        self.assertEqual(rotate_and_zero([], 0, 5), [])
        self.assertEqual(rotate_and_zero([], 5, 0), [])
        self.assertEqual(rotate_and_zero([], 5, 5), [])
        self.assertEqual(rotate_and_zero([1], 0, 0), [0])
        self.assertEqual(rotate_and_zero([1], 0, 5), [0])
        self.assertEqual(rotate_and_zero([1], 5, 0), [0])
        self.assertEqual(rotate_and_zero([1], 5, 5), [0])
        self.assertEqual(rotate_and_zero([-1], 0, 0), [0])
        self.assertEqual(rotate_and_zero([-1], 0, 5), [0])
        self.assertEqual(rotate_and_zero([-1], 5, 0), [0])
        self.assertEqual(rotate_and_zero([-1], 5, 5), [0])
        # Tests on sequences used in the representation of the major chord.

        self.assertEqual(rotate_and_zero([0, 4, 7], 1, 12), [0, 3, 8])
        self.assertEqual(rotate_and_zero([0, 3, 8], 1, 12), [0, 5, 9])
        self.assertEqual(rotate_and_zero([0, 5, 9], 1, 12), [0, 4, 7])
        self.assertEqual(rotate_and_zero([0, 2, 4], 1, 7), [0, 2, 5])
        self.assertEqual(rotate_and_zero([0, 2, 5], 1, 7), [0, 3, 5])
        self.assertEqual(rotate_and_zero([0, 3, 5], 1, 7), [0, 2, 4])
        # And one for the diminished chord.

        self.assertEqual(rotate_and_zero([0, 3, 6, 9], 1, 12), [0, 3, 6, 9])

    def test_multislice(self):
        zero_slice = [0]
        # For all sequences, the empty slice ([]) acting on it returns [], irrespective
        # of the modulo and the offset.

        for i in range(8):
            for j in range(4):
                for k in self.all_test_seq:
                    self.assertEqual(multislice(k, self.eseq, i, j), self.eseq)

        # For all sequences of one element, the zero slice ([0]) returns the same
        # sequence, irrespective of the modulo and the offset.

        for i in range(4):
            for j in range(4):
                self.assertEqual(
                    multislice(self.one_elem_seq, zero_slice, i, j), self.one_elem_seq
                )

        # Now we try slices on two elements.

        for j in range(4):
            for i in [0, 2, 4, 6]:
                self.assertEqual(
                    multislice(self.two_elem_seq, zero_slice, j, i), self.one_elem_seq
                )
                self.assertEqual(
                    multislice(self.two_elem_seq_rot, zero_slice, j, i),
                    self.one_elem_seq_one,
                )
            for i in [1, 3, 5, 7]:
                self.assertEqual(
                    multislice(self.two_elem_seq, zero_slice, j, i),
                    self.one_elem_seq_one,
                )
                self.assertEqual(
                    multislice(self.two_elem_seq_rot, zero_slice, j, i),
                    self.one_elem_seq,
                )

    # Slices of three elements should be tested later, but I would rather look at
    # implementing other routines. I may come back to them, or not.

    def test_repseq(self):
        doubler = lambda x: x * 2
        self.assertEqual(repseq(self.eseq), "")
        self.assertEqual(repseq(self.eseq, doubler), "")
        self.assertEqual(repseq([1]), "1")
        self.assertEqual(repseq([1], doubler), "2")
        self.assertEqual(repseq([1, 2]), "1, 2")
        self.assertEqual(repseq([1, 2], doubler), "2, 4")

    def test_enl_seq(self):
        self.assertEqual(enl_seq(self.eseq, self.eseq), self.eseq)
        self.assertEqual(enl_seq(self.eseq, self.one_elem_seq), self.eseq)
        # Rows must be sequences of items (list-of-lists), not a flat list.
        self.assertEqual(enl_seq([self.one_elem_seq], self.eseq), self.eseq)
        self.assertEqual(enl_seq([["0"]], self.one_elem_seq_one), [["0", "1"]])

    def test_norm_seq(self):
        self.assertEqual(norm_seq([7, 6, 5], 7), [0, 5, 6])
        self.assertEqual(norm_seq([5, 6, 7], 7), [0, 5, 6])
        self.assertEqual(norm_seq([7, 6, 5], 12), [5, 6, 7])
        self.assertEqual(norm_seq([5, 6, 7], 12), [5, 6, 7])


class TestTemperament(unittest.TestCase):
    """This tests the temperament class. it also tests the seq_dict
    class and un_unicode_accdtls function, as they are associated.
    """

    def tearDown(self):
        # test_temperament_dict temporarily overwrites the global "Major"
        # scale entry with a bare list; restore the catalogue object so later
        # tests (under pytest's shared process) still see MajorScale.
        MajorScale.register_with_temp()

    def setUp(self):
        self.chromabsrep = [
            "C",
            "C" + M_SHARP,
            "D",
            "E" + M_FLAT,
            "E",
            "F",
            "F" + M_SHARP,
            "G",
            "A" + M_FLAT,
            "A",
            "B" + M_FLAT,
            "B" + M_NATURAL,
        ]
        self.chrom_as_sharp = [
            "C",
            "C" + M_SHARP,
            "D",
            "D" + M_SHARP,
            "E",
            "F",
            "F" + M_SHARP,
            "G",
            "G" + M_SHARP,
            "A",
            "A" + M_SHARP,
            "B",
        ]
        self.chrom_as_flat = [
            "C",
            "D" + M_FLAT,
            "D",
            "E" + M_FLAT,
            "E",
            "F",
            "G" + M_FLAT,
            "G",
            "A" + M_FLAT,
            "A",
            "B" + M_FLAT,
            "B",
        ]
        self.triad_pattern = [0, 2, 4]
        self.major_interval = [0, 4, 7]
        self.ourseqdict = seq_dict([NSEQ_SCALE, NSEQ_CHORD], WestTemp)
        self.majorchord = ["Major", "maj", self.major_interval]
        self.majorscale = ["Major", [], CHROM_NAT_NOTE_POS]
        self.seq_maps = seq_dict([NSEQ_SCALE, NSEQ_CHORD], WestTemp)
        self.seq_maps.add_elem(
            self.majorchord, NSEQ_CHORD, "Major", "maj", self.major_interval
        )
        self.seq_maps.add_elem(
            self.majorscale, NSEQ_SCALE, "Major", [], CHROM_NAT_NOTE_POS
        )

    def test_temperament_init_(self):
        self.assertEqual(WestTemp.no_keys, CHROM_SIZE)
        self.assertEqual(WestTemp.no_nat_keys, 7)
        self.assertEqual(WestTemp.nat_keys, CHROM_NAT_NOTES)
        self.assertEqual(WestTemp.nat_key_posn, CHROM_NAT_NOTE_POS)
        for i in range(7):
            note_desired = CHROM_NAT_NOTES[i]
            note_index = WestTemp.nat_key_pos_lookup[note_desired]
            self.assertEqual(WestTemp.pos_lookup_nat_key[note_index], note_desired)

    def test_temperament_get_pos_of_key(self):
        for i in range(CHROM_SIZE):
            self.assertEqual(WestTemp.get_pos_of_key(self.chromabsrep[i]), i)

    def test_temperament_get_key_of_pos(self):
        for i in range(CHROM_SIZE):
            self.assertEqual(
                WestTemp.get_key_of_pos(i, None, True), self.chrom_as_sharp[i]
            )
            self.assertEqual(
                WestTemp.get_key_of_pos(i, None, False), self.chrom_as_flat[i]
            )
            if i < 6:
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "C", False), "C" + (M_SHARP * i)
                )
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "B", False), "B" + (M_SHARP * (i + 1))
                )
            elif i == 6:
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "C", False), "C" + (M_SHARP * 6)
                )
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "B", False), "B" + (M_FLAT * 5)
                )
            else:
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "C", False), "C" + (M_FLAT * (12 - i))
                )
                self.assertEqual(
                    WestTemp.get_key_of_pos(i, "B", False), "B" + (M_FLAT * (11 - i))
                )

    def test_get_note_sequence(self):
        self.assertEqual(
            WestTemp.get_note_sequence("C", self.major_interval, None, False),
            ["C", "E", "G"],
        )
        self.assertEqual(
            WestTemp.get_note_sequence("C", self.major_interval, None, True),
            ["C", "E", "G"],
        )
        self.assertEqual(
            WestTemp.get_note_sequence(
                "C", self.major_interval, self.triad_pattern, True
            ),
            ["C", "E", "G"],
        )
        self.assertEqual(
            WestTemp.get_note_sequence("C#", self.major_interval, None, False),
            ["D" + M_FLAT, "F", "A" + M_FLAT],
        )
        self.assertEqual(
            WestTemp.get_note_sequence("C#", self.major_interval, None, True),
            ["C" + M_SHARP, "F", "G" + M_SHARP],
        )
        self.assertEqual(
            WestTemp.get_note_sequence(
                "C#", self.major_interval, self.triad_pattern, True
            ),
            ["C" + M_SHARP, "E" + M_SHARP, "G" + M_SHARP],
        )
        self.assertEqual(
            WestTemp.get_note_sequence("Db", self.major_interval, None, False),
            ["D" + M_FLAT, "F", "A" + M_FLAT],
        )
        self.assertEqual(
            WestTemp.get_note_sequence("Db", self.major_interval, None, True),
            ["C" + M_SHARP, "F", "G" + M_SHARP],
        )
        self.assertEqual(
            WestTemp.get_note_sequence(
                "Db", self.major_interval, self.triad_pattern, True
            ),
            ["D" + M_FLAT, "F", "A" + M_FLAT],
        )

    def test_get_keyseq_notes(self):
        self.assertEqual(WestTemp.get_keyseq_notes(["C", "E", "G"]), ["C", [0, 4, 7]])
        self.assertEqual(
            WestTemp.get_keyseq_notes(["C" + M_SHARP, "F", "A" + M_FLAT]),
            ["C" + M_SHARP, [0, 4, 7]],
        )
        self.assertEqual(
            WestTemp.get_keyseq_notes(["D" + M_FLAT, "F", "A" + M_FLAT]),
            ["D" + M_FLAT, [0, 4, 7]],
        )

    # PKM2020 - test failing
    #    def test_un_unicode_accdtls(self):
    #        """ We also do testing for the un_unicode_accdtls function. """
    #        self.assertEqual(repseq(self.chromabsrep, un_unicode_accdtls),
    #            "C, C#, D, Eb, E, F, F#, G, Ab, A, Bb, B");

    def test_seq_dict(self):
        """Fits all testing for the seq_dict class in here."""
        self.assertTrue(self.seq_maps.check_nseqby_subdict(NSEQ_CHORD))
        self.assertTrue(self.seq_maps.check_nseqby_subdict(NSEQ_SCALE))
        self.assertFalse(self.seq_maps.check_nseqby_subdict(666))
        self.assertTrue(self.seq_maps.check_nseqby_name(NSEQ_CHORD, "Major"))
        self.assertTrue(self.seq_maps.check_nseqby_name(NSEQ_SCALE, "Major"))
        self.assertFalse(self.seq_maps.check_nseqby_name(NSEQ_CHORD, "Minor"))
        self.assertFalse(self.seq_maps.check_nseqby_name(NSEQ_SCALE, "Minor"))
        self.assertTrue(self.seq_maps.check_nseqby_abbrv(NSEQ_CHORD, "maj"))
        self.assertFalse(self.seq_maps.check_nseqby_abbrv(NSEQ_SCALE, "maj"))
        self.assertFalse(self.seq_maps.check_nseqby_abbrv(NSEQ_CHORD, "min"))
        self.assertFalse(self.seq_maps.check_nseqby_abbrv(NSEQ_SCALE, "min"))
        self.assertFalse(
            self.seq_maps.check_nseqby_seqpos(NSEQ_CHORD, CHROM_NAT_NOTE_POS)
        )
        self.assertTrue(
            self.seq_maps.check_nseqby_seqpos(NSEQ_SCALE, CHROM_NAT_NOTE_POS)
        )
        self.assertTrue(
            self.seq_maps.check_nseqby_seqpos(NSEQ_CHORD, self.major_interval)
        )
        self.assertFalse(
            self.seq_maps.check_nseqby_seqpos(NSEQ_SCALE, self.major_interval)
        )
        self.assertEqual(
            self.seq_maps.get_nseqby_name("Major", NSEQ_CHORD), self.majorchord
        )
        self.assertEqual(
            self.seq_maps.get_nseqby_name("Major", NSEQ_SCALE), self.majorscale
        )
        self.assertEqual(
            self.seq_maps.get_nseqby_abbrv("maj", NSEQ_CHORD), self.majorchord
        )
        self.assertEqual(
            self.seq_maps.get_nseqby_seqpos(self.major_interval, NSEQ_CHORD),
            self.majorchord,
        )
        self.assertEqual(
            self.seq_maps.get_nseqby_seqpos(CHROM_NAT_NOTE_POS, NSEQ_SCALE),
            self.majorscale,
        )

    def test_temperament_dict(self):
        """Like test_seq_dict, but checks dictionary in WestTemp."""
        self.assertTrue(WestTemp.check_nseqby_subdict(NSEQ_CHORD))
        self.assertTrue(WestTemp.check_nseqby_subdict(NSEQ_SCALE))
        self.assertFalse(WestTemp.check_nseqby_subdict(666))
        WestTemp.add_elem(
            self.majorchord, NSEQ_CHORD, "Major", "maj", self.major_interval
        )
        WestTemp.add_elem(self.majorscale, NSEQ_SCALE, "Major", [], CHROM_NAT_NOTE_POS)
        self.assertTrue(WestTemp.check_nseqby_name(NSEQ_CHORD, "Major"))
        self.assertTrue(WestTemp.check_nseqby_name(NSEQ_SCALE, "Major"))
        # Sparse-map checks: skip once musictheory.chords has registered globals.
        if "musictheory.chords" not in sys.modules:
            self.assertFalse(WestTemp.check_nseqby_name(NSEQ_CHORD, "Minor"))
            self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_CHORD, "min"))
            self.assertFalse(
                WestTemp.check_nseqby_seqpos(NSEQ_CHORD, CHROM_NAT_NOTE_POS)
            )
        self.assertFalse(WestTemp.check_nseqby_name(NSEQ_SCALE, "Minor"))
        self.assertTrue(WestTemp.check_nseqby_abbrv(NSEQ_CHORD, "maj"))
        self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_SCALE, "maj"))
        self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_SCALE, "min"))
        self.assertTrue(WestTemp.check_nseqby_seqpos(NSEQ_SCALE, CHROM_NAT_NOTE_POS))
        self.assertTrue(WestTemp.check_nseqby_seqpos(NSEQ_CHORD, self.major_interval))
        self.assertEqual(WestTemp.get_nseqby_name("Major", NSEQ_CHORD), self.majorchord)
        self.assertEqual(WestTemp.get_nseqby_name("Major", NSEQ_SCALE), self.majorscale)
        self.assertEqual(WestTemp.get_nseqby_abbrv("maj", NSEQ_CHORD), self.majorchord)
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(self.major_interval, NSEQ_CHORD), self.majorchord
        )
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(CHROM_NAT_NOTE_POS, NSEQ_SCALE), self.majorscale
        )


class TestNoteSeqAndScales(unittest.TestCase):
    """This tests the note_seq and scales class."""

    def setUp(self):
        self.majorscale = MajorScale
        self.melminscale = MelMinorScale
        self.harmminscale = HarmMinorScale
        self.harmmajscale = HarmMajorScale
        self.dorianscale = WestTemp.get_nseqby_seqpos(
            [0, 2, 3, 5, 7, 9, 10], NSEQ_SCALE
        )
        self.locrianscale = WestTemp.get_nseqby_seqpos(
            [0, 1, 3, 5, 6, 8, 10], NSEQ_SCALE
        )
        self.superlocrianscale = WestTemp.get_nseqby_seqpos(
            [0, 1, 3, 4, 6, 8, 10], NSEQ_SCALE
        )
        self.ultralocrianscale = WestTemp.get_nseqby_seqpos(
            [0, 1, 3, 4, 6, 8, 9], NSEQ_SCALE
        )
        self.dubflat7locrianscale = WestTemp.get_nseqby_seqpos(
            [0, 1, 3, 5, 6, 8, 9], NSEQ_SCALE
        )
        self.majorchord = noteseq(
            "TestMajor", NSEQ_SCALE, WestTemp, [0, 4, 7], [0, 2, 4]
        )

    def test_temperament_dict(self):
        """Like test_seq_dict, but checks dictionary in WestTemp."""
        self.assertTrue(WestTemp.check_nseqby_subdict(NSEQ_CHORD))
        self.assertTrue(WestTemp.check_nseqby_subdict(NSEQ_SCALE))
        self.assertFalse(WestTemp.check_nseqby_subdict(666))
        self.assertTrue(WestTemp.check_nseqby_name(NSEQ_SCALE, "Major"))
        if "musictheory.chords" not in sys.modules:
            self.assertFalse(WestTemp.check_nseqby_name(NSEQ_CHORD, "Minor"))
            self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_CHORD, "min"))
            self.assertFalse(
                WestTemp.check_nseqby_seqpos(NSEQ_CHORD, CHROM_NAT_NOTE_POS)
            )
        self.assertFalse(WestTemp.check_nseqby_name(NSEQ_SCALE, "Minor"))
        self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_SCALE, "maj"))
        self.assertFalse(WestTemp.check_nseqby_abbrv(NSEQ_SCALE, "min"))
        self.assertTrue(WestTemp.check_nseqby_seqpos(NSEQ_SCALE, CHROM_NAT_NOTE_POS))
        self.assertEqual(WestTemp.get_nseqby_name("Major", NSEQ_SCALE), self.majorscale)
        self.assertEqual(
            WestTemp.get_nseqby_name("Ionian", NSEQ_SCALE), self.majorscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Melodic Minor", NSEQ_SCALE), self.melminscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Jazz Minor", NSEQ_SCALE), self.melminscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Harmonic Minor", NSEQ_SCALE), self.harmminscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Harmonic Major", NSEQ_SCALE), self.harmmajscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Dorian", NSEQ_SCALE), self.dorianscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Locrian", NSEQ_SCALE), self.locrianscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Superlocrian", NSEQ_SCALE), self.superlocrianscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Ultralocrian", NSEQ_SCALE), self.ultralocrianscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_name("Locrian " + M_FLAT + M_FLAT + "7", NSEQ_SCALE),
            self.dubflat7locrianscale,
        )
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(CHROM_NAT_NOTE_POS, NSEQ_SCALE), self.majorscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(MEL_MIN_NOTE_POS, NSEQ_SCALE), self.melminscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(HARM_MIN_NOTE_POS, NSEQ_SCALE), self.harmminscale
        )
        self.assertEqual(
            WestTemp.get_nseqby_seqpos(HARM_MAJ_NOTE_POS, NSEQ_SCALE), self.harmmajscale
        )

    def test_get_notes_for_key(self):
        self.assertEqual(self.majorchord.get_notes_for_key("Eb", 0, [0]), ["E\u266d"])
        self.assertEqual(self.majorchord.get_notes_for_key("Eb", 1, [0]), ["G"])
        self.assertEqual(self.majorchord.get_notes_for_key("Eb", 2, [0]), ["B\u266d"])
        self.assertEqual(self.majorchord.get_notes_for_key("Eb", 3, [0]), ["E\u266d"])
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 0, [0, 2]), ["E\u266d", "B\u266d"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 1, [0, 2]), ["G", "E\u266d"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 2, [0, 2]), ["B\u266d", "G"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 3, [0, 2]), ["E\u266d", "B\u266d"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 0, [0, 1]), ["E\u266d", "G"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 1, [0, 1]), ["G", "B\u266d"]
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 2, [0, 1]),
            [
                "B\u266d",
                "E\u266d",
            ],
        )
        self.assertEqual(
            self.majorchord.get_notes_for_key("Eb", 3, [0, 1]), ["E\u266d", "G"]
        )
        self.assertEqual(
            self.majorscale.get_notes_for_key("C", 3, [0, 1, 2, 3]),
            ["F", "G", "A", "B"],
        )

    def test_diminished_slice_uses_scale_length_modulus(self):
        """Index 7 must select the 8th degree (mod 8), not wrap as 7%7→0."""
        DiminishedScale.register_with_temp()
        notes = DiminishedScale.get_notes_for_key("C")
        self.assertEqual(len(notes), 8)
        self.assertEqual(
            DiminishedScale.get_notes_for_key("C", 0, [7]),
            [notes[7]],
        )
        self.assertEqual(
            DiminishedScale.get_notes_for_key("C", 0, [0, 2, 4, 7]),
            [notes[0], notes[2], notes[4], notes[7]],
        )
        # 7 % 7 would wrongly equal 0; with mod 8, index 7 ≠ index 0.
        self.assertNotEqual(notes[7], notes[0])
        posn = DiminishedScale.get_posn_for_offset(0, [0, 2, 4, 7], raz=True)
        self.assertEqual(len(posn), 4)
        self.assertEqual(posn[0], 0)

    def test_get_posn_for_offset(self):
        self.assertEqual(self.majorchord.get_posn_for_offset(0, raz=False), [0, 4, 7])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, raz=True), [0, 4, 7])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [0], raz=False), [0])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [0], raz=True), [0])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [1], raz=False), [4])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [1], raz=True), [0])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [2], raz=False), [7])
        self.assertEqual(self.majorchord.get_posn_for_offset(0, [2], raz=True), [0])
        self.assertEqual(self.majorchord.get_posn_for_offset(1, raz=False), [4, 7, 0])
        self.assertEqual(self.majorchord.get_posn_for_offset(1, raz=True), [0, 3, 8])
        self.assertEqual(self.majorchord.get_posn_for_offset(1, [0], raz=False), [4])
        self.assertEqual(self.majorchord.get_posn_for_offset(1, [0], raz=True), [0])
        self.assertEqual(
            self.majorscale.get_posn_for_offset(0, [0, 2, 4], raz=True), [0, 4, 7]
        )
        self.assertEqual(
            self.majorscale.get_posn_for_offset(1, [0, 2, 4], raz=True), [0, 3, 7]
        )
        self.assertEqual(
            self.majorscale.get_posn_for_offset(3, [0, 2, 4], raz=True), [0, 4, 7]
        )
        self.assertEqual(
            self.majorscale.get_posn_for_offset(4, [0, 2, 4], raz=True), [0, 4, 7]
        )
        self.assertEqual(
            self.majorscale.get_posn_for_offset(6, [0, 2, 4], raz=True), [0, 3, 6]
        )


class TestWestChordCatalogueRegression(unittest.TestCase):
    """Retain every chord from the frozen Western catalogue baseline.

    Baseline captures the full ``generate_west_chords`` output (including
    stabilized additions). Refactors may move generation into loops, but must
    not drop or rename any baseline entry.
    """

    @classmethod
    def setUpClass(cls):
        from musictheory import chords as chords_mod

        # Ensure catalogue is loaded (may already be from other imports).
        cls.ourchords = chords_mod.ourchords
        baseline_path = path.join(
            path.dirname(path.abspath(__file__)),
            "west_chord_catalogue_baseline.tsv",
        )
        expected = set()
        with open(baseline_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.rstrip("\n")
                if not line:
                    continue
                posn_s, name, abbr = line.split("\t")
                posn = tuple(int(x) for x in posn_s.split(",")) if posn_s else ()
                expected.add((posn, name, abbr))
        cls.baseline = expected

    def test_baseline_chords_retained(self):
        actual = {
            (tuple(ch.nseq_posn), ch.nseq_name, ch.nseq_abbrev)
            for ch in self.ourchords
        }
        missing = self.baseline - actual
        self.assertEqual(
            missing,
            set(),
            msg=f"{len(missing)} baseline chord(s) missing, e.g. {next(iter(missing)) if missing else ''}",
        )


class TestZzSonoritiesAndChordTable(unittest.TestCase):
    """Sonority sets and HTML table rendering.

    Imports ``musictheory.chordgenerator`` (and thus ``chords``) lazily so
    earlier sparse WestTemp dictionary tests still see an empty chord map.
    """

    @classmethod
    def setUpClass(cls):
        from musictheory.chordgenerator import (
            DIMINISHED_SONORITIES,
            DIMINISHED_SONORITIES_RESERVE,
            HEPTATONIC_SONORITIES,
            HEPTATONIC_SONORITIES_RESERVE,
            SONORITY_PRIORITY,
            SONORITY_SLICES,
            chordgentable,
            populate_scale_chords,
            sonorities_for_nseq_len,
            sonorities_for_scale,
        )

        # Earlier temperament tests may overwrite WestTemp's "Major" entry
        # with a stub list; restore the real scale objects.
        MajorScale.register_with_temp()
        DiminishedScale.register_with_temp()

        cls.HEPTATONIC_SONORITIES = HEPTATONIC_SONORITIES
        cls.HEPTATONIC_SONORITIES_RESERVE = HEPTATONIC_SONORITIES_RESERVE
        cls.DIMINISHED_SONORITIES = DIMINISHED_SONORITIES
        cls.DIMINISHED_SONORITIES_RESERVE = DIMINISHED_SONORITIES_RESERVE
        cls.SONORITY_PRIORITY = SONORITY_PRIORITY
        cls.SONORITY_SLICES = SONORITY_SLICES
        cls.chordgentable = staticmethod(chordgentable)
        cls.populate_scale_chords = staticmethod(populate_scale_chords)
        cls.sonorities_for_nseq_len = staticmethod(sonorities_for_nseq_len)
        cls.sonorities_for_scale = staticmethod(sonorities_for_scale)

    def test_sonorities_by_degree_count(self):
        self.assertEqual(
            self.sonorities_for_nseq_len(7), self.HEPTATONIC_SONORITIES
        )
        self.assertEqual(
            self.sonorities_for_nseq_len(8), self.DIMINISHED_SONORITIES
        )
        self.assertEqual(
            self.sonorities_for_nseq_len(5), self.HEPTATONIC_SONORITIES
        )
        self.assertEqual(
            self.sonorities_for_scale(MajorScale), self.HEPTATONIC_SONORITIES
        )
        self.assertEqual(
            self.sonorities_for_scale(DiminishedScale), self.DIMINISHED_SONORITIES
        )
        for name in self.DIMINISHED_SONORITIES:
            self.assertNotIn(name, self.HEPTATONIC_SONORITIES)
            self.assertIn(name, self.SONORITY_SLICES)
        for name in self.HEPTATONIC_SONORITIES:
            self.assertIn(name, self.SONORITY_SLICES)
        self.assertIn("1\u20133\u20135 (Triad chords)", self.HEPTATONIC_SONORITIES)
        self.assertIn("1\u20133\u20135\u20137 (Seventh chords)", self.HEPTATONIC_SONORITIES)
        self.assertIn("1\u20135 (Interval II)", self.DIMINISHED_SONORITIES)
        self.assertEqual(self.SONORITY_SLICES["1\u20135 (Interval II)"], [0, 4])
        self.assertIn("1\u20133\u20135\u20137 (Four Notes IV)", self.DIMINISHED_SONORITIES)
        self.assertEqual(
            self.SONORITY_SLICES["1\u20133\u20135\u20137 (Four Notes IV)"], [0, 2, 4, 6]
        )
        self.assertIn("1\u20133\u20135\u20138 (Four Notes V)", self.DIMINISHED_SONORITIES)
        self.assertEqual(
            self.SONORITY_SLICES["1\u20133\u20135\u20138 (Four Notes V)"], [0, 2, 4, 7]
        )
        self.assertEqual(len(self.HEPTATONIC_SONORITIES), 47)
        self.assertEqual(len(self.HEPTATONIC_SONORITIES_RESERVE), 8)
        self.assertEqual(len(self.DIMINISHED_SONORITIES), 62)
        hept_p = [self.SONORITY_PRIORITY[n] for n in self.HEPTATONIC_SONORITIES]
        dim_p = [self.SONORITY_PRIORITY[n] for n in self.DIMINISHED_SONORITIES]
        self.assertEqual(hept_p.count(1), 17)
        self.assertEqual(hept_p.count(2), 14)
        self.assertEqual(hept_p.count(3), 16)
        self.assertEqual(dim_p.count(1), 19)
        self.assertEqual(dim_p.count(2), 20)
        self.assertEqual(dim_p.count(3), 23)
        self.assertEqual(
            len(self.sonorities_for_nseq_len(7, priority="essential")), 17
        )
        self.assertEqual(
            len(self.sonorities_for_nseq_len(7, priority="important")), 31
        )
        self.assertEqual(len(self.sonorities_for_nseq_len(7, priority="all")), 47)
        self.assertEqual(
            len(self.sonorities_for_nseq_len(8, priority="essential")), 19
        )
        self.assertEqual(
            len(self.sonorities_for_nseq_len(8, priority="important")), 39
        )
        self.assertEqual(len(self.sonorities_for_nseq_len(8, priority="all")), 62)
        essential_major = self.populate_scale_chords(
            "Major", "C", priority="essential"
        )
        self.assertEqual(len(essential_major.rows), 17)
        self.assertEqual(
            self.DIMINISHED_SONORITIES_RESERVE,
            [
                "1\u20132\u20137 (Triad Reserve)",
                "1\u20133\u20134\u20137 (Four Notes Reserve)",
            ],
        )
        self.assertEqual(
            self.SONORITY_SLICES["1\u20132\u20137 (Triad Reserve)"], [0, 1, 6]
        )
        self.assertEqual(
            self.SONORITY_SLICES["1\u20133\u20134\u20137 (Four Notes Reserve)"],
            [0, 2, 3, 6],
        )
        self.assertNotIn(
            "1\u20132\u20137 (Triad Reserve)", self.DIMINISHED_SONORITIES
        )
        self.assertNotIn(
            "1\u20133\u20134\u20137 (Four Notes Reserve)", self.DIMINISHED_SONORITIES
        )
        for name in self.HEPTATONIC_SONORITIES_RESERVE:
            self.assertIn(name, self.SONORITY_SLICES)
            self.assertNotIn(name, self.HEPTATONIC_SONORITIES)
        self.assertEqual(
            self.SONORITY_SLICES[
                "1\u20133\u20134 (Diminish 5th / Major Flat 5th / Suspend Flat 5th)"
            ],
            [0, 2, 3],
        )
        major = self.populate_scale_chords("Major", "C")
        self.assertNotIn(
            "1\u20133\u20134 (Diminish 5th / Major Flat 5th / Suspend Flat 5th)",
            [row.chord_type for row in major.rows],
        )
        for names in (self.HEPTATONIC_SONORITIES, self.DIMINISHED_SONORITIES):
            keys = [
                (len(self.SONORITY_SLICES[n]), self.SONORITY_SLICES[n]) for n in names
            ]
            self.assertEqual(keys, sorted(keys))
        dim_idx_tuples = [
            tuple(self.SONORITY_SLICES[n]) for n in self.DIMINISHED_SONORITIES
        ]
        self.assertEqual(len(dim_idx_tuples), len(set(dim_idx_tuples)))
        self.assertEqual(
            self.DIMINISHED_SONORITIES[:3],
            [
                "1\u20134 (Interval I)",
                "1\u20135 (Interval II)",
                "1\u20136 (Interval III)",
            ],
        )
        self.assertEqual(self.SONORITY_SLICES["1\u20136 (Interval III)"], [0, 5])
        self.assertIn("1\u20133 (Power Third)", self.HEPTATONIC_SONORITIES)
        self.assertIn("1\u20134 (Power Fourth)", self.HEPTATONIC_SONORITIES)
        self.assertIn("1\u20136 (Power Sixth)", self.HEPTATONIC_SONORITIES)
        self.assertIn(
            "1\u20133\u20137\u201311\u201313 (Thirteenth no fifth no ninth chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertIn(
            "1\u20133\u20135\u20139\u201311\u201313 (Thirteenth no seventh chords)",
            self.HEPTATONIC_SONORITIES_RESERVE,
        )
        self.assertIn(
            "1\u20133\u20137\u20139\u201311\u201313 (Thirteenth no fifth chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertIn(
            "1\u20133\u20135\u20137\u20139\u201313 (Thirteenth no eleventh chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertIn(
            "1\u20135\u20137\u20139\u201311\u201313 (Thirteenth no third chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertIn(
            "1\u20133\u20135\u20137\u201311\u201313 (Thirteenth no ninth chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertNotIn(
            "Cursor-added (7-note): Major Sixth",
            " ".join(self.HEPTATONIC_SONORITIES),
        )
        self.assertIn(
            "1\u20133\u20135\u20136\u20137 (Sixth / Seventh chords)",
            self.HEPTATONIC_SONORITIES,
        )
        self.assertIn(
            "1\u20136\u20137 (Sixths / Sevenths no third fifth chords)",
            self.HEPTATONIC_SONORITIES_RESERVE,
        )

    def test_priority_chord_catalogue_registrations(self):
        """Priority 1–3 unmatched shapes are registered for table lookup."""
        expected = [
            # Priority 1 (stable names)
            ([0, 9], "Power Sixth", "6"),
            ([0, 4], "Power Third", "3"),
            ([0, 3], "Power Minor Third", "-3"),
            ([0, 3, 9], "Minor Add 6th No 5th", "min6 no5"),
            ([0, 2, 5], "Suspend 2nd No 5th", "sus2 no5"),
            ([0, 4, 9], "Major Add 6th No 5th", "maj6 no5"),
            ([0, 6, 9], "Tritone Add 6th", "T add6"),
            ([0, 7, 9], "Power Fifth Add 6th", "5 add6"),
            ([0, 5, 9], "Power Fourth Add 6th", "4 add6"),
            ([0, 7, 8], "Power Fifth Add Flat 6th", "5 add-6"),
            ([0, 5, 6, 8], "Suspend Flat 5th Add Flat 6th", "sus-5 add-6"),
            ([0, 2, 5, 8], "Suspend 2nd Add Sharp 5th", "sus2 add+5"),
            ([0, 2, 5, 6], "Suspend 2nd Add Flat 5th", "sus2 add-5"),
            ([0, 2, 6, 9], "Suspend 2nd Flat 5th Add 6th", "sus2-5 add6"),
            ([0, 2, 7, 9], "Suspend 2nd Add 6th", "sus2 add6"),
            ([0, 4, 9, 11], "Major 6th / 7th No 5th", "maj6/7 no5"),
            # 6/7 family (20): plain + ♭6 / ♭5 / ♯5; no *-6/+5 collapses
            ([0, 4, 7, 9, 10], "Sixth / Seventh", "6 / 7"),
            ([0, 4, 6, 9, 10], "Sixth / Seventh Flat Fifth", "6 / 7 -5"),
            ([0, 4, 8, 9, 10], "Sixth / Seventh Sharp Fifth", "6 / 7 +5"),
            ([0, 4, 7, 8, 10], "Flat Sixth / Seventh", "-6 / 7"),
            ([0, 4, 6, 8, 10], "Flat Sixth / Seventh Flat Fifth", "-6 / 7 -5"),
            ([0, 4, 7, 9, 11], "Major Sixth / Seventh", "maj 6 / 7"),
            ([0, 4, 6, 9, 11], "Major Sixth / Seventh Flat Fifth", "maj 6 / 7 -5"),
            ([0, 4, 8, 9, 11], "Major Sixth / Seventh Sharp Fifth", "maj 6 / 7 +5"),
            ([0, 4, 7, 8, 11], "Major Flat Sixth / Seventh", "maj -6 / 7"),
            ([0, 4, 6, 8, 11], "Major Flat Sixth / Seventh Flat Fifth", "maj -6 / 7 -5"),
            ([0, 3, 7, 9, 10], "Minor Sixth / Seventh", "min 6 / 7"),
            ([0, 3, 6, 9, 10], "Minor Sixth / Seventh Flat Fifth", "min 6 / 7 -5"),
            ([0, 3, 8, 9, 10], "Minor Sixth / Seventh Sharp Fifth", "min 6 / 7 +5"),
            ([0, 3, 7, 8, 10], "Minor Flat Sixth / Seventh", "min -6 / 7"),
            ([0, 3, 6, 8, 10], "Minor Flat Sixth / Seventh Flat Fifth", "min -6 / 7 -5"),
            ([0, 3, 7, 9, 11], "Major/Minor Sixth / Seventh", "maj/min 6 / 7"),
            ([0, 3, 6, 9, 11], "Major/Minor Sixth / Seventh Flat Fifth", "maj/min 6 / 7 -5"),
            ([0, 3, 8, 9, 11], "Major/Minor Sixth / Seventh Sharp Fifth", "maj/min 6 / 7 +5"),
            ([0, 3, 7, 8, 11], "Major/Minor Flat Sixth / Seventh", "maj/min -6 / 7"),
            ([0, 3, 6, 8, 11], "Major/Minor Flat Sixth / Seventh Flat Fifth", "maj/min -6 / 7 -5"),
            ([0, 3, 6, 8, 9], "Diminish 7th Add Flat 6th", "dim7 add -6"),
        ]
        # Extended spelling (11→17, 9→14, …): lookup key is mod-12.
        extended_expected = [
            ([0, 3, 5], [0, 3, 17], "Minor Add 11th No 5th", "min add11 no5"),
            ([0, 3, 5, 10], [0, 3, 10, 17], "Minor 11th No 9th No 5th", "m11 no9 no5"),
            ([0, 2, 5, 7], [0, 2, 7, 17], "Suspend 2nd Add 11th", "sus2 add11"),
            ([0, 2, 6, 10], [0, 6, 10, 14], "9th Flat 5th No 3rd", "9-5 no 3"),
            ([0, 2, 7, 11], [0, 7, 11, 14], "Major 9th No 3rd", "maj9 no 3"),
            ([0, 2, 7, 10], [0, 7, 10, 14], "9th No 3rd", "9 no 3"),
            ([0, 2, 5, 7, 10], [0, 7, 10, 14, 17], "11th No 3rd", "11 no 3"),
            ([0, 2, 5, 7, 11], [0, 7, 11, 14, 17], "Major / Minor 11th No 3rd", "maj / min11 no 3"),
            ([0, 2, 5, 7, 9, 10], [0, 7, 10, 14, 17, 21], "13th No 3rd", "13 no 3"),
            ([0, 2, 5, 7, 9, 11], [0, 7, 11, 14, 17, 21], "Major / Minor 13th No 3rd", "maj / min13 no 3"),
        ]
        for posn, name, abbr in expected:
            chord = WestTemp.get_nseqby_seqpos(posn, NSEQ_CHORD)
            self.assertIsNotNone(chord, msg=f"missing chord for {posn}")
            self.assertEqual(chord.nseq_name, name)
            self.assertEqual(chord.nseq_abbrev, abbr)
        for lookup, stored, name, abbr in extended_expected:
            chord = WestTemp.get_nseqby_seqpos(lookup, NSEQ_CHORD)
            self.assertIsNotNone(chord, msg=f"missing chord for {lookup}")
            self.assertEqual(chord.nseq_name, name)
            self.assertEqual(chord.nseq_abbrev, abbr)
            self.assertEqual(list(chord.nseq_posn), stored)

    def test_populate_scale_chords_defaults_by_scale(self):
        major = self.populate_scale_chords("Major", "C")
        self.assertEqual(
            [row.chord_type for row in major.rows], self.HEPTATONIC_SONORITIES
        )
        self.assertEqual(len(major.full_notes), 7)
        self.assertEqual(len(major.table_title), 7)

        diminished = self.populate_scale_chords("Diminished", "C")
        self.assertEqual(
            [row.chord_type for row in diminished.rows], self.DIMINISHED_SONORITIES
        )
        self.assertEqual(len(diminished.full_notes), 8)
        self.assertEqual(len(diminished.table_title), 8)

    def test_chordgentable_variable_columns_and_td_factory(self):
        diminished = self.populate_scale_chords("Diminished", "C")
        html = self.chordgentable([diminished])
        self.assertIn("<th>Sonorities</th>", html)
        for roman in ("I", "II", "III", "IV", "V", "VI", "VII", "VIII"):
            self.assertIn(f"<th>{roman}</th>", html)
        self.assertIn("<td>1\u20135 (Interval II)</td>", html)
        self.assertIn("<td>1\u20133\u20135\u20137 (Four Notes IV)</td>", html)
        self.assertIn("<td>1\u20136 (Interval III)</td>", html)
        self.assertNotIn("<td>1\u20132\u20137 (Triad Reserve)</td>", html)
        self.assertNotIn(
            "<td>1\u20133\u20134\u20137 (Four Notes Reserve)</td>", html
        )
        self.assertNotIn("<td>Interval II</td>", html)
        self.assertNotIn("<td>Four Notes IV</td>", html)

        calls: list[int] = []

        def td_factory(cell, col_index, scale):
            calls.append(col_index)
            return f'<td data-col="{col_index}">x</td>'

        custom = self.chordgentable(
            [diminished], td_factory=td_factory, include_h2=False
        )
        self.assertIn('data-col="7"', custom)
        self.assertEqual(len(calls), len(self.DIMINISHED_SONORITIES) * 8)
        self.assertNotIn("<h2>", custom)

    def test_chordgentable_mode_nav_chrome_columns(self):
        major = self.populate_scale_chords("Major", "C")
        off = self.chordgentable([major], include_h2=False)
        self.assertIn("<thead>", off)
        self.assertNotIn("mode-nav-col", off)
        self.assertNotIn("data-mode-dir", off)

        html = self.chordgentable([major], include_h2=False, mode_nav=True)
        rowspan = 1 + len(major.rows)
        self.assertNotIn("<thead>", html)
        self.assertIn("<tbody>", html)
        self.assertIn('class="mode-nav-col mode-nav-prev"', html)
        self.assertIn('class="mode-nav-col mode-nav-next"', html)
        self.assertIn(f'rowspan="{rowspan}"', html)
        self.assertIn('data-mode-dir="-1"', html)
        self.assertIn('data-mode-dir="1"', html)
        self.assertIn("◀", html)
        self.assertIn("▶", html)
        self.assertNotIn("chordy mode-nav", html)
        self.assertNotIn('class="mode-nav-col mode-nav-prev chordy"', html)
        # Body sonority rows must not repeat chrome cells.
        self.assertEqual(html.count("mode-nav-prev"), 1)
        self.assertEqual(html.count("mode-nav-next"), 1)
        # Header + body rows share one tbody: 1 header + len(rows) data.
        self.assertEqual(html.count("<tr>"), 1 + len(major.rows))


class TestResolveModeStep(unittest.TestCase):
    def test_mode_step_major_next_is_dorian(self):
        result = resolve_mode_step("Major", +1)
        assert result is not None
        neighbour, wrapped = result
        assert neighbour == "Dorian"
        assert wrapped is False

    def test_mode_step_ionian_prev_wraps_to_locrian(self):
        result = resolve_mode_step("Ionian", -1)
        assert result is not None
        neighbour, wrapped = result
        assert neighbour == "Locrian"
        assert wrapped is True

    def test_mode_step_locrian_next_wraps_to_ionian(self):
        result = resolve_mode_step("Locrian", +1)
        assert result is not None
        neighbour, wrapped = result
        assert neighbour == "Ionian"
        assert wrapped is True

    def test_mode_step_diminished_explicit_index_wrap(self):
        from musictheory.scales import DIMINISHEDMODES as D

        # Repeated names: first-index default can't see the wrap from odd slots.
        assert resolve_mode_step(D[0], -1) == (D[7], True)
        assert resolve_mode_step(D[7], +1) == (D[0], False)  # first index = 1
        assert resolve_mode_step(D[7], +1, current_index=7) == (D[0], True)
        assert resolve_mode_step(D[0], +1, current_index=6) == (D[7], False)
        assert resolve_mode_step(D[0], -1, current_index=0) == (D[7], True)
        # Stale index (name mismatch) falls back to first index.
        assert resolve_mode_step(D[0], -1, current_index=1) == (D[7], True)

    def test_mode_step_unknown_returns_none(self):
        assert resolve_mode_step("Not A Scale", +1) is None


if __name__ == "__main__":
    unittest.main()
