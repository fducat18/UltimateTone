# UltimateTone 🎸

Transposeur de partitions Ultimate Guitar en ligne de commande.

## Fonctionnalités
- Télécharge une partition Ultimate Guitar (type "Chords & Lyrics")
- Détecte et transpose tous les accords (notation américaine)
- Gère accords mineurs, 7ème, sus4, add9, slash-chords (D/F#), etc.
- Notation de sortie : dièses (#) uniquement
- Affiche l'indication Capo si présente
- Exporte en fichier Word (.docx) avec accords en bleu

## Prérequis
- Python 3.12+
- Connexion internet

## Installation

```bash
git clone ...
cd UltimateTone
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
cd src
python main.py
```

Le logiciel vous demande :
1. L'URL de la partition Ultimate Guitar
2. Le nombre de demi-tons (+2 pour monter, -3 pour descendre, 0 pour aucune transposition)
3. Le chemin de sauvegarde du fichier .docx

## Tests

```bash
python -m pytest tests/ -v
```

## Exemple d'utilisation

Exemple avec la partition **"Yours" de Dynazty** :
👉 https://tabs.ultimate-guitar.com/tab/dynazty/yours-chords-4947793

### Session interactive

```
🔗 Collez l'URL Ultimate Guitar : https://tabs.ultimate-guitar.com/tab/dynazty/yours-chords-4947793

⏳ Téléchargement de la partition...
✅ Partition trouvée : Yours — Dynazty
🎸 18 ligne(s) d'accords détectée(s).

🎵 Transposition en demi-tons :
   Exemples : +2 (monter d'un ton), -3 (baisser d'1 ton et demi), 0 (aucune)
   Entrez le nombre de demi-tons : -2

🔁 Transposition de -2 demi-ton(s) appliquée.

💾 Chemin de sauvegarde [~/Desktop/Yours_transposed.docx] :
✅ Fichier sauvegardé : /Users/vous/Desktop/Yours_transposed.docx

🎶 Bonne musique !
```

### Extrait de la partition transposée (-2 demi-tons)

```
[Verse 1]
         D#m                    ← Fm transposé -2
I could hear her breath
Through dreams and depth
    C#                          ← Eb transposé -2
My heart froze as she rose
            D#m
Through my inner noise
```

## ⚠️ Avertissement légal
Cet outil est destiné à un **usage personnel uniquement**.
Les partitions restent la propriété de leurs auteurs.
Respectez les conditions d'utilisation d'Ultimate Guitar.
