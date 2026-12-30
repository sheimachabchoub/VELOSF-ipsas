"""Scène 8 · Tests automatisés et anomalies (≈ 30 s).

Lance réellement `php bin/phpunit` (base de test, transactions annulées par DAMA) et affiche sa
sortie dans une carte façon terminal, puis les 4 anomalies de ANOMALIES.md.
"""
import html
import re

from cards import page_html, rendre
from common import PROJET, console

CARTE = ("Qualité", "Tests et anomalies", "PHPUnit · 4 anomalies trouvées et corrigées")

CSS_TERMINAL = """
body { padding: 0 140px; }
.fenetre { background: #0E1E2C; border-radius: 18px; box-shadow: 0 24px 60px rgba(0,0,0,.35); overflow: hidden;
           border: 1px solid rgba(255,255,255,.08); margin-top: 40px; }
.barre { background: #1B2F42; padding: 14px 20px; display: flex; gap: 10px; align-items: center; }
.barre i { width: 14px; height: 14px; border-radius: 50%; display: inline-block; }
.barre em { margin-left: 16px; font-style: normal; color: rgba(255,255,255,.55); font-size: 18px; }
pre { font-family: 'JetBrains Mono', Consolas, monospace; font-size: 25px; line-height: 1.5; color: #D6E2EE;
      padding: 28px 34px 34px; white-space: pre-wrap; min-height: 560px; }
.invite { color: #F2A65A; } .ok { background: #2E9E6B; color: #fff; padding: 2px 10px; border-radius: 4px; }
.vert { color: #6FD3A3; } .gris { color: #7F95A9; }
.titre-t { font-size: 44px; font-weight: 800; }
"""

CSS_ANOMALIES = """
body { padding: 0 140px; }
.titre-t { font-size: 52px; font-weight: 800; margin-bottom: 34px; }
.titre-t span { color: #F2A65A; }
.ligne { display: grid; grid-template-columns: 110px 330px 1fr; gap: 24px; align-items: start;
         background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12); border-radius: 14px;
         padding: 20px 26px; margin-bottom: 14px; font-size: 23px; line-height: 1.4; }
.ligne b { color: #F2A65A; font-size: 26px; }
.ligne .ecran { font-weight: 600; }
.ligne .corr { color: rgba(255,255,255,.85); }
.ligne .corr em { display: block; font-style: normal; color: #6FD3A3; font-size: 19px; margin-top: 6px; }
.badge { display: inline-block; background: #2E9E6B; color: #fff; border-radius: 999px; padding: 3px 14px;
         font-size: 17px; font-weight: 700; margin-left: 10px; vertical-align: middle; }
"""

RESUMES = {  # description courte affichée ; le détail est dans ANOMALIES.md
    "A-01": "Déconnecté après un e-mail refusé dans « Mon profil »",
    "A-02": "La CSP bloquait tout le JavaScript (confirmation de suppression)",
    "A-03": "Un technicien désactivé restait connecté",
    "A-04": "Erreur 500 en supprimant un vélo lié à une acquisition",
}


def terminal(commande, sortie, titre):
    corps = (f'<div class="titre-t">{html.escape(titre)}</div><div class="fenetre"><div class="barre">'
             '<i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i><i style="background:#28C840"></i>'
             '<em>veloSF — terminal</em></div>'
             f'<pre><span class="invite">veloSF&gt;</span> {html.escape(commande)}\n{sortie}</pre></div>')
    return page_html(corps, CSS_TERMINAL)


def colorer(texte):
    lignes = []
    for l in html.escape(texte).splitlines():
        if l.startswith("OK ("):
            l = f'<span class="ok">{l}</span>'
        elif re.match(r"^\.+", l):
            l = re.sub(r"^(\.+)", r'<span class="vert">\1</span>', l)
        elif l.startswith(("Runtime", "Configuration", "PHPUnit", "Time")):
            l = f'<span class="gris">{l}</span>'
        lignes.append(l)
    return "\n".join(lignes)


def anomalies():
    lignes = []
    for l in (PROJET / "ANOMALIES.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(A-\d+)\s*\|\s*([^|]+)\|[^|]*\|\s*([^|]+)\|", l)
        if m:
            test = re.search(r"Test : `([^`]+)`", m.group(3))
            lignes.append((m.group(1), m.group(2).strip(), test.group(1) if test else ""))
    cartes = "".join(
        f'<div class="ligne"><b>{i}</b><div class="ecran">{html.escape(e)}</div>'
        f'<div class="corr">{html.escape(RESUMES.get(i, ""))}<span class="badge">corrigée</span>'
        f'<em>test : {html.escape(t)}</em></div></div>' for i, e, t in lignes)
    corps = f'<div class="titre-t">ANOMALIES.md · <span>{len(lignes)} anomalies corrigées</span></div>{cartes}'
    return page_html(corps, CSS_ANOMALIES), len(lignes)


def fabriquer(nom):
    print("  · php bin/phpunit (≈ 1 min)…")
    r = console("php", "bin/phpunit", "--colors=never", verifier=False)
    sortie = r.stdout.strip()
    if r.returncode != 0 or "OK (" not in sortie:
        raise RuntimeError("Les tests ne sont pas tous verts : la carte ne serait pas fidèle.\n" + sortie[-2000:])
    # On retire la ligne Configuration (chemin local de la machine).
    sortie = "\n".join(l for l in sortie.splitlines() if not l.startswith("Configuration"))
    resume = re.search(r"OK \((\d+) tests?, (\d+) assertions?\)", sortie)
    print(f"  · {resume.group(0)}")
    html_a, n = anomalies()
    return [
        rendre(terminal("php bin/phpunit", "", "Tests automatisés"), f"{nom}_cmd", 1.6, entree=True, sortie=False),
        rendre(terminal("php bin/phpunit", colorer(sortie),
                        f"Tests automatisés · {resume.group(1)} tests, tous verts"), f"{nom}_res", 11.0,
               entree=False, sortie=True),
        rendre(html_a, f"{nom}_anomalies", 13.0),
    ]
