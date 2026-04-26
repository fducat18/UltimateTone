"""
main.py — Point d'entrée CLI de UltimateTone.

Usage interactif :
    python main.py
    → demande une URL Ultimate Guitar
    → demande le nombre de demi-tons (+/-)
    → génère le fichier .docx
"""

import sys
import os

# Permet d'importer les modules src/ depuis le même dossier
sys.path.insert(0, os.path.dirname(__file__))

from scraper import get_partition
from parser import parse_partition
from transposer import transpose_line
from exporter import export_docx

BANNER = """
╔══════════════════════════════════════════╗
║          🎸  UltimateTone  🎸            ║
║   Transposeur de partitions Ultimate Guitar  ║
╚══════════════════════════════════════════╝
⚠️  Usage personnel uniquement. Respectez le droit d'auteur.
"""


def ask_url() -> str:
    """Demande l'URL à l'utilisateur et valide le format de base."""
    while True:
        url = input("\n🔗 Collez l'URL Ultimate Guitar : ").strip()
        if url.startswith("http") and "ultimate-guitar.com" in url:
            return url
        print("❌ URL invalide. Elle doit commencer par http(s)://ultimate-guitar.com/...")


def ask_semitones() -> int:
    """Demande le nombre de demi-tons à transposer."""
    print("\n🎵 Transposition en demi-tons :")
    print("   Exemples : +2 (monter d'un ton), -3 (baisser d'1 ton et demi), 0 (aucune)")
    while True:
        raw = input("   Entrez le nombre de demi-tons : ").strip()
        # Accepte formats: 2, +2, -3
        try:
            value = int(raw.lstrip("+"))
            return value
        except ValueError:
            print("❌ Entrez un nombre entier (ex: 2, -1, +3).")


def ask_output_path(song_name: str) -> str:
    """Demande où sauvegarder le fichier .docx."""
    safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in song_name)
    default = os.path.join(os.path.expanduser("~"), "Desktop", f"{safe_name}_transposed.docx")
    raw = input(f"\n💾 Chemin de sauvegarde [{default}] : ").strip()
    return raw if raw else default


def transpose_partition(parsed: dict, semitones: int) -> dict:
    """Applique la transposition sur toutes les lignes d'accords du dict parsé."""
    transposed_lines = []
    for item in parsed["lines"]:
        if item["type"] == "chord" and semitones != 0:
            transposed_lines.append({
                "type": "chord",
                "text": transpose_line(item["text"], semitones),
            })
        else:
            transposed_lines.append(item)
    return {**parsed, "lines": transposed_lines}


def main():
    print(BANNER)

    # 1. URL
    url = ask_url()

    # 2. Téléchargement
    print("\n⏳ Téléchargement de la partition...")
    try:
        partition_data = get_partition(url)
    except RuntimeError as e:
        print(f"\n❌ Erreur : {e}")
        sys.exit(1)

    song_name = partition_data.get("song_name", "partition")
    artist_name = partition_data.get("artist_name", "")
    print(f"✅ Partition trouvée : {song_name}" + (f" — {artist_name}" if artist_name else ""))

    # 3. Parsing
    parsed = parse_partition(partition_data["content"])
    if parsed.get("capo"):
        print(f"🎛️  Capo détecté : {parsed['capo']}")

    chord_count = sum(1 for l in parsed["lines"] if l["type"] == "chord")
    print(f"🎸 {chord_count} ligne(s) d'accords détectée(s).")

    # 4. Nombre de demi-tons
    semitones = ask_semitones()

    # 5. Transposition
    if semitones != 0:
        transposed = transpose_partition(parsed, semitones)
        direction = f"+{semitones}" if semitones > 0 else str(semitones)
        print(f"🔁 Transposition de {direction} demi-ton(s) appliquée.")
    else:
        transposed = parsed
        print("➡️  Aucune transposition (0 demi-ton). Export tel quel.")

    # 6. Chemin de sauvegarde
    output_path = ask_output_path(song_name)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 7. Export DOCX
    try:
        export_docx(transposed, semitones, song_name, artist_name, output_path)
        print(f"\n✅ Fichier sauvegardé : {output_path}")
    except Exception as e:
        print(f"\n❌ Erreur lors de l'export : {e}")
        sys.exit(1)

    print("\n🎶 Bonne musique !\n")


if __name__ == "__main__":
    main()
