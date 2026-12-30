"""Scène 3 · VS-02 · Gérer les vélos (≈ 1 min 20)."""

CARTE = ("VS-02", "Gérer les vélos", "Le parc s'équilibre entre les stations")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PRECHAUFFER = ["/responsable/velos", "/responsable/velos/ajouter", "/responsable/velos/VS-1042/modifier",
               "/responsable/stations"]


def menu(d, nom):
    d.cliquer(d.page.locator("nav.menu").get_by_role("link", name=nom, exact=True), navigue=True)


def jouer(d):
    p = d.page
    d.aller("/responsable/velos")
    d.dire("La liste des vélos : numéro de série, type, couleur, station et état.")
    d.demarrer()
    d.pause(1.2)
    d.pointer(d.article("velo", "VS-2001").locator(".badge"))
    d.pause(1.6)

    d.dire("Avant l'ajout : la station ISET Sfax compte 1 vélo.")
    menu(d, "Stations")
    d.pointer(d.article("station", "ISET Sfax").locator(".nombre-velos"))
    d.pause(1.8)

    numero, type_, couleur = p.get_by_label("Numéro de série"), p.get_by_label("Type"), p.get_by_label("Couleur")
    station = p.get_by_label("Station")
    enregistrer = p.get_by_role("button", name="Enregistrer")

    # 1. Ajout de VS-3001 à ISET Sfax
    menu(d, "Vélos")
    d.dire("Ajout du vélo VS-3001, rattaché à la station ISET Sfax.")
    d.cliquer(p.get_by_role("link", name="+ Ajouter"), navigue=True)
    d.saisir(numero, "VS-3001")
    d.saisir(type_, "Vélo urbain")
    d.saisir(couleur, "Rouge")
    d.choisir(station, "ISET Sfax")
    d.cliquer(enregistrer, navigue=True)
    d.montrer(d.message("Le vélo VS-3001 a été ajouté."), 1.6)
    d.dire("Sur la page Stations, ISET Sfax passe de 1 à 2 vélos.")
    menu(d, "Stations")
    d.pointer(d.article("station", "ISET Sfax").locator(".nombre-velos"))
    d.pause(2.4)

    # 2. Doublon VS-1042
    menu(d, "Vélos")
    d.dire("Ajout d'un vélo avec un numéro de série existant : VS-1042.")
    d.cliquer(p.get_by_role("link", name="+ Ajouter"), navigue=True)
    d.saisir(numero, "VS-1042")
    d.saisir(type_, "VTT")
    d.saisir(couleur, "Noir")
    d.cliquer(enregistrer, navigue=True)
    d.dire("Refusé : le numéro de série identifie un vélo de façon unique.")
    d.montrer(d.message("Numéro de série déjà utilisé."), 2.4)
    d.cliquer(p.get_by_role("link", name="Annuler"), navigue=True)

    # 3. Déplacement vers Route de Tunis
    d.dire("Déplacement de VS-3001 vers la station Route de Tunis.")
    d.cliquer(d.article("velo", "VS-3001").get_by_role("link", name="Modifier"), navigue=True)
    d.choisir(station, "Route de Tunis")
    d.cliquer(enregistrer, navigue=True)
    d.montrer(d.message("Le vélo VS-3001 a été modifié."), 1.4)
    d.dire("Les deux compteurs changent : ISET Sfax revient à 1, Route de Tunis passe à 1.")
    menu(d, "Stations")
    d.pointer(d.article("station", "ISET Sfax").locator(".nombre-velos"))
    d.pause(1.4)
    d.pointer(d.article("station", "Route de Tunis").locator(".nombre-velos"))
    d.pause(2.0)

    # 4. Suppressions
    menu(d, "Vélos")
    d.dire("Suppression du vélo VS-3001, après confirmation.")
    d.confirmer_et_cliquer(d.article("velo", "VS-3001").get_by_role("button", name="Supprimer"))
    d.montrer(d.message("Le vélo VS-3001 a été supprimé."), 2.0)

    d.dire("Suppression du vélo VS-1042, acheté chez un fournisseur…")
    d.confirmer_et_cliquer(d.article("velo", "VS-1042").get_by_role("button", name="Supprimer"))
    d.dire("Refusé : VS-1042 est lié à une acquisition et doit rester enregistré.")
    d.montrer(d.message("Suppression impossible : le vélo VS-1042"), 3.6)
