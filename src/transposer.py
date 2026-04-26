"""
transposer.py — Moteur de transposition des accords.

Gère les accords en notation américaine (A-G), suffixes (m, maj7, sus4, etc.),
dièses/bémols, et slash-chords (D/F#).
Notation de sortie : toujours des dièses (#).
"""

import re

# Gamme chromatique (12 demi-tons) en dièses — notation de sortie
CHROMATIC_SCALE = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]

# Équivalences bémols → dièses (enharmonie)
FLAT_TO_SHARP = {
    "Bb": "A#",
    "Db": "C#",
    "Eb": "D#",
    "Fb": "E",
    "Gb": "F#",
    "Ab": "G#",
    "Cb": "B",
}

# Regex pour détecter une note racine (ex: A, Bb, C#, F)
ROOT_PATTERN = re.compile(r"^([A-G][#b]?)")


def normalize_root(root: str) -> str:
    """Convertit une note racine en équivalent dièse."""
    if root in FLAT_TO_SHARP:
        return FLAT_TO_SHARP[root]
    return root


def transpose_root(root: str, semitones: int) -> str:
    """Transpose une note racine de N demi-tons (positif = haut, négatif = bas)."""
    normalized = normalize_root(root)
    if normalized not in CHROMATIC_SCALE:
        return root  # note non reconnue — on la laisse intacte
    idx = CHROMATIC_SCALE.index(normalized)
    new_idx = (idx + semitones) % 12
    return CHROMATIC_SCALE[new_idx]


# Regex pour identifier un token accord complet dans une ligne d'accords.
# Capture : note racine + suffixe optionnel + note de basse optionnelle (slash-chord)
# Exemples reconnus : A, Am, A7, Amaj7, A#m, Bb, D/F#, Gsus4, Cadd9, Am7b5
CHORD_TOKEN_PATTERN = re.compile(
    r"\b([A-G][#b]?)"          # note racine
    r"((?:maj|min|m|M|aug|dim|sus|add|\d|/[A-G][#b]?)*)"  # suffixe
    r"(/[A-G][#b]?)?"          # note de basse (slash-chord)
    r"\b"
)


def transpose_chord(chord: str, semitones: int) -> str:
    """Transpose un accord complet (racine + suffixe + basse optionnelle)."""
    match = re.match(
        r"^([A-G][#b]?)(.*?)(/[A-G][#b]?)?$", chord
    )
    if not match:
        return chord

    root, suffix, bass = match.group(1), match.group(2), match.group(3)
    new_root = transpose_root(root, semitones)
    result = new_root + (suffix or "")

    if bass:
        bass_note = bass[1:]  # enlève le '/'
        new_bass = transpose_root(bass_note, semitones)
        result += "/" + new_bass

    return result


def is_chord_line(line: str) -> bool:
    """
    Détermine si une ligne est une ligne d'accords (et non des paroles).
    Heuristique : la majorité des tokens non-espace sont des accords valides.
    """
    tokens = line.split()
    if not tokens:
        return False
    chord_count = sum(1 for t in tokens if ROOT_PATTERN.match(t))
    return chord_count > 0 and chord_count / len(tokens) >= 0.6


def transpose_line(line: str, semitones: int) -> str:
    """Transpose tous les accords d'une ligne d'accords en conservant l'espacement."""
    def replace_chord(match):
        token = match.group(0)
        # Vérifie que c'est bien un accord et non un mot ordinaire
        if not ROOT_PATTERN.match(token):
            return token
        return transpose_chord(token, semitones)

    return CHORD_TOKEN_PATTERN.sub(replace_chord, line)
