"""Scène 0 · Intro (≈ 10 s)."""
import html

from cards import page_html, rendre

STORIES = [("VS-05", "S'authentifier", 5), ("VS-01", "Gérer une station", 5), ("VS-02", "Gérer un vélo", 5),
           ("VS-03", "Gérer un fournisseur", 3), ("VS-04", "Gérer un technicien", 3), ("VS-06", "Mon profil", 3)]

CSS = """
.grille { display: grid; grid-template-columns: repeat(3, 510px); gap: 18px; margin-top: 54px; }
.us { white-space: nowrap; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.14); border-radius: 16px;
      padding: 18px 22px; display: flex; align-items: center; gap: 16px; font-size: 26px; font-weight: 600; }
.us b { color: #F2A65A; font-weight: 700; min-width: 92px; }
.us span { margin-left: auto; white-space: nowrap; font-size: 20px; color: rgba(255,255,255,.65); font-weight: 500; }
"""


def fabriquer(nom):
    cases = "".join(f'<div class="us"><b>{i}</b>{html.escape(t)}<span>{p} pts</span></div>' for i, t, p in STORIES)
    corps = ('<h1>VéloSF — Démo Sprint 1</h1>'
             '<div class="sous">CycloSfaxcity · 6 user stories, 24 points</div>'
             f'<div class="grille">{cases}</div>')
    return [rendre(page_html(corps, CSS), f"{nom}_intro", 10.0)]
