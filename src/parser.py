"""
parser.py — Extraction et structure de la partition (paroles + accords + capo).

Filtre les blocs TAB ASCII et identifie les lignes d'accords vs paroles.
"""

import re
from transposer import is_chord_line

# Regex pour détecter une ligne TAB ASCII (cordes de guitare)
TAB_LINE_PATTERN = re.compile(r"^[eEBGDAd]\|")

# Regex pour extraire l'info capo
CAPO_PATTERN = re.compile(r"capo[:\s]*(\d+)", re.IGNORECASE)


def is_tab_line(line: str) -> bool:
    """Retourne True si la ligne est une ligne de tablature ASCII."""
    return bool(TAB_LINE_PATTERN.match(line.strip()))


def extract_capo(text: str) -> str | None:
    """Extrait l'information de capo depuis le texte brut (ex: 'Capo 2')."""
    match = CAPO_PATTERN.search(text)
    if match:
        return f"Capo {match.group(1)}"
    return None


def parse_partition(raw_text: str) -> dict:
    """
    Analyse le texte brut d'une partition et retourne:
    - capo : str ou None
    - lines : liste de dicts {type: 'chord'|'lyric'|'empty', text: str}
    """
    capo = extract_capo(raw_text)
    lines = raw_text.splitlines()

    parsed_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]

        # Ignorer les lignes TAB ASCII
        if is_tab_line(line):
            i += 1
            # Ignorer tout le bloc TAB consécutif
            while i < len(lines) and is_tab_line(lines[i]):
                i += 1
            continue

        stripped = line.strip()

        if not stripped:
            parsed_lines.append({"type": "empty", "text": ""})
        elif is_chord_line(stripped):
            parsed_lines.append({"type": "chord", "text": line})
        else:
            parsed_lines.append({"type": "lyric", "text": line})

        i += 1

    # Supprimer les lignes vides en début et fin
    while parsed_lines and parsed_lines[0]["type"] == "empty":
        parsed_lines.pop(0)
    while parsed_lines and parsed_lines[-1]["type"] == "empty":
        parsed_lines.pop()

    return {"capo": capo, "lines": parsed_lines}
