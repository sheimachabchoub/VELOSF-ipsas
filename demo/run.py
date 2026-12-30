"""Tournage et montage de la démo Sprint 1 de VéloSF.

    python demo/run.py --scene 1            # refait la scène 1 (carte + vidéo)
    python demo/run.py --scene 2 --scene 3
    python demo/run.py --all                # toutes les scènes puis le montage
    python demo/run.py --assemble           # montage seul, à partir de demo/out/
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")

from cards import carte_titre  # noqa: E402
from common import OUT, PROJET, ServeurProd, duree, ffmpeg, recharger_fixtures, tourner  # noqa: E402

SCENES = Path(__file__).resolve().parent / "scenes"
FINAL = PROJET / "docs" / "demo" / "VeloSF_Sprint1_demo.mp4"


def scenes() -> dict[int, Path]:
    return {int(f.name[1:3]): f for f in sorted(SCENES.glob("s[0-9][0-9]_*.py"))}


def charger(fichier: Path):
    spec = importlib.util.spec_from_file_location(fichier.stem, fichier)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def produire(numero: int, fichier: Path) -> list[Path]:
    m = charger(fichier)
    nom = f"s{numero:02d}"
    print(f"Scène {numero} · {fichier.stem}")
    morceaux: list[Path] = []
    if getattr(m, "CARTE", None):
        identifiant, titre, sous = (list(m.CARTE) + [""])[:3]
        morceaux.append(carte_titre(f"{nom}_carte", identifiant, titre, sous))
    if hasattr(m, "fabriquer"):          # scène faite de cartes (intro, tests, fin)
        morceaux += m.fabriquer(nom)
    if hasattr(m, "jouer"):              # scène filmée dans le navigateur
        if getattr(m, "DONNEES", False):
            recharger_fixtures()
        args = (nom, m.jouer, getattr(m, "CONNECTE", None), getattr(m, "PRECHAUFFER", None))
        if getattr(m, "PROD", False):    # vraie page 403 : seulement en prod
            with ServeurProd():
                morceaux.append(tourner(*args))
        else:
            morceaux.append(tourner(*args))
    (OUT / f"{nom}.parts").write_text("\n".join(p.name for p in morceaux), encoding="utf-8")
    for p in morceaux:
        print(f"  → {p.name} ({duree(p):.1f} s)")
    return morceaux


def assembler() -> Path:
    liste = []
    for numero in sorted(scenes()):
        parts = OUT / f"s{numero:02d}.parts"
        if not parts.exists():
            print(f"  ! scène {numero} pas encore tournée, ignorée")
            continue
        liste += [OUT / n for n in parts.read_text(encoding="utf-8").split()]
    fichier = OUT / "concat.txt"
    fichier.write_text("".join(f"file '{p.as_posix()}'\n" for p in liste), encoding="utf-8")
    FINAL.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg("-f", "concat", "-safe", "0", "-i", str(fichier), "-c", "copy", "-movflags", "+faststart", sortie=FINAL)
    print(f"Montage : {FINAL} ({duree(FINAL) / 60:.2f} min)")
    return FINAL


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scene", type=int, action="append", help="numéro de scène (répétable)")
    ap.add_argument("--all", action="store_true", help="toutes les scènes puis le montage")
    ap.add_argument("--assemble", action="store_true", help="montage à partir de demo/out/")
    a = ap.parse_args()
    toutes = scenes()
    a_faire = sorted(toutes) if a.all else (a.scene or [])
    for n in a_faire:
        if n not in toutes:
            sys.exit(f"Scène {n} introuvable dans {SCENES}")
        produire(n, toutes[n])
    if a.all or a.assemble:
        assembler()
    if not (a_faire or a.assemble):
        ap.print_help()


if __name__ == "__main__":
    main()
