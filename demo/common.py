"""Outils communs aux scènes de la démo VéloSF (Playwright, synchrone).

- Navigateur Chromium : rendu 1920×1080 avec un zoom de 115 % (viewport 1670×939, facteur 1,15).
- Enregistrement : screencast CDP en JPEG horodatés → MP4 30 i/s (texte net, sans le VP8 basse
  qualité de record_video).
- Curseur visible, anneau de clic, bandeau de sous-titres : nœuds DOM à styles en ligne, posés par
  un script d'initialisation (pas de <script src>, pas de <style> : compatibles avec la CSP).
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

from playwright.sync_api import Locator, Page, sync_playwright

RACINE = Path(__file__).resolve().parent          # demo/
PROJET = RACINE.parent                            # veloSF/
OUT = RACINE / "out"
BASE_URL = os.environ.get("VELOSF_URL", "http://127.0.0.1:8000")
MOT_DE_PASSE = "velosf2026"                        # mot de passe public des fixtures

ZOOM = 1.15
VIEWPORT = {"width": 1670, "height": 939}          # ×1,15 ≈ 1920×1080
LARGEUR, HAUTEUR, IPS = 1920, 1080, 30

BLEU_ACTION = "#2E7DAF"
BLEU_NUIT = "#123B5D"
ORANGE = "#F2A65A"

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FFPROBE = shutil.which("ffprobe") or "ffprobe"

# --------------------------------------------------------------------------------------------
# Script injecté à chaque chargement de page : curseur, bandeau, masquage de la barre de debug.
# L'état (texte du bandeau, position du curseur) survit aux navigations via sessionStorage.
# --------------------------------------------------------------------------------------------
SCRIPT_INIT = r"""
(() => {
  if (window.__demo) return;
  const BLEU = '%BLEU%', NUIT = '%NUIT%';
  const lire = (k, d) => { try { const v = sessionStorage.getItem('__demo_' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } };
  const ecrire = (k, v) => { try { sessionStorage.setItem('__demo_' + k, JSON.stringify(v)); } catch (e) {} };
  const css = (el, s) => { for (const [k, v] of Object.entries(s)) el.style.setProperty(k, v, 'important'); return el; };

  const demo = window.__demo = {
    pret: false,
    installer() {
      if (document.getElementById('__demo_curseur')) return;
      const racine = document.documentElement;

      // Bandeau de sous-titres
      const bandeau = css(document.createElement('div'), {
        position: 'fixed', left: '0', right: '0', bottom: '0', 'z-index': '2147483646',
        background: 'rgba(18,59,93,0.92)', color: '#fff', 'font-family': "Inter, 'Segoe UI', sans-serif",
        'font-size': '26px', 'font-weight': '500', 'line-height': '1.35', 'text-align': 'center',
        padding: '18px 48px 20px', 'pointer-events': 'none', 'letter-spacing': '0.1px',
        transition: 'opacity 250ms ease', 'box-sizing': 'border-box', 'min-height': '72px',
      });
      bandeau.id = '__demo_bandeau';
      racine.appendChild(bandeau);

      // Curseur
      const cur = css(document.createElement('div'), {
        position: 'fixed', left: '0', top: '0', width: '18px', height: '18px', 'border-radius': '50%',
        background: BLEU, border: '2px solid #fff',
        'box-shadow': '0 0 0 1.5px rgba(18,59,93,0.95), 0 2px 8px rgba(0,0,0,0.45)',
        'z-index': '2147483647', 'pointer-events': 'none', 'margin-left': '-9px', 'margin-top': '-9px', 'box-sizing': 'border-box',
        transition: 'transform 0ms', 'will-change': 'transform',
      });
      cur.id = '__demo_curseur';
      racine.appendChild(cur);

      const p = lire('pos', [window.innerWidth * 0.62, window.innerHeight * 0.55]);
      demo.pos = p;
      cur.style.setProperty('transform', `translate(${p[0]}px, ${p[1]}px)`, 'important');
      demo.sousTitre(lire('texte', ''), true);

      // Place pour le bandeau : le bas de page n'est jamais caché.
      const marge = () => { if (document.body) { document.body.style.setProperty('padding-bottom', '110px'); return true; } return false; };
      if (!marge()) document.addEventListener('DOMContentLoaded', marge);
      demo.masquerDebug();
      new MutationObserver(() => demo.masquerDebug()).observe(racine, { childList: true, subtree: true });
      demo.pret = true;
    },
    masquerDebug() {
      document.querySelectorAll('.sf-toolbar, .sf-minitoolbar, [id^="sfwdt"], [id^="sfToolbar"]').forEach(
        el => el.style.setProperty('display', 'none', 'important'));
    },
    sousTitre(texte, immediat) {
      ecrire('texte', texte);
      const b = document.getElementById('__demo_bandeau');
      if (!b) return;
      b.textContent = texte;
      b.style.setProperty('opacity', texte ? '1' : '0', 'important');
    },
    deplacer(x, y, ms) {
      const cur = document.getElementById('__demo_curseur');
      demo.pos = [x, y]; ecrire('pos', demo.pos);
      cur.style.setProperty('transition', `transform ${ms}ms cubic-bezier(.45,.05,.25,1)`, 'important');
      cur.style.setProperty('transform', `translate(${x}px, ${y}px)`, 'important');
    },
    anneau(r) {
      const a = css(document.createElement('div'), {
        position: 'fixed', left: (r.x - 5) + 'px', top: (r.y - 5) + 'px', width: (r.w + 10) + 'px',
        height: (r.h + 10) + 'px', 'border-radius': '12px', border: '3px solid ' + BLEU,
        'box-shadow': '0 0 0 6px rgba(46,125,175,0.25)', 'pointer-events': 'none',
        'z-index': '2147483645', opacity: '1', transition: 'opacity 300ms ease', 'box-sizing': 'border-box',
      });
      document.documentElement.appendChild(a);
      const cur = document.getElementById('__demo_curseur');
      const t = cur.style.getPropertyValue('transform');
      cur.style.setProperty('transition', 'transform 120ms ease', 'important');
      cur.style.setProperty('transform', t + ' scale(0.7)', 'important');
      setTimeout(() => { cur.style.setProperty('transform', t, 'important'); }, 140);
      requestAnimationFrame(() => setTimeout(() => a.style.setProperty('opacity', '0', 'important'), 60));
      setTimeout(() => a.remove(), 420);
    },
    // Fausse boîte de confirmation, affichée avec le vrai texte du confirm() de l'application
    // (une boîte native n'apparaît pas dans le screencast).
    confirmation(message) {
      const voile = css(document.createElement('div'), {
        position: 'fixed', inset: '0', background: 'rgba(16,24,40,0.35)', 'z-index': '2147483640',
        display: 'flex', 'align-items': 'flex-start', 'justify-content': 'center', 'padding-top': '90px',
      });
      voile.id = '__demo_confirm';
      const boite = css(document.createElement('div'), {
        background: '#fff', 'border-radius': '12px', 'box-shadow': '0 12px 40px rgba(0,0,0,0.28)',
        width: '460px', padding: '22px 24px 18px', 'font-family': "Inter, 'Segoe UI', sans-serif", color: '#1d2939',
      });
      const titre = css(document.createElement('div'), { 'font-size': '13px', color: '#667085', 'margin-bottom': '10px' });
      titre.textContent = location.host + ' indique';
      const texte = css(document.createElement('div'), { 'font-size': '16px', 'line-height': '1.45', 'margin-bottom': '20px' });
      texte.textContent = message;
      const ligne = css(document.createElement('div'), { display: 'flex', 'justify-content': 'flex-end', gap: '10px' });
      const bouton = (lib, plein) => {
        const b = css(document.createElement('div'), {
          padding: '8px 18px', 'border-radius': '8px', 'font-size': '15px', 'font-weight': '600',
          background: plein ? BLEU : '#fff', color: plein ? '#fff' : BLEU, border: '1px solid ' + BLEU,
        });
        b.textContent = lib; return b;
      };
      const ok = bouton('OK', true); ok.id = '__demo_confirm_ok';
      ligne.append(bouton('Annuler', false), ok);
      boite.append(titre, texte, ligne);
      voile.appendChild(boite);
      document.documentElement.appendChild(voile);
    },
    fermerConfirmation() { const v = document.getElementById('__demo_confirm'); if (v) v.remove(); },
  };

  // Installation dès que <html> existe (avant le premier rendu), pas au DOMContentLoaded :
  // en dev, les modules JS retardent cet événement et la page s'afficherait sans bandeau.
  if (document.documentElement) demo.installer();
  else new MutationObserver((m, obs) => { if (document.documentElement) { obs.disconnect(); demo.installer(); } })
         .observe(document, { childList: true });
})();
""".replace("%BLEU%", BLEU_ACTION).replace("%NUIT%", BLEU_NUIT)


# --------------------------------------------------------------------------------------------
# Outils système
# --------------------------------------------------------------------------------------------
def console(*args: str, cwd: Path = PROJET, verifier: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if verifier and r.returncode != 0:
        raise RuntimeError(f"Échec de {' '.join(args)}\n{r.stdout}\n{r.stderr}")
    return r


def recharger_fixtures() -> None:
    print("  · rechargement des fixtures…")
    console("php", "bin/console", "doctrine:fixtures:load", "-n")


class ServeurProd:
    """Second serveur, en mode prod, le temps d'une scène (port 8001).

    En dev, Symfony affiche sa page d'exception au lieu de templates/bundles/TwigBundle/Exception/
    error403.html.twig : la vraie page 403 n'existe qu'en prod. Rien n'est modifié dans le code :
    variables d'environnement du seul processus, APP_SECRET jetable, assets compilés dans public/assets
    (ignoré par Git) puis supprimés.
    """
    PORT = 8001

    def __enter__(self):
        import secrets
        global BASE_URL
        self.assets = PROJET / "public" / "assets"
        self.assets_existaient = self.assets.exists()
        env = {**os.environ, "APP_ENV": "prod", "APP_DEBUG": "0", "APP_SECRET": secrets.token_hex(16)}
        for cmd in (["cache:clear"], ["asset-map:compile"]):
            r = subprocess.run(["php", "bin/console", *cmd], cwd=PROJET, env=env, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"Échec de {cmd} en prod :\n{r.stdout}\n{r.stderr}")
        self.log = open(OUT / "serveur_prod.log", "w", encoding="utf-8")
        self.proc = subprocess.Popen(["php", "-d", "variables_order=EGPCS", "-S", f"127.0.0.1:{self.PORT}", "-t", "public"],
                                     cwd=PROJET, env=env, stdout=self.log, stderr=subprocess.STDOUT)
        self.ancienne_url, BASE_URL = BASE_URL, f"http://127.0.0.1:{self.PORT}"
        import urllib.request
        for _ in range(50):
            try:
                urllib.request.urlopen(BASE_URL + "/login", timeout=2)
                break
            except Exception:
                time.sleep(0.3)
        print(f"  · serveur prod démarré sur {BASE_URL}")
        return self

    def __exit__(self, *exc):
        global BASE_URL
        BASE_URL = self.ancienne_url
        self.proc.terminate()
        self.proc.wait(timeout=10)
        self.log.close()
        if not self.assets_existaient:
            shutil.rmtree(self.assets, ignore_errors=True)
        print("  · serveur prod arrêté, public/assets supprimé")
        return False


def ffmpeg(*args: str, sortie: Path) -> Path:
    """Lance ffmpeg vers un fichier temporaire, puis le renomme seulement en cas de succès."""
    sortie.parent.mkdir(parents=True, exist_ok=True)
    tmp = sortie.with_name(sortie.stem + ".tmp" + sortie.suffix)
    tmp.unlink(missing_ok=True)
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args, str(tmp)],
                       capture_output=True, text=True)
    if r.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"ffmpeg a échoué pour {sortie.name} :\n{r.stderr}")
    os.replace(tmp, sortie)
    return sortie


# Paramètres d'encodage identiques pour toutes les séquences (concat -c copy possible).
ENCODAGE = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-r", str(IPS), "-video_track_timescale", "15360", "-an", "-movflags", "+faststart"]
FILTRE_1080 = (f"scale={LARGEUR}:{HAUTEUR}:force_original_aspect_ratio=decrease:flags=lanczos:in_range=pc:out_range=tv,"
               f"pad={LARGEUR}:{HAUTEUR}:(ow-iw)/2:(oh-ih)/2:color=white,setsar=1,fps={IPS},format=yuv420p")


# --------------------------------------------------------------------------------------------
# Enregistreur par screencast CDP
# --------------------------------------------------------------------------------------------
class Enregistreur:
    def __init__(self, page: Page, dossier: Path):
        self.page = page
        self.dossier = dossier
        shutil.rmtree(dossier, ignore_errors=True)
        dossier.mkdir(parents=True)
        self.images: list[tuple[str, float]] = []
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Page.screencastFrame", self._image)
        self.actif = False

    def _image(self, ev: dict) -> None:
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception:
            pass
        if not self.actif:
            return
        nom = f"f{len(self.images):06d}.jpg"
        (self.dossier / nom).write_bytes(base64.b64decode(ev["data"]))
        self.images.append((nom, time.monotonic()))

    def demarrer(self) -> None:
        self.actif = True
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92,
                                               "maxWidth": LARGEUR, "maxHeight": HAUTEUR, "everyNthFrame": 1})
        self.debut = time.monotonic()

    def arreter(self) -> None:
        self.fin = time.monotonic()
        self.actif = False
        try:
            self.cdp.send("Page.stopScreencast")
        except Exception:
            pass

    def exporter(self, sortie: Path) -> Path:
        if not self.images:
            raise RuntimeError("Aucune image capturée.")
        lignes = []
        # La première image couvre aussi le tout début de l'enregistrement.
        horodatages = [self.debut] + [t for _, t in self.images[1:]] + [self.fin]
        for i, (nom, _) in enumerate(self.images):
            duree = max(horodatages[i + 1] - horodatages[i], 0.001)
            lignes.append(f"file '{nom}'\nduration {duree:.4f}")
        lignes.append(f"file '{self.images[-1][0]}'")
        liste = self.dossier / "liste.txt"
        liste.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        return ffmpeg("-f", "concat", "-safe", "0", "-i", str(liste), "-vf", FILTRE_1080, *ENCODAGE, sortie=sortie)


# --------------------------------------------------------------------------------------------
# Pilote d'une scène
# --------------------------------------------------------------------------------------------
class Demo:
    def __init__(self, page: Page):
        self.page = page
        self.erreurs_console: list[str] = []
        page.on("console", lambda m: self.erreurs_console.append(m.text) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: self.erreurs_console.append(str(e)))

    # ---- temps et sous-titres ----
    def pause(self, s: float) -> None:
        self.page.wait_for_timeout(int(s * 1000))

    def attendre_overlay(self) -> None:
        self.page.wait_for_function("window.__demo && window.__demo.pret", timeout=15000)

    def dire(self, texte: str, pause: float = 0.0) -> None:
        self.attendre_overlay()
        self.page.evaluate("t => window.__demo.sousTitre(t)", texte)
        if pause:
            self.pause(pause)

    # ---- navigation ----
    def aller(self, chemin: str) -> None:
        self.page.goto(BASE_URL + chemin, wait_until="load")
        self.attendre_overlay()
        self.page.wait_for_timeout(250)

    def apres_navigation(self) -> None:
        self.page.wait_for_load_state("load")
        self.attendre_overlay()
        self.page.wait_for_timeout(250)

    # ---- curseur ----
    def _cible(self, loc: Locator) -> tuple[float, float, dict]:
        loc.wait_for(state="visible", timeout=10000)
        visible = self.page.evaluate("""el => { const r = el.getBoundingClientRect();
            return r.top >= 70 && r.bottom <= window.innerHeight - 120; }""", loc.element_handle())
        if not visible:
            loc.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})")
            self.pause(0.8)
        b = loc.bounding_box()
        return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, {"x": b["x"], "y": b["y"], "w": b["width"], "h": b["height"]}

    def pointer(self, loc: Locator, ms: int = 0) -> dict:
        x, y, r = self._cible(loc)
        self.attendre_overlay()
        px, py = self.page.evaluate("window.__demo.pos")
        dist = ((x - px) ** 2 + (y - py) ** 2) ** 0.5
        ms = ms or int(min(1100, max(450, dist * 0.9)))
        self.page.evaluate("([x, y, ms]) => window.__demo.deplacer(x, y, ms)", [x, y, ms])
        self.page.wait_for_timeout(ms + 60)
        self.page.mouse.move(x, y)
        return r

    def cliquer(self, loc: Locator, navigue: bool = False, pause_avant: float = 0.25) -> None:
        r = self.pointer(loc)
        self.pause(pause_avant)
        self.page.evaluate("r => window.__demo.anneau(r)", r)
        self.page.wait_for_timeout(160)
        if navigue:
            with self.page.expect_navigation(wait_until="load"):
                loc.click()
            self.apres_navigation()
        else:
            loc.click()
            self.pause(0.2)

    def saisir(self, loc: Locator, texte: str, delai_ms: int = 60) -> None:
        self.cliquer(loc, pause_avant=0.15)
        loc.fill("")
        loc.press_sequentially(texte, delay=delai_ms)
        self.pause(0.3)

    def choisir(self, loc: Locator, libelle: str) -> None:
        self.cliquer(loc, pause_avant=0.15)
        loc.select_option(label=libelle)
        self.pause(0.5)

    def confirmer_et_cliquer(self, bouton: Locator) -> None:
        """Clique un bouton protégé par confirm() : montre le vrai message, « clique » OK, puis accepte."""
        message = bouton.evaluate(
            "b => b.closest('form').dataset.confirmationMessageValue || 'Confirmer cette action ?'")
        r = self.pointer(bouton)  # clic visuel : le vrai clic part après « OK »
        self.pause(0.25)
        self.page.evaluate("r => window.__demo.anneau(r)", r)
        self.pause(0.35)
        self.page.evaluate("m => window.__demo.confirmation(m)", message)
        self.pause(1.6)
        ok = self.page.locator("#__demo_confirm_ok")
        r = self.pointer(ok, 500)
        self.page.evaluate("r => window.__demo.anneau(r)", r)
        self.page.wait_for_timeout(200)
        self.page.evaluate("window.__demo.fermerConfirmation()")
        self.page.once("dialog", lambda d: d.accept())
        with self.page.expect_navigation(wait_until="load"):
            bouton.evaluate("b => b.click()")
        self.apres_navigation()

    def article(self, classe: str, titre: str) -> Locator:
        """La carte (article.<classe>) dont le titre est exactement `titre`."""
        return self.page.locator(f"article.{classe}").filter(
            has=self.page.get_by_role("heading", name=titre, exact=True))

    def message(self, texte: str) -> Locator:
        return self.page.get_by_text(texte, exact=False).first

    def montrer(self, loc: Locator, pause: float = 1.8) -> None:
        """Amène un message à l'écran (sans le cacher sous le bandeau) et le laisse lire."""
        loc.first.wait_for(state="visible", timeout=10000)
        self._cible(loc.first)
        self.pause(pause)


# --------------------------------------------------------------------------------------------
# Session de tournage
# --------------------------------------------------------------------------------------------
def connexion_hors_champ(navigateur, email: str) -> dict:
    """Se connecte sans filmer et renvoie l'état de session (cookies)."""
    ctx = navigateur.new_context(viewport=VIEWPORT, locale="fr-FR")
    page = ctx.new_page()
    page.goto(BASE_URL + "/login")
    page.fill("#email", email)
    page.fill("#password", MOT_DE_PASSE)
    with page.expect_navigation():
        page.click("button[type=submit]")
    if "/login" in page.url:
        raise RuntimeError(f"Connexion hors champ impossible pour {email}")
    etat = ctx.storage_state()
    ctx.close()
    return etat


def tourner(nom: str, jouer, connecte: str | None = None, prechauffer: list[str] | None = None) -> Path:
    """Filme la fonction jouer(demo) et écrit out/<nom>.mp4."""
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        nav = pw.chromium.launch(headless=True, args=["--hide-scrollbars", "--font-render-hinting=none"])
        etat = connexion_hors_champ(nav, connecte) if connecte else None
        ctx = nav.new_context(viewport=VIEWPORT, device_scale_factor=ZOOM, locale="fr-FR",
                              storage_state=etat)
        ctx.add_init_script(SCRIPT_INIT)
        page = ctx.new_page()
        # Préchauffage (cache Twig/assets en dev) sans filmer.
        for chemin in prechauffer or []:
            page.goto(BASE_URL + chemin)
        page.evaluate("() => { try { sessionStorage.clear(); } catch (e) {} }")
        demo = Demo(page)
        rec = Enregistreur(page, OUT / f"{nom}_images")
        jouer_avec = _Enveloppe(demo, rec)
        jouer(jouer_avec)
        rec.arreter()
        ctx.close()
        nav.close()
    sortie = rec.exporter(OUT / f"{nom}.mp4")
    shutil.rmtree(rec.dossier, ignore_errors=True)
    csp = [e for e in demo.erreurs_console if "Content Security Policy" in e or "Refused" in e]
    if csp:
        print("  ! erreurs CSP dans la console :")
        for e in csp:
            print("    ", e[:200])
    elif demo.erreurs_console:
        print("  · console :", *[e[:160] for e in demo.erreurs_console], sep="\n    ")
    else:
        print("  · console : aucune erreur")
    return sortie


class _Enveloppe:
    """Donne à la scène l'objet Demo, plus demarrer() pour lancer la caméra au bon moment."""

    def __init__(self, demo: Demo, rec: Enregistreur):
        self._demo, self._rec = demo, rec

    def demarrer(self) -> None:
        self._demo.attendre_overlay()
        self._demo.pause(0.4)
        self._rec.demarrer()
        self._demo.pause(0.3)

    def __getattr__(self, nom):
        return getattr(self._demo, nom)


def duree(fichier: Path) -> float:
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(fichier)],
                       capture_output=True, text=True)
    return float(json.loads(r.stdout)["format"]["duration"])
