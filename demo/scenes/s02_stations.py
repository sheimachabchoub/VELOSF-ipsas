"""Scène 2 · VS-01 · Gérer les stations (≈ 1 min 10)."""

CARTE = ("VS-01", "Gérer les stations", "Ajouter, modifier, supprimer · vélos présents calculés")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PRECHAUFFER = ["/responsable/stations", "/responsable/stations/ajouter"]


def jouer(d):
    p = d.page
    d.aller("/responsable/stations")
    d.dire("Le responsable voit les trois stations et le nombre de vélos présents dans chacune.")
    d.demarrer()
    d.pause(1.2)
    d.pointer(d.article("station", "Centre-ville").locator(".nombre-velos"))
    d.pause(1.4)
    d.pointer(d.article("station", "Route de Tunis").locator(".badge"))
    d.dire("Ce nombre est calculé à partir des vélos rattachés : Route de Tunis est vide.", 2.6)

    ajouter = p.get_by_role("link", name="+ Ajouter")
    adresse = p.get_by_label("Adresse de la station")
    enregistrer = p.get_by_role("button", name="Enregistrer")

    # 1. Champ vide
    d.dire("Ajout d'une station sans adresse…")
    d.cliquer(ajouter, navigue=True)
    d.pause(0.6)
    d.cliquer(enregistrer, navigue=True)
    d.dire("Refusé : l'adresse est obligatoire.")
    d.montrer(d.message("L'adresse de la station est obligatoire."), 2.4)

    # 2. Ajout valide
    d.dire("Ajout de la station « Sakiet Ezzit ».")
    d.saisir(adresse, "Sakiet Ezzit")
    d.cliquer(enregistrer, navigue=True)
    d.dire("La station est ajoutée, sans vélo pour l'instant.")
    d.montrer(d.message("La station « Sakiet Ezzit » a été ajoutée."), 1.2)
    d.pointer(d.article("station", "Sakiet Ezzit").locator(".badge"))
    d.pause(1.6)

    # 3. Doublon
    d.dire("Nouvel ajout avec une adresse qui existe déjà : « Centre-ville ».")
    d.cliquer(ajouter, navigue=True)
    d.saisir(adresse, "Centre-ville")
    d.cliquer(enregistrer, navigue=True)
    d.dire("Refusé : deux stations ne peuvent pas avoir la même adresse.")
    d.montrer(d.message("Une station existe déjà à cette adresse."), 2.4)
    d.cliquer(p.get_by_role("link", name="Annuler"), navigue=True)

    # 4. Modification
    d.dire("Modification de l'adresse de Sakiet Ezzit.")
    d.cliquer(d.article("station", "Sakiet Ezzit").get_by_role("link", name="Modifier"), navigue=True)
    d.saisir(adresse, "Sakiet Ezzit km 7")
    d.cliquer(enregistrer, navigue=True)
    d.dire("L'adresse est modifiée.")
    d.montrer(d.message("La station « Sakiet Ezzit km 7 » a été modifiée."), 2.2)

    # 5. Suppression avec confirmation
    d.dire("Suppression : l'application demande d'abord une confirmation.")
    d.confirmer_et_cliquer(d.article("station", "Sakiet Ezzit km 7").get_by_role("button", name="Supprimer"))
    d.dire("La station est supprimée : il reste les trois stations de départ.")
    d.montrer(d.message("La station « Sakiet Ezzit km 7 » a été supprimée."), 2.8)
