# Calculs pour l'aide à la décision (US-06).
# Aucun affichage ici, tout est affiché dans app.py.

import math
import statistics

from fonctionnement_app import cartes
from historique import us_estimees, regrouper_par_us

# les cartes qui valent des points (sans "?" ni "☕")
cartes_chiffrees = [carte for carte in cartes if carte.isdigit()]

# en dessous, pas assez de données pour que les intervalles veuillent dire quelque chose
nb_votes_minimum = 5   # intervalle du tour : 5 votes chiffrés
nb_us_minimum = 5      # intervalle du projet : 5 US estimées


# position de la carte dans le jeu : "0" -> 0, "1" -> 1, "2" -> 2, "3" -> 3, "5" -> 4, "8" -> 5...
def rang(carte):
    return cartes_chiffrees.index(carte)


# {"Hicham": "5", "Samantha": "?"} -> {"Hicham": "5"}
def garder_votes_chiffres(votes):
    chiffres = {}
    for joueur, carte in votes.items():
        if carte in cartes_chiffrees:
            chiffres[joueur] = carte
    return chiffres


# ---------- le tour en cours ----------

def resume_des_votes(votes):
    chiffres = garder_votes_chiffres(votes)
    if not chiffres:
        return None
    valeurs = [int(carte) for carte in chiffres.values()]
    return {
        "nb_votes": len(valeurs),
        "minimum": min(valeurs),
        "maximum": max(valeurs),
        "moyenne": round(statistics.mean(valeurs), 2),
        "mediane": statistics.median(valeurs),
    }


# nombre de joueurs par carte, dans l'ordre du jeu (pour le graphique)
def decompte_par_carte(votes):
    valeurs = list(votes.values())
    decompte = []
    for carte in cartes:
        if valeurs.count(carte) > 0:
            decompte.append({"Carte": carte, "Effectif": valeurs.count(carte)})
    return decompte


# qui a voté le plus bas et le plus haut (None si tout le monde est d'accord)
def votes_extremes(votes):
    chiffres = garder_votes_chiffres(votes)
    if len(chiffres) < 2:
        return None
    plus_bas = min(chiffres.values(), key=rang)
    plus_haut = max(chiffres.values(), key=rang)
    if plus_bas == plus_haut:
        return None
    return {
        "bas": plus_bas,
        "joueurs_bas": [joueur for joueur, carte in chiffres.items() if carte == plus_bas],
        "haut": plus_haut,
        "joueurs_haut": [joueur for joueur, carte in chiffres.items() if carte == plus_haut],
    }


# combien de cartes séparent le vote le plus bas du plus haut
def ecart_en_cartes(votes):
    chiffres = garder_votes_chiffres(votes)
    if not chiffres:
        return None
    rangs = [rang(carte) for carte in chiffres.values()]
    return max(rangs) - min(rangs)


# % max de votes qu'on arrive à faire tenir sur 3 cartes qui se suivent
# ex : 3, 5, 5, 8 -> tout tient entre 3 et 8 -> 100 %
def indice_de_consensus(votes):
    rangs = [rang(carte) for carte in garder_votes_chiffres(votes).values()]
    if not rangs:
        return None
    meilleur = 0
    for centre in range(len(cartes_chiffrees)):
        dans_la_fenetre = [r for r in rangs if abs(r - centre) <= 1]
        meilleur = max(meilleur, len(dans_la_fenetre))
    return round(100 * meilleur / len(rangs))


# Intervalle A : un ou plusieurs votes isolés tirent la moyenne vers le haut.
# On cherche les votes "trop loin" au-dessus des autres (méthode des quartiles,
# avec au moins 2 cartes de marge pour ne pas accuser quelqu'un pour une seule carte d'écart)
# Ex : 3, 5, 5, 8, 40 -> le 40 est isolé, intervalle plausible = 3 à 8
def intervalle_du_tour(votes):
    chiffres = garder_votes_chiffres(votes)
    if len(chiffres) < nb_votes_minimum:
        return None

    rangs = sorted(rang(carte) for carte in chiffres.values())
    q1, _, q3 = statistics.quantiles(rangs, n=4, method="inclusive")
    limite = q3 + max(1.5 * (q3 - q1), 2)

    isoles = {}
    for joueur, carte in chiffres.items():
        if rang(carte) > limite:
            isoles[joueur] = carte
    if not isoles:
        return None

    # on ne l'affiche que si la moyenne est vraiment tirée vers le haut
    valeurs = [int(carte) for carte in chiffres.values()]
    if statistics.mean(valeurs) <= statistics.median(valeurs):
        return None

    rangs_restants = [rang(carte) for joueur, carte in chiffres.items() if joueur not in isoles]
    return {
        "bas": cartes_chiffrees[min(rangs_restants)],
        "haut": cartes_chiffrees[max(rangs_restants)],
        "isoles": isoles,
    }


# ---------- le projet (à partir de l'historique) ----------

# Intervalle B : entre quelles cartes on estime "d'habitude" (la moitié centrale des US)
def intervalle_du_projet(historique):
    valeurs = [l["valeur"] for l in us_estimees(historique) if l["valeur"] in cartes_chiffrees]
    if len(valeurs) < nb_us_minimum:
        return None
    rangs = sorted(rang(valeur) for valeur in valeurs)
    q1, _, q3 = statistics.quantiles(rangs, n=4, method="inclusive")
    return {
        "bas": cartes_chiffrees[math.floor(q1)],
        "haut": cartes_chiffrees[math.ceil(q3)],
        "nb_us": len(valeurs),
    }


# renvoie l'intervalle habituel si la moyenne ou la médiane du tour passe au-dessus, sinon None
def au_dessus_des_habitudes(historique, votes):
    plage = intervalle_du_projet(historique)
    resume = resume_des_votes(votes)
    if plage is None or resume is None:
        return None
    limite = int(plage["haut"])
    if resume["moyenne"] > limite or resume["mediane"] > limite:
        return plage
    return None


# les tours (avec des votes chiffrés) de l'US qu'on est en train d'estimer
def tours_de_l_us(historique, nom_us):
    groupes = regrouper_par_us(historique)
    if not groupes or groupes[-1][0]["us"] != nom_us:
        return []
    return [ligne for ligne in groupes[-1] if garder_votes_chiffres(ligne["votes"])]


# min / médiane / max à chaque tour de l'US en cours (pour voir si on se rapproche)
def dispersion_par_tour(historique, nom_us):
    lignes = []
    for ligne in tours_de_l_us(historique, nom_us):
        valeurs = [int(carte) for carte in garder_votes_chiffres(ligne["votes"]).values()]
        lignes.append({
            "Tour": ligne["tour"],
            "Minimum": min(valeurs),
            "Médiane": statistics.median(valeurs),
            "Maximum": max(valeurs),
        })
    return lignes


# écart en cartes au tour d'avant et à ce tour-ci
def evolution_du_desaccord(historique, nom_us):
    tours = tours_de_l_us(historique, nom_us)
    if len(tours) < 2:
        return None
    return ecart_en_cartes(tours[-2]["votes"]), ecart_en_cartes(tours[-1]["votes"])


def bilan_du_projet(historique):
    estimees = us_estimees(historique)
    points = [int(l["valeur"]) for l in estimees if l["valeur"] in cartes_chiffrees]
    tours = [l["tour"] for l in estimees]
    durees = [l["duree_min"] for l in estimees if l.get("duree_min") is not None]
    return {
        "nb_us": len(estimees),
        "total_points": sum(points),
        "tours_moyens": round(statistics.mean(tours), 1) if tours else None,
        "duree_moyenne": round(statistics.mean(durees), 1) if durees else None,
    }


def repartition_des_estimations(historique):
    valeurs = [l["valeur"] for l in us_estimees(historique)]
    repartition = []
    for carte in cartes_chiffrees:
        if valeurs.count(carte) > 0:
            repartition.append({"Estimation": carte, "Nombre": valeurs.count(carte)})
    return repartition


# US qui ont demandé beaucoup de tours, souvent mal comprises ou trop grosses
def us_difficiles(historique, nb_tours_min=3):
    return [l for l in us_estimees(historique) if l["tour"] >= nb_tours_min]


def us_de_meme_valeur(historique, valeur):
    return [l["us"] for l in us_estimees(historique) if l["valeur"] == valeur]


# ---------- stats personnelles ----------

# à quelle distance (en cartes) le joueur était de la médiane du groupe sur ce tour
def distance_a_la_mediane(ligne, joueur):
    rangs = [rang(carte) for carte in garder_votes_chiffres(ligne["votes"]).values()]
    return abs(rang(ligne["votes"][joueur]) - statistics.median(rangs))


# Tout est recalculé depuis l'historique, donc on retrouve ses stats
# en rechargeant une sauvegarde (à condition de reprendre le même nom)
def stats_personnelles(historique, joueur):
    ecarts_par_us = []
    nb_concordances = 0
    nb_us_a_plusieurs_tours = 0
    nb_rapprochements = 0

    for groupe in regrouper_par_us(historique):
        derniere_ligne = groupe[-1]
        # US pas terminée : on ne connaît pas encore la valeur finale
        if derniere_ligne["resultat"] != "validé" or derniere_ligne["valeur"] not in cartes_chiffrees:
            continue
        valeur_finale = derniere_ligne["valeur"]

        mes_tours = [ligne for ligne in groupe if ligne["votes"].get(joueur) in cartes_chiffrees]
        if not mes_tours:
            continue

        premier_vote = mes_tours[0]["votes"][joueur]
        dernier_vote = mes_tours[-1]["votes"][joueur]
        ecarts_par_us.append({"US": derniere_ligne["us"], "Ecart": rang(premier_vote) - rang(valeur_finale)})

        if dernier_vote == valeur_finale:
            nb_concordances += 1

        if len(mes_tours) >= 2:
            nb_us_a_plusieurs_tours += 1
            if distance_a_la_mediane(mes_tours[-1], joueur) < distance_a_la_mediane(mes_tours[0], joueur):
                nb_rapprochements += 1

    if not ecarts_par_us:
        return None

    # votes extrêmes : sur tous les tours, même ceux des US pas encore terminées
    nb_tours = 0
    nb_extremes = 0
    for ligne in historique:
        mon_vote = ligne["votes"].get(joueur)
        if mon_vote not in cartes_chiffrees:
            continue
        nb_tours += 1
        extremes = votes_extremes(ligne["votes"])
        if extremes and mon_vote in (extremes["bas"], extremes["haut"]):
            nb_extremes += 1

    nb_us = len(ecarts_par_us)
    taux_rapprochement = None
    if nb_us_a_plusieurs_tours > 0:
        taux_rapprochement = round(100 * nb_rapprochements / nb_us_a_plusieurs_tours)

    return {
        "nb_us": nb_us,
        "ecart_moyen": round(statistics.mean([e["Ecart"] for e in ecarts_par_us]), 2),
        "taux_concordance": round(100 * nb_concordances / nb_us),
        "nb_tours": nb_tours,
        "taux_extremes": round(100 * nb_extremes / nb_tours),
        "taux_rapprochement": taux_rapprochement,
        "ecarts_par_us": ecarts_par_us,
    }