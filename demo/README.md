# Vidéo de démo — Sprint 1 de VéloSF

Tournage automatique, dans Chromium piloté par Playwright, de la démo du Sprint 1 (VS-01 à VS-06).
Les sous-titres sont incrustés. Résultat : `docs/demo/VeloSF_Sprint1_demo.mp4` (1920×1080, 30 i/s, H.264).

Rien dans ce dossier ne modifie le code de l'application (`src/`, `templates/`, `config/`, `migrations/`).

## Prérequis

- PHP 8.4, XAMPP / MariaDB démarré, base `velosf`.
- Application servie sur http://127.0.0.1:8000 (`symfony serve -d` ou `php -S 127.0.0.1:8000 -t public`).
- `ffmpeg` et `ffprobe` dans le PATH.
- Environnement Python de la démo (une seule fois) :

```powershell
python -m venv demo\.venv
demo\.venv\Scripts\python -m pip install playwright
demo\.venv\Scripts\python -m playwright install chromium
```

## Tourner

```powershell
demo\.venv\Scripts\python demo\run.py --scene 3     # refait la scène 3 (carte titre + vidéo)
demo\.venv\Scripts\python demo\run.py --assemble    # remonte la vidéo finale à partir de demo\out\
demo\.venv\Scripts\python demo\run.py --all         # tout : scènes 0 à 9 puis montage (≈ 15 min)
```

Les scènes qui modifient des données rechargent d'abord les fixtures (`doctrine:fixtures:load -n`).
**La base `velosf` est donc remise à l'état des fixtures.**

| N° | Fichier | Contenu | Durée |
|---|---|---|---|
| 0 | `s00_intro.py` | Carte d'introduction | 10 s |
| 1 | `s01_authentification.py` | VS-05 : mauvais mot de passe, compte désactivé, connexion | ≈ 55 s |
| 2 | `s02_stations.py` | VS-01 : champ vide, ajout, doublon, modification, suppression | ≈ 1 min |
| 3 | `s03_velos.py` | VS-02 : ajout et compteurs, doublon, déplacement, suppressions | ≈ 1 min 40 |
| 4 | `s04_fournisseurs.py` | VS-03 : recherche, ajout, doublon, suppression refusée puis acceptée | ≈ 50 s |
| 5 | `s05_techniciens.py` | VS-04 : filtre, badges, spécialité obligatoire, désactivation et activation | ≈ 1 min 10 |
| 6 | `s06_profil.py` | VS-06 : téléphone, e-mail déjà utilisé, utilisateur toujours connecté (A-01) | ≈ 45 s |
| 7 | `s07_acces.py` | Accès par rôle : technicien, page 403, abonné | ≈ 45 s |
| 8 | `s08_tests.py` | Vraie sortie de `php bin/phpunit` puis ANOMALIES.md | ≈ 30 s |
| 9 | `s09_fin.py` | Carte de fin et équipe | 10 s |

## Fonctionnement

- `common.py` lance le navigateur (viewport 1670×939 × 1,15 = rendu 1920×1080 zoomé à 115 %).
  Il enregistre par **screencast CDP** : des images JPEG horodatées, assemblées par ffmpeg en 30 i/s.
  Le texte reste plus net qu'avec `record_video`, qui encode en VP8 à faible débit.
- Le curseur, l'anneau de clic, le bandeau de sous-titres et la boîte de confirmation sont des nœuds
  DOM à **styles en ligne**. Ils sont posés par un script d'initialisation dès que `<html>` existe,
  sans `<script src>` ni `<style>` : la CSP de l'application reste respectée. La console est
  vérifiée à chaque scène. La barre de debug Symfony est masquée.
- **Confirmations** : une boîte `confirm()` native n'apparaît pas dans un screencast.
  `confirmer_et_cliquer()` affiche donc une boîte qui l'imite, avec le **vrai** texte de
  `data-confirmation-message-value`. Le curseur clique sur « OK », puis le vrai `confirm()`
  est accepté (`dialog.accept()`).
- **Scène 7 (page 403)** : en dev, Symfony affiche sa page d'exception à la place de
  `templates/bundles/TwigBundle/Exception/error403.html.twig`. La scène est donc tournée sur un
  second serveur **en mode prod** (port 8001), lancé par `common.ServeurProd` :
  - variables d'environnement du seul processus, avec un `APP_SECRET` jetable ;
  - `cache:clear` et `asset-map:compile` en prod ;
  - à la fin, le serveur est arrêté et `public/assets/` est supprimé.
- `cards.py` rend les cartes HTML (fond `#123B5D`, ID en `#F2A65A`) en PNG, puis en MP4 avec un fondu.
- Chaque MP4 est écrit sous un nom temporaire et renommé seulement si ffmpeg réussit.
  Tous les morceaux sont encodés de la même façon : H.264, `-preset veryfast -crf 20`,
  `yuv420p`, 30 i/s. Le montage final utilise donc le concat demuxer en `-c copy`.

## Sorties (`demo/out/`, ignoré par Git)

`sNN.mp4` (scène), `sNN_carte.mp4` (carte titre), `sNN.parts` (ordre des morceaux pour le montage),
`sauvegarde_avant_demo.sql` (sauvegarde de la base prise avant le premier tournage).

Pour restaurer cette sauvegarde :
`C:\xampp2\mysql\bin\mysql.exe -u root velosf < demo\out\sauvegarde_avant_demo.sql`
