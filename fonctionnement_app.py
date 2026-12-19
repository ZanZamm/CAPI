import random

cartes = ["0", "1", "2", "3", "5", "8", "13", "20", "40", "100", "?", "☕"]

regles_de_validation = [
    "stricte",
    "moyenne",
    "médiane",
    "majorité absolue",
    "majorité relative",
]

# Création de salon (US-011)
def creer_salon(salons, pseudo):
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
    }
    return code

# Rejoindre un salon via un code (US-011)
def rejoindre_salon(salons, code, pseudo):
    if code in salons:
        if pseudo not in salons[code]["joueurs"]:
            salons[code]["joueurs"].append(pseudo)
            salons[code]["votes"][pseudo] = None
        return True
    return False

# Sélectionner une règle de validation (US-02)
def definir_regle_de_validation(salons, code, regle):
    if code not in salons or regle not in regles_de_validation:
        return False
    salons[code]["regle_de_validation"] = regle
    salons[code]["tour_demarre"] = True
    salons[code]["resultat_tour"] = None
    salons[code]["valeur_resultat"] = None
    return True

# Règle réellement appliquée pour le tour en cours (schéma) :
# le premier tour est toujours en stricte, ensuite c'est la règle choisie
def regle_du_tour(salon):
    if salon.get("tour", 1) == 1:
        return "stricte"
    return salon.get("regle_de_validation")

# Sélectionner une carte (US-012)
def voter(salons, code, pseudo, carte):
    if code in salons and salons[code].get("tour_demarre") and pseudo in salons[code]["joueurs"]:
        salons[code]["votes"][pseudo] = carte
        return True
    return False

# Vérifier que tous les joueurs ont voté (US-013)
def tous_ont_vote(salon):
    joueurs = salon.get("joueurs", [])
    if not joueurs:
        return False
    votes = salon.get("votes", {})
    return all(votes.get(joueur) is not None for joueur in joueurs)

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
def afficher_votes(salons, code):
    if code in salons and tous_ont_vote(salons[code]):
        salons[code]["cartes_visibles"] = True
        salons[code]["resultat_tour"] = resultat_tour(salons[code])
        salons[code]["valeur_resultat"] = calculer_valeur_resultat(salons[code])
        return True
    return False

# Recommencer un nouveau tour ou relancer un tour (US-02)
def nouveau_tour(salons, code):
    if code not in salons:
        return False
    salon = salons[code]
    resultat_precedent = salon.get("resultat_tour")

    salon["cartes_visibles"] = False
    salon["resultat_tour"] = None
    salon["valeur_resultat"] = None
    for joueur in salon["joueurs"]:
        salon["votes"][joueur] = None

    # Tour valide -> Nouveau tour : tour 1 et retour au choix de la règle
    if resultat_precedent is True:
        salon["tour"] = 1
        salon["regle_de_validation"] = None
        salon["tour_demarre"] = False
    # Tour invalide -> Relance un tour : tour + 1 avec la règle choisie au départ
    else:
        salon["tour"] = salon.get("tour", 1) + 1
        salon["tour_demarre"] = True

    return True
