"""Scène 9 · Fin (≈ 10 s)."""
import html

from cards import page_html, rendre

EQUIPE = [("Khloud Bdiri", "Scrum Master"), ("Sheima Chabchoub", "Product Owner"), ("Boshra Ben Bey", ""),
          ("Mouhib Bousnina", ""), ("Yesine Chaabouni", ""), ("Amir Jaziri", "")]

CSS = """
.equipe { display: grid; grid-template-columns: repeat(3, 440px); gap: 16px; margin-top: 56px; }
.membre { background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.14); border-radius: 16px;
          padding: 18px 22px; font-size: 27px; font-weight: 600; }
.membre small { display: block; color: #F2A65A; font-size: 19px; font-weight: 600; margin-top: 4px; }
.membre small.vide { color: rgba(255,255,255,.55); }
"""


def fabriquer(nom):
    membres = "".join(
        f'<div class="membre">{html.escape(n)}<small class="{"" if r else "vide"}">{html.escape(r or "Équipe de développement")}</small></div>'
        for n, r in EQUIPE)
    corps = ('<div class="id">VÉLOSF · CYCLOSFAXCITY</div><h1>Sprint 1 terminé</h1>'
             '<div class="sous">Prochain sprint : location et restitution</div>'
             f'<div class="equipe">{membres}</div>')
    return [rendre(page_html(corps, CSS), f"{nom}_fin", 10.0)]
