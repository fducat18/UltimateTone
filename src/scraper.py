"""
scraper.py — Récupération et extraction du texte de partition depuis Ultimate Guitar.

Ultimate Guitar stocke les données de partition dans un objet JSON embarqué dans la page HTML.
"""

import json
import re
import ssl
import certifi
import truststore
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
}

# Ultimate Guitar embarque les données dans window.UGAPP.store.page
JS_DATA_PATTERN = re.compile(r"window\.UGAPP\.store\.page\s*=\s*(\{.*?\});", re.DOTALL)


def _make_session() -> requests.Session:
    """Crée une session requests utilisant les certificats système macOS."""
    ctx = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    adapter = requests.adapters.HTTPAdapter()
    # Monkey-patch : injecter le contexte SSL système
    import urllib3
    urllib3.util.ssl_.DEFAULT_CIPHERS = None
    session = requests.Session()
    session.verify = certifi.where()
    try:
        truststore.inject_into_ssl()
    except Exception:
        pass  # pas critique si l'injection échoue
    return session


def fetch_page(url: str) -> str:
    """Télécharge la page HTML depuis l'URL donnée."""
    session = _make_session()
    try:
        response = session.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        return response.text
    except requests.exceptions.SSLError as e:
        raise RuntimeError(f"Erreur SSL : {e}") from e
    except requests.exceptions.HTTPError as e:
        raise RuntimeError(f"Erreur HTTP lors du téléchargement : {e}") from e
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Impossible de se connecter. Vérifiez votre connexion internet.")
    except requests.exceptions.Timeout:
        raise RuntimeError("La connexion a expiré. Réessayez.")


def extract_tab_content(html: str) -> dict:
    """
    Extrait le contenu de la partition depuis le JSON embarqué dans la page.
    Retourne un dict avec au moins 'content' (texte de la partition) et 'song_name'.
    """
    from html import unescape
    soup = BeautifulSoup(html, "lxml")

    # Méthode 1 : data-content (structure actuelle UG — JSON encodé en HTML)
    tag = soup.find(attrs={"data-content": True})
    if tag:
        try:
            data = json.loads(unescape(tag["data-content"]))
            page_data = data.get("store", {}).get("page", {}).get("data", {})
            tab_view = page_data.get("tab_view", {})
            wiki_tab = tab_view.get("wiki_tab", {}) or {}
            content = wiki_tab.get("content", "")
            tab_info = page_data.get("tab", {})
            song_name = tab_info.get("song_name", "partition")
            artist_name = tab_info.get("artist_name", "")
            if content:
                return {
                    "content": content,
                    "song_name": song_name,
                    "artist_name": artist_name,
                }
        except (json.JSONDecodeError, KeyError):
            pass

    # Méthode 2 : window.UGAPP (ancienne structure UG)
    for script in soup.find_all("script"):
        if script.string and "window.UGAPP" in script.string:
            match = JS_DATA_PATTERN.search(script.string)
            if match:
                try:
                    data = json.loads(match.group(1))
                    tab_view = data.get("data", {}).get("tab_view", {})
                    wiki_tab = tab_view.get("wiki_tab", {})
                    content = wiki_tab.get("content", "")
                    tab_info = data.get("data", {}).get("tab", {})
                    song_name = tab_info.get("song_name", "partition")
                    artist_name = tab_info.get("artist_name", "")
                    if content:
                        return {
                            "content": content,
                            "song_name": song_name,
                            "artist_name": artist_name,
                        }
                except json.JSONDecodeError:
                    pass

    # Méthode 3 : balise <pre> (très ancienne structure UG)
    pre = soup.find("pre", class_=re.compile(r"js-tab-content|tab-content|tab"))
    if pre:
        return {
            "content": pre.get_text(),
            "song_name": "partition",
            "artist_name": "",
        }

    raise RuntimeError(
        "Impossible d'extraire la partition. "
        "Vérifiez que l'URL pointe vers une tablature Ultimate Guitar valide "
        "avec des paroles et des accords (type 'Chords')."
    )


def clean_content(content: str) -> str:
    """Nettoie le contenu brut : supprime les balises [tab]/[ch] et autres marqueurs UG."""
    content = re.sub(r"\[/?tab\]", "", content)
    content = re.sub(r"\[/?ch\]", "", content)
    content = re.sub(r"\r\n", "\n", content)
    content = re.sub(r"\r", "\n", content)
    return content.strip()


def get_partition(url: str) -> dict:
    """
    Fonction principale : prend une URL, retourne un dict:
    {
        'content': str,       # texte brut nettoyé de la partition
        'song_name': str,
        'artist_name': str,
    }
    """
    html = fetch_page(url)
    extracted = extract_tab_content(html)
    extracted["content"] = clean_content(extracted["content"])
    return extracted
