"""
test_parser.py — Tests unitaires du parser de partition.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest
from parser import is_tab_line, extract_capo, parse_partition


class TestIsTabLine:
    def test_detects_e_string(self):
        assert is_tab_line("e|---0---2---3---|") is True

    def test_detects_b_string(self):
        assert is_tab_line("B|---1---3---5---|") is True

    def test_detects_g_string(self):
        assert is_tab_line("G|---0---0---0---|") is True

    def test_normal_lyric(self):
        assert is_tab_line("Je t'aime encore") is False

    def test_chord_line(self):
        assert is_tab_line("Am  G  F") is False


class TestExtractCapo:
    def test_capo_found(self):
        assert extract_capo("Capo 2\nSome lyrics") == "Capo 2"

    def test_capo_colon(self):
        assert extract_capo("Capo: 3") == "Capo 3"

    def test_no_capo(self):
        assert extract_capo("Am  G\nJe t'aime") is None

    def test_capo_lowercase(self):
        assert extract_capo("capo 5") == "Capo 5"


class TestParsePartition:
    SAMPLE = """Capo 2

Am      G       C       F
Je t'aime encore ce soir
Am      G       F
Dans mes bras tu vas dormir

e|---0---2---3---|
B|---1---3---5---|
G|---0---0---0---|

Am      G
Une autre ligne d'accords
"""

    def test_capo_extracted(self):
        result = parse_partition(self.SAMPLE)
        assert result["capo"] == "Capo 2"

    def test_tab_lines_filtered(self):
        result = parse_partition(self.SAMPLE)
        texts = [l["text"] for l in result["lines"]]
        assert not any("e|" in t or "B|" in t or "G|" in t for t in texts)

    def test_chord_lines_detected(self):
        result = parse_partition(self.SAMPLE)
        chord_lines = [l for l in result["lines"] if l["type"] == "chord"]
        assert len(chord_lines) >= 3

    def test_lyric_lines_detected(self):
        result = parse_partition(self.SAMPLE)
        lyric_lines = [l for l in result["lines"] if l["type"] == "lyric"]
        assert len(lyric_lines) >= 2

    def test_no_empty_at_start_or_end(self):
        result = parse_partition(self.SAMPLE)
        assert result["lines"][0]["type"] != "empty"
        assert result["lines"][-1]["type"] != "empty"
