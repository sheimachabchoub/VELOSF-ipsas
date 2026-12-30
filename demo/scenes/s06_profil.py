"""Scène 6 · VS-06 · Mon profil (≈ 40 s)."""

CARTE = ("VS-06", "Mon profil", "Chaque utilisateur gère ses informations")
DONNEES = True
CONNECTE = "responsable@velosf.tn"
PRECHAUFFER = ["/profil", "/responsable"]


def jouer(d):
    p = d.page
    d.aller("/profil")
    d.dire("Mon profil : chaque utilisateur consulte et modifie ses informations.")
    d.demarrer()
    d.pause(2.0)

    tel, email = p.get_by_label("Téléphone"), p.get_by_label("Adresse e-mail")
    enregistrer = p.get_by_role("button", name="Enregistrer")

    # 1. Téléphone
    d.dire("Modification du numéro de téléphone.")
    d.saisir(tel, "+216 22 345 999")
    d.cliquer(enregistrer, navigue=True)
    d.montrer(d.message("Votre profil a été mis à jour."), 1.0)
    d.pointer(tel)
    d.pause(1.6)

    # 2. E-mail déjà utilisé
    d.dire("Essai avec l'e-mail d'un autre compte : abonne@velosf.tn.")
    d.saisir(email, "abonne@velosf.tn")
    d.cliquer(enregistrer, navigue=True)
    d.dire("Refusé : cette adresse appartient déjà à un abonné.")
    d.montrer(d.message("Cette adresse e-mail est déjà utilisée."), 2.6)

    # 3. A-01 : toujours connecté
    d.dire("Anomalie A-01 corrigée : après ce refus, l'utilisateur reste connecté.")
    d.pointer(p.locator(".entete__nom"))
    d.pause(1.4)
    d.cliquer(p.locator("nav.menu").get_by_role("link", name="Tableau de bord"), navigue=True)
    d.dire("Le menu fonctionne : Boshra Ben Bey est toujours connectée, avec son e-mail d'origine.")
    d.pause(1.2)
    d.cliquer(p.locator("nav.menu").get_by_role("link", name="Mon profil"), navigue=True)
    d.pointer(p.locator(".profil-email"))
    d.pause(2.6)
