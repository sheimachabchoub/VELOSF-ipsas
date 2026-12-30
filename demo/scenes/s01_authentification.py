"""Scène 1 · VS-05 · S'authentifier (≈ 50 s)."""

CARTE = ("VS-05", "S'authentifier", "Un seul écran de connexion, un espace par rôle")
DONNEES = True        # recharger les fixtures avant (compte désactivé garanti)
CONNECTE = None       # la scène commence déconnectée
PRECHAUFFER = ["/login"]

ERREUR = "Adresse e-mail ou mot de passe incorrect."


def jouer(d):
    p = d.page
    d.aller("/login")
    d.dire("Un seul écran de connexion pour le responsable, les techniciens et les abonnés.")
    d.demarrer()
    d.pause(3.2)

    email, mdp = p.get_by_label("Adresse e-mail"), p.get_by_label("Mot de passe")
    bouton = p.get_by_role("button", name="Se connecter")

    # 1. Mauvais mot de passe
    d.dire("Essai 1 : le compte du responsable, avec un mauvais mot de passe.")
    d.saisir(email, "responsable@velosf.tn")
    d.saisir(mdp, "motdepasse")
    d.cliquer(bouton, navigue=True)
    d.dire("Connexion refusée : le message reste général et ne dit pas quel champ est faux.")
    d.montrer(p.get_by_text(ERREUR), 3.6)

    # 2. Compte désactivé, bon mot de passe
    d.dire("Essai 2 : le compte d'un technicien désactivé, avec le bon mot de passe.")
    d.saisir(email, "desactive@velosf.tn")
    d.saisir(mdp, "velosf2026")
    d.cliquer(bouton, navigue=True)
    d.dire("Même message : un compte désactivé par le responsable ne peut plus se connecter.")
    d.montrer(p.get_by_text(ERREUR), 3.8)

    # 3. Connexion réussie
    d.dire("Essai 3 : le responsable, avec le bon mot de passe.")
    d.saisir(email, "responsable@velosf.tn")
    d.saisir(mdp, "velosf2026")
    d.cliquer(bouton, navigue=True)
    p.wait_for_url("**/responsable")
    d.dire("Connecté : Boshra Ben Bey arrive sur le tableau de bord du responsable.", 2.6)
    d.pointer(p.locator(".entete__nom"))
    d.dire("Son nom et le menu du responsable s'affichent : Stations, Vélos, Fournisseurs, Techniciens.", 1.4)
    d.pointer(p.get_by_role("link", name="Techniciens").first)
    d.pause(2.4)
