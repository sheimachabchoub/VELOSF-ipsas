  """Scène 7 · Accès par rôle (≈ 45 s)."""

CARTE = ("VS-05", "Accès par rôle", "Chacun ne voit que son espace")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PROD = True          # la page 403 personnalisée n'existe qu'en prod (voir common.ServeurProd)
PRECHAUFFER = ["/responsable", "/profil"]


def connexion(d, email):
    p = d.page
    d.saisir(p.get_by_label("Adresse e-mail"), email)
    d.saisir(p.get_by_label("Mot de passe"), "velosf2026")
    d.cliquer(p.get_by_role("button", name="Se connecter"), navigue=True)


def deconnexion(d):
    d.cliquer(d.page.get_by_role("button", name="Déconnexion"), navigue=True)
    d.page.wait_for_url("**/login")
    d.apres_navigation()


def jouer(d):
    p = d.page
    d.aller("/responsable")
    d.dire("Le responsable se déconnecte.")
    d.demarrer()
    d.pause(0.8)
    deconnexion(d)

    d.dire("Connexion du technicien Mouhib Bousnina.")
    connexion(d, "technicien@velosf.tn")
    p.wait_for_url("**/technicien")
    d.dire("Il arrive sur l'espace technicien : son menu ne contient que Mon espace et Mon profil.")
    d.pointer(p.locator("nav.menu"))
    d.pause(2.6)

    d.dire("Il ouvre directement l'adresse /responsable/stations…")
    d.pause(1.6)
    d.aller("/responsable/stations")
    d.dire("Accès refusé (403) : cette page est réservée au responsable.")
    d.montrer(d.message("Accès refusé (403)"), 3.2)

    deconnexion(d)
    d.dire("Connexion de l'abonnée Sarra.")
    connexion(d, "abonne@velosf.tn")
    p.wait_for_url("**/abonne")
    d.dire("Elle arrive sur l'espace abonné. La location arrivera au prochain sprint.")
    d.pointer(p.locator(".carte--nuit"))
    d.pause(3.0)
