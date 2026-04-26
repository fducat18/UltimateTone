"""
exporter.py — Génération du fichier Word (.docx) à partir de la partition transposée.

Accords affichés en gras au-dessus des paroles correspondantes.
Police monospace pour conserver l'alignement spatial.
"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


FONT_NAME = "Courier New"
FONT_SIZE_NORMAL = 11
FONT_SIZE_TITLE = 14
CHORD_COLOR = RGBColor(0x1A, 0x5F, 0xB4)  # bleu guitar-hero


def _set_font(run, size: int, bold: bool = False, color: RGBColor | None = None):
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color


def export_docx(
    parsed: dict,
    semitones: int,
    song_name: str,
    artist_name: str,
    output_path: str,
) -> None:
    """
    Génère un fichier .docx.

    parsed : dict retourné par parser.parse_partition() après transposition
    semitones : nombre de demi-tons (pour affichage informatif)
    """
    from transposer import transpose_line, is_chord_line

    doc = Document()

    # Marges réduites pour maximiser l'espace
    for section in doc.sections:
        section.top_margin = Pt(50)
        section.bottom_margin = Pt(50)
        section.left_margin = Pt(60)
        section.right_margin = Pt(60)

    # En-tête : titre
    title_para = doc.add_paragraph()
    title_run = title_para.add_run(f"{song_name}")
    _set_font(title_run, FONT_SIZE_TITLE, bold=True)
    if artist_name:
        title_para.add_run(f"  —  {artist_name}").font.size = Pt(FONT_SIZE_TITLE - 1)

    # Infos transposition + capo
    info_parts = []
    if semitones != 0:
        direction = f"+{semitones}" if semitones > 0 else str(semitones)
        info_parts.append(f"Transposition : {direction} demi-ton(s)")
    if parsed.get("capo"):
        info_parts.append(parsed["capo"])

    if info_parts:
        info_para = doc.add_paragraph()
        info_run = info_para.add_run("  |  ".join(info_parts))
        _set_font(info_run, 9)
        info_run.font.italic = True
        info_run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    doc.add_paragraph()  # espace après le titre

    # Corps : lignes de la partition
    for item in parsed["lines"]:
        para = doc.add_paragraph()
        # Supprimer l'espacement entre paragraphes pour garder lignes serrées
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(0)

        if item["type"] == "empty":
            para.paragraph_format.space_after = Pt(4)
            continue

        text = item["text"]
        run = para.add_run(text)

        if item["type"] == "chord":
            _set_font(run, FONT_SIZE_NORMAL, bold=True, color=CHORD_COLOR)
        else:
            _set_font(run, FONT_SIZE_NORMAL)

    doc.save(output_path)
