import random
import time

from historique import ajouter_tour, joueurs_de_l_historique

cartes = ["0", "1", "2", "3", "5", "8", "13", "20", "40", "100", "?", "☕"]

regles_de_validation = [
    "stricte",
    "moyenne",
    "médiane",
    "majorité absolue",
    "majorité relative",
]

# Création de salon avec nom de projet obligatoire et code unique (US-011 + US-05)
# + reprise d'une partie : on peut lui donner l'historique d'une sauvegarde (US-06)
def creer_salon(salons, pseudo, projet, historique=None):
    pseudo = pseudo.strip()
    projet = projet.strip()
    if not pseudo or not projet:
        return None
    code = str(random.randint(1000, 9999))
    while code in salons:
        code = str(random.randint(1000, 9999))
    salons[code] = {
        "createur": pseudo,
        "joueurs": [pseudo],
        "votes": {pseudo: None},
        "cartes_visibles": False,
        "tour": 1,
        "regle_de_validation": None,
        "tour_demarre": False,
        "resultat_tour": None,
        "valeur_resultat": None,
        "projet": projet,
        "nom_us": None,
        "duree_timer": None,
        "debut_timer": None,
        "historique": list(historique) if historique else [],
        "en_pause": False,
        "debut_us": None,
    }
    return code

# Vérifier si un pseudo est déjà pris dans le salon, sans tenir compte des majuscules/espaces (US-05)
def pseudo_deja_pris(salon, pseudo):
    pseudo = pseudo.strip().lower()
    return any(joueur.lower() == pseudo for joueur in salon["joueurs"])

# Rejoindre un salon via un code, refusé si le pseudo est déjà utilisé (US-011 + US-05)
def rejoindre_salon(salons, code, pseudo):
    pseudo = pseudo.strip()
    if code in salons and pseudo and not pseudo_deja_pris(salons[code], pseudo):
        salons[code]["joueurs"].append(pseudo)
        salons[code]["votes"][pseudo] = None
        return True
    return False

# Partie reprise : les anciens noms de l'historique que personne n'a encore repris (US-06)
def anciens_joueurs_libres(salon):
    anciens = joueurs_de_l_historique(salon.get("historique", []))
    return [joueur for joueur in anciens if not pseudo_deja_pris(salon, joueur)]

# Quitter un salon : libère le pseudo, le rôle de créateur passe au joueur suivant
# dans l'ordre alphabétique, le salon est supprimé s'il est vide (US-05)
def quitter_salon(salons, code, pseudo):
    if code not in salons or pseudo not in salons[code]["joueurs"]:
        return False
    salon = salons[code]
    salon["joueurs"].remove(pseudo)
    salon["votes"].pop(pseudo, None)
    if not salon["joueurs"]:
        del salons[code]
    elif salon["createur"] == pseudo:
        salon["createur"] = sorted(salon["joueurs"], key=str.lower)[0]
    return True

# Démarrer (ou non) le timer du tour, simple indicateur (US-05)
def lancer_timer(salon, duree_timer):
    salon["duree_timer"] = duree_timer
    salon["debut_timer"] = time.time() if duree_timer else None

# Temps restant en secondes (négatif si dépassé), None s'il n'y a pas de timer (US-05)
def temps_restant(salon, maintenant=None):
    if not salon.get("duree_timer") or salon.get("debut_timer") is None:
        return None
    if maintenant is None:
        maintenant = time.time()
    return int(salon["duree_timer"] - (maintenant - salon["debut_timer"]))

# Sélectionner une règle de validation + nom de l'US obligatoire + timer (US-02 + US-05)
def definir_regle_de_validation(salons, code, regle, nom_us, duree_timer=None):
    if code not in salons or regle not in regles_de_validation:
        return False
    nom_us = nom_us.strip()
    if not nom_us:
        return False
    salons[code]["regle_de_validation"] = regle
    salons[code]["nom_us"] = nom_us
    salons[code]["tour_demarre"] = True
    salons[code]["resultat_tour"] = None
    salons[code]["valeur_resultat"] = None
    salons[code]["debut_us"] = time.time()  # pour la durée d'estimation de l'US (US-06)
    lancer_timer(salons[code], duree_timer)
    return True

# Règle réellement appliquée pour le tour en cours (schéma) :
# le premier tour est toujours en stricte, ensuite c'est la règle choisie
def regle_du_tour(salon):
    if salon.get("tour", 1) == 1:
        return "stricte"
    return salon.get("regle_de_validation")

# Sélectionner une carte (US-012)
# plus possible de changer son vote une fois les cartes révélées ou pendant la pause café (US-06)
def voter(salons, code, pseudo, carte):
    if code not in salons:
        return False
    salon = salons[code]
    if salon.get("cartes_visibles") or salon.get("en_pause"):
        return False
    if salon.get("tour_demarre") and pseudo in salon["joueurs"]:
        salon["votes"][pseudo] = carte
        return True
    return False

# Vérifier que tous les joueurs ont voté (US-013)
def tous_ont_vote(salon):
    joueurs = salon.get("joueurs", [])
    if not joueurs:
        return False
    votes = salon.get("votes", {})
    return all(votes.get(joueur) is not None for joueur in joueurs)

# Tout le monde a joué la carte café -> pause (US-06)
def tout_le_monde_cafe(salon):
    if not salon["joueurs"]:
        return False
    return all(salon["votes"].get(joueur) == "☕" for joueur in salon["joueurs"])

# Arrondir une valeur : inférieur jusqu'à x,5 compris, supérieur au-dessus (US-04)
def arrondir_valeur(valeur):
    entier = int(valeur)
    decimale = valeur - entier
    if decimale <= 0.5:
        return entier
    else:
        return entier + 1

# Compter le nombre de votes pour chaque carte (US-04)
def compter_votes(votes_joueurs):
    compteur = {}
    for vote in votes_joueurs:
        if vote in compteur:
            compteur[vote] = compteur[vote] + 1
        else:
            compteur[vote] = 1
    return compteur

# Calculer la valeur retenue selon la règle de validation (US-02 + US-03 + US-04)
def calculer_valeur_resultat(salon):
    if not salon.get("cartes_visibles") or not tous_ont_vote(salon):
        return None
    regle = regle_du_tour(salon)
    votes_joueurs = [salon["votes"][joueur] for joueur in salon["joueurs"]]

    if regle == "stricte":
        if len(set(votes_joueurs)) == 1 and votes_joueurs[0] not in ("?", "☕"):
            return votes_joueurs[0]
        return None

    if regle == "moyenne":
        if "?" in votes_joueurs or "☕" in votes_joueurs:
            return None
        valeurs = []
        for vote in votes_joueurs:
            valeurs.append(int(vote))
        moyenne = sum(valeurs) / len(valeurs)
        return str(arrondir_valeur(moyenne))

    if regle == "médiane":
        if "?" in votes_joueurs or "☕" in votes_joueurs:
            return None
        valeurs = []
        for vote in votes_joueurs:
            valeurs.append(int(vote))
        valeurs.sort()
        n = len(valeurs)
        if n % 2 == 1:
            mediane = valeurs[n // 2]
        else:
            mediane = (valeurs[n // 2 - 1] + valeurs[n // 2]) / 2
        return str(arrondir_valeur(mediane))

    if regle == "majorité absolue":
        compteur = compter_votes(votes_joueurs)
        moitie = len(votes_joueurs) / 2
        for carte, nb_votes in compteur.items():
            if nb_votes > moitie:
                if carte in ("?", "☕"):
                    return None
                return carte
        return None

    if regle == "majorité relative":
        compteur = compter_votes(votes_joueurs)
        max_votes = max(compteur.values())
        gagnantes = []
        for carte, nb_votes in compteur.items():
            if nb_votes == max_votes:
                gagnantes.append(carte)
        if len(gagnantes) != 1:
            return None
        if gagnantes[0] in ("?", "☕"):
            return None
        return gagnantes[0]

    return None

# Calculer si le tour est valide selon la règle choisie (US-02 + US-03 + US-04)
def resultat_tour(salon):
    if not salon.get("cartes_visibles") or not tous_ont_vote(salon):
        return None
    regle = salon.get("regle_de_validation")
    if regle not in regles_de_validation:
        return None
    if calculer_valeur_resultat(salon) is not None:
        return True
    return False

# Révéler les votes (US-013)
# + pause si tout le monde joue ☕ et enregistrement du tour dans l'historique (US-06)
def afficher_votes(salons, code):
    if code not in salons or not tous_ont_vote(salons[code]):
        return False
    salon = salons[code]
    salon["cartes_visibles"] = True

    if tout_le_monde_cafe(salon):
        salon["en_pause"] = True
        salon["resultat_tour"] = None
        salon["valeur_resultat"] = None
        ajouter_tour(salon, regle_du_tour(salon), "pause café", None)
        return True

    salon["resultat_tour"] = resultat_tour(salon)
    salon["valeur_resultat"] = calculer_valeur_resultat(salon)
    if salon["resultat_tour"] is True:
        ajouter_tour(salon, regle_du_tour(salon), "validé", salon["valeur_resultat"])
    else:
        ajouter_tour(salon, regle_du_tour(salon), "invalide", None)
    return True

# Fin de la pause café : on revote sur la même US, au même tour (US-06)
def reprendre_apres_pause(salons, code):
    if code not in salons or not salons[code].get("en_pause"):
        return False
    salon = salons[code]
    salon["en_pause"] = False
    salon["cartes_visibles"] = False
    for joueur in salon["joueurs"]:
        salon["votes"][joueur] = None
    lancer_timer(salon, salon.get("duree_timer"))
    return True

# Recommencer un nouveau tour ou relancer un tour (US-02 + US-05)
def nouveau_tour(salons, code, duree_timer=None):
    if code not in salons:
        return False
    salon = salons[code]
    resultat_precedent = salon.get("resultat_tour")

    salon["cartes_visibles"] = False
    salon["resultat_tour"] = None
    salon["valeur_resultat"] = None
    salon["en_pause"] = False
    for joueur in salon["joueurs"]:
        salon["votes"][joueur] = None

    # Tour valide -> Nouveau tour : tour 1, retour au choix de la règle et d'une nouvelle US
    if resultat_precedent is True:
        salon["tour"] = 1
        salon["regle_de_validation"] = None
        salon["nom_us"] = None
        salon["tour_demarre"] = False
        lancer_timer(salon, None)
    # Tour invalide -> Relance un tour : tour + 1, même règle, même US, nouveau timer au choix
    else:
        salon["tour"] = salon.get("tour", 1) + 1
        salon["tour_demarre"] = True
        lancer_timer(salon, duree_timer)

    return True
