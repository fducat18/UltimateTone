"""
test_transposer.py — Tests unitaires du moteur de transposition.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from transposer import transpose_root, transpose_chord, transpose_line, is_chord_line, normalize_root


class TestNormalizeRoot:
    def test_sharp_unchanged(self):
        assert normalize_root("A#") == "A#"

    def test_flat_to_sharp(self):
        assert normalize_root("Bb") == "A#"
        assert normalize_root("Db") == "C#"
        assert normalize_root("Eb") == "D#"
        assert normalize_root("Gb") == "F#"
        assert normalize_root("Ab") == "G#"
        assert normalize_root("Cb") == "B"
        assert normalize_root("Fb") == "E"


class TestTransposeRoot:
    def test_up_one_semitone(self):
        assert transpose_root("A", 1) == "A#"
        assert transpose_root("G#", 1) == "A"

    def test_down_one_semitone(self):
        assert transpose_root("A", -1) == "G#"
        assert transpose_root("C", -1) == "B"

    def test_up_two_semitones_one_tone(self):
        # A (La) + 2 demi-tons = B (Si)
        assert transpose_root("A", 2) == "B"

    def test_down_two_semitones(self):
        # A (La) - 2 demi-tons = G (Sol)
        assert transpose_root("A", -2) == "G"

    def test_wrap_around(self):
        # G# + 1 = A (revient au début)
        assert transpose_root("G#", 1) == "A"

    def test_flat_input(self):
        # Bb = A#, +1 = B
        assert transpose_root("Bb", 1) == "B"

    def test_zero_semitones(self):
        assert transpose_root("C", 0) == "C"

    def test_full_octave(self):
        # +12 demi-tons = même note
        assert transpose_root("D", 12) == "D"


class TestTransposeChord:
    def test_major_chord(self):
        assert transpose_chord("A", -2) == "G"

    def test_minor_chord(self):
        assert transpose_chord("Am", -2) == "Gm"

    def test_seventh_chord(self):
        assert transpose_chord("G7", 2) == "A7"

    def test_major_seventh(self):
        assert transpose_chord("Cmaj7", 1) == "C#maj7"

    def test_slash_chord(self):
        result = transpose_chord("D/F#", 2)
        assert result == "E/G#"

    def test_sus_chord(self):
        assert transpose_chord("Dsus4", -2) == "Csus4"

    def test_sharp_chord(self):
        assert transpose_chord("A#m", 1) == "Bm"

    def test_flat_chord(self):
        # Bb est équivalent à A#, donc Bb + 1 = B
        assert transpose_chord("Bb", 1) == "B"


class TestIsChordLine:
    def test_chord_line(self):
        assert is_chord_line("Am  G  F  E7") is True

    def test_lyric_line(self):
        assert is_chord_line("Je t'aime encore ce soir") is False

    def test_empty_line(self):
        assert is_chord_line("") is False

    def test_mixed_mostly_chords(self):
        assert is_chord_line("Am  G  C") is True

    def test_single_chord(self):
        assert is_chord_line("Am") is True


class TestTransposeLine:
    def test_basic_line(self):
        result = transpose_line("Am  G  F  E7", -2)
        assert "Gm" in result
        assert "F" in result
        assert "D#" in result
        assert "D7" in result

    def test_preserves_spacing(self):
        line = "Am      G      C"
        result = transpose_line(line, 0)
        assert result == line

    def test_up_one_tone(self):
        result = transpose_line("A  G  C", 2)
        assert "B" in result
        assert "A" in result
        assert "D" in result
