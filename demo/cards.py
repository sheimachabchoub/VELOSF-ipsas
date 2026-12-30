"""Cartes de titre et cartes d'information (HTML local → PNG → MP4)."""
from __future__ import annotations

import html
from pathlib import Path

from playwright.sync_api import sync_playwright

from common import BLEU_ACTION, BLEU_NUIT, ENCODAGE, HAUTEUR, IPS, LARGEUR, ORANGE, OUT, ffmpeg

POLICE = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap">"""

GABARIT = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">{police}<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {l}px; height: {h}px; }}
body {{ background: {nuit}; color: #fff; font-family: Inter, 'Segoe UI', sans-serif; display: flex;
       flex-direction: column; justify-content: center; padding: 0 160px; position: relative; overflow: hidden; }}
.marque {{ position: absolute; top: 70px; left: 160px; font-weight: 800; font-size: 34px; letter-spacing: .5px; }}
.marque span {{ color: {orange}; }}
.roue {{ position: absolute; right: -180px; bottom: -180px; width: 640px; height: 640px; border-radius: 50%;
        border: 46px solid rgba(255,255,255,.05); }}
.roue.b {{ right: 260px; bottom: -260px; width: 420px; height: 420px; border-width: 30px; }}
.id {{ color: {orange}; font-weight: 700; font-size: 44px; letter-spacing: 2px; margin-bottom: 22px; }}
h1 {{ font-size: 92px; font-weight: 800; line-height: 1.05; }}
.sous {{ margin-top: 30px; font-size: 36px; color: rgba(255,255,255,.82); font-weight: 500; line-height: 1.4; }}
.trait {{ width: 120px; height: 8px; background: {orange}; border-radius: 4px; margin: 34px 0 0; }}
.pied {{ position: absolute; bottom: 64px; left: 160px; font-size: 24px; color: rgba(255,255,255,.6); }}
{extra}
</style></head><body>
<div class="marque">Vélo<span>SF</span></div><div class="roue"></div><div class="roue b"></div>
{corps}
</body></html>"""


def page_html(corps: str, extra_css: str = "") -> str:
    return GABARIT.format(police=POLICE, l=LARGEUR, h=HAUTEUR, nuit=BLEU_NUIT, orange=ORANGE,
                          corps=corps, extra=extra_css)


def titre(identifiant: str, texte: str, sous: str = "", pied: str = "") -> str:
    e = html.escape
    return page_html(
        (f'<div class="id">{e(identifiant)}</div>' if identifiant else "")
        + f"<h1>{e(texte)}</h1>"
        + (f'<div class="sous">{sous}</div>' if sous else "")
        + '<div class="trait"></div>'
        + (f'<div class="pied">{e(pied)}</div>' if pied else ""))


def rendre(contenu_html: str, nom: str, secondes: float, fondu: bool = True,
           entree: bool | None = None, sortie: bool | None = None) -> Path:
    """Rend le HTML en PNG 1920×1080 puis en MP4 de `secondes` secondes (fondu d'entrée et de sortie)."""
    OUT.mkdir(exist_ok=True)
    fichier_html = OUT / f"{nom}.html"
    fichier_html.write_text(contenu_html, encoding="utf-8")
    png = OUT / f"{nom}.png"
    with sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True)
        page = nav.new_page(viewport={"width": LARGEUR, "height": HAUTEUR})
        page.goto(fichier_html.as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.screenshot(path=str(png))
        nav.close()
    entree = fondu if entree is None else entree
    sortie = fondu if sortie is None else sortie
    filtre = f"fps={IPS},format=yuv420p"
    if sortie:
        filtre = f"fade=t=out:st={secondes - 0.4:.2f}:d=0.4:color=0x123B5D," + filtre
    if entree:
        filtre = "fade=t=in:st=0:d=0.4:color=0x123B5D," + filtre
    return ffmpeg("-loop", "1", "-framerate", str(IPS), "-t", f"{secondes:.2f}", "-i", str(png),
                  "-vf", filtre, *ENCODAGE, sortie=OUT / f"{nom}.mp4")


def carte_titre(nom: str, identifiant: str, texte: str, sous: str = "", secondes: float = 2.6) -> Path:
    return rendre(titre(identifiant, texte, sous), nom, secondes)


if __name__ == "__main__":
    print(carte_titre("essai_carte", "VS-05", "S'authentifier", "Connexion selon le rôle"))
