"""Scène 4 · VS-03 · Gérer les fournisseurs (≈ 50 s)."""

CARTE = ("VS-03", "Gérer les fournisseurs", "Tracer l'origine des vélos")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PRECHAUFFER = ["/responsable/fournisseurs", "/responsable/fournisseurs/ajouter", "/responsable/fournisseurs?q=Sfax"]

CYCLOMED = "CycloMed SARL — Sfax — 74 412 300"
VELOPRO = "VéloPro — Monastir — 73 500 600"


def jouer(d):
    p = d.page
    d.aller("/responsable/fournisseurs")
    d.dire("Les fournisseurs, avec le nombre de vélos fournis à chacun.")
    d.demarrer()
    d.pause(1.0)
    d.pointer(d.article("fournisseur", CYCLOMED).locator(".badge"))
    d.pause(1.4)

    # 1. Recherche
    d.dire("Recherche des fournisseurs de Sfax.")
    d.saisir(p.get_by_role("searchbox", name="Rechercher un fournisseur"), "Sfax")
    d.cliquer(p.get_by_role("button", name="Rechercher"), navigue=True)
    d.dire("Un seul fournisseur correspond : CycloMed SARL.")
    d.montrer(p.locator(".compteur"), 2.0)
    d.cliquer(p.get_by_role("link", name="tout afficher"), navigue=True)

    champ = p.get_by_label("Informations du fournisseur")
    enregistrer = p.get_by_role("button", name="Enregistrer")

    # 2. Ajout puis doublon
    d.dire("Ajout du fournisseur VéloPro, à Monastir.")
    d.cliquer(p.get_by_role("link", name="+ Ajouter"), navigue=True)
    d.saisir(champ, VELOPRO, 45)
    d.cliquer(enregistrer, navigue=True)
    d.montrer(d.message(f"Le fournisseur « {VELOPRO} » a été ajouté."), 1.8)

    d.dire("Le même fournisseur, une seconde fois…")
    d.cliquer(p.get_by_role("link", name="+ Ajouter"), navigue=True)
    d.saisir(champ, VELOPRO, 45)
    d.cliquer(enregistrer, navigue=True)
    d.dire("Refusé : ce fournisseur est déjà enregistré.")
    d.montrer(d.message("Ce fournisseur existe déjà."), 2.2)
    d.cliquer(p.get_by_role("link", name="Annuler"), navigue=True)

    # 3. Suppressions
    d.dire("Suppression de CycloMed SARL, qui a fourni le vélo VS-1042…")
    d.confirmer_et_cliquer(d.article("fournisseur", CYCLOMED).get_by_role("button", name="Supprimer"))
    d.dire("Refusé, avec l'explication : il doit rester enregistré pour tracer l'origine du vélo.")
    d.montrer(d.message("Suppression impossible : « CycloMed SARL"), 3.8)

    d.dire("VéloPro n'a fourni aucun vélo : sa suppression est acceptée.")
    d.confirmer_et_cliquer(d.article("fournisseur", VELOPRO).get_by_role("button", name="Supprimer"))
    d.montrer(d.message(f"Le fournisseur « {VELOPRO} » a été supprimé."), 2.6)
