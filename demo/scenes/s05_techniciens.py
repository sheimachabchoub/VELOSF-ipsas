"""Scène 5 · VS-04 · Gérer les techniciens (≈ 55 s)."""

CARTE = ("VS-04", "Gérer les techniciens", "Créer, filtrer, activer et désactiver un compte")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PRECHAUFFER = ["/responsable/techniciens", "/responsable/techniciens/ajouter",
               "/responsable/techniciens?categorie=TECHNICIEN_SPECIALISTE"]

NOM = "Ali Trabelsi"


def jouer(d):
    p = d.page
    d.aller("/responsable/techniciens")
    d.dire("Les techniciens du réseau, avec un badge Actif ou Désactivé.")
    d.demarrer()
    d.pause(1.0)
    d.pointer(d.article("technicien", "Yesine Chaabouni").locator(".badge"))
    d.pause(1.6)

    d.dire("Filtre par type : seulement les techniciens spécialistes.")
    filtres = p.locator("nav.filtres")
    d.cliquer(filtres.get_by_role("link", name="Spécialistes"), navigue=True)
    d.pause(1.8)
    d.cliquer(filtres.get_by_role("link", name="Tous"), navigue=True)

    # 1. Spécialiste sans spécialité
    d.dire("Nouveau technicien spécialiste, sans spécialité…")
    d.cliquer(p.get_by_role("link", name="+ Nouveau technicien"), navigue=True)
    d.saisir(p.get_by_label("Nom et prénom"), NOM)
    d.saisir(p.get_by_label("Adresse e-mail"), "ali.trabelsi@velosf.tn", 40)
    d.choisir(p.get_by_label("Type de technicien"), "Technicien spécialiste")
    mdp = p.get_by_label("Mot de passe initial")
    d.saisir(mdp, "velosf2026")
    creer = p.get_by_role("button", name="Créer le compte")
    d.cliquer(creer, navigue=True)
    d.dire("Refusé : un technicien spécialiste doit avoir une spécialité.")
    d.montrer(d.message("Un technicien spécialiste doit obligatoirement avoir une spécialité."), 2.4)

    # 2. Avec spécialité
    d.dire("On ajoute la spécialité « Freins et chaîne ».")
    d.saisir(p.get_by_label("Spécialité"), "Freins et chaîne")
    d.saisir(mdp, "velosf2026")  # un mot de passe n'est jamais réaffiché
    d.cliquer(creer, navigue=True)
    d.dire("Le compte est créé avec l'identifiant proposé automatiquement.")
    d.montrer(d.message(f"Le compte de {NOM}"), 1.4)
    d.pointer(d.article("technicien", NOM).locator(".carte__meta"))
    d.pause(1.6)

    # 3. Désactivation puis réactivation
    d.dire("Désactivation du compte : le technicien ne pourra plus se connecter.")
    d.confirmer_et_cliquer(d.article("technicien", NOM).get_by_role("button", name="Désactiver"))
    d.montrer(d.message(f"Le compte de {NOM} est désactivé"), 1.0)
    d.pointer(d.article("technicien", NOM).locator(".badge"))
    d.pause(1.6)

    d.dire("Réactivation du même compte.")
    d.confirmer_et_cliquer(d.article("technicien", NOM).get_by_role("button", name="Activer"))
    d.montrer(d.message(f"Le compte de {NOM} est activé."), 1.0)
    d.pointer(d.article("technicien", NOM).locator(".badge"))
    d.pause(2.0)
