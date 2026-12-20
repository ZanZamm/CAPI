# Tout ce qui touche à l'historique de la partie (US-06) :
#   - on ajoute une ligne à chaque fois que les cartes sont révélées
#   - export en JSON et en Excel
#   - relecture d'un fichier JSON ou Excel pour reprendre une partie
#
# Une ligne de l'historique ressemble à ça :
# {"us": "US-05 paramètres", "tour": 2, "regle": "moyenne", "resultat": "validé",...
#  "valeur": "5", "date": "2026-12-20 14:32", "duree_min": 3.5,...
#  "votes": {"Hicham": "5", ect...}

import io
import json
import time
from datetime import datetime

from openpyxl import Workbook, load_workbook

# colonnes de la feuille "Historique" dans l'Excel (les joueurs viennent après)
colonnes_fixes = ["US", "Tour", "Règle", "Résultat", "Valeur retenue", "Date", "Durée (min)"]


def maintenant():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def ajouter_tour(salon, regle, resultat, valeur):
    duree = None
    if salon.get("debut_us"):
        duree = round((time.time() - salon["debut_us"]) / 60, 1)
    ligne = {
        "us": salon.get("nom_us"),
        "tour": salon.get("tour", 1),
        "regle": regle,
        "resultat": resultat,
        "valeur": valeur,
        "date": maintenant(),
        "duree_min": duree,
        # on copie les votes, sinon ils sont effacés au tour suivant
        "votes": dict(salon["votes"]),
    }
    salon.setdefault("historique", []).append(ligne)


# Seulement les tours qui ont validé une US
def us_estimees(historique):
    return [ligne for ligne in historique if ligne["resultat"] == "validé"]


# On range les tours par US : [[tour 1, tour 2 validé], [tour 1 validé], ...]
# on coupe quand une US est validée ou quand le nom de l'US change
def regrouper_par_us(historique):
    groupes = []
    groupe = []
    for ligne in historique:
        if groupe and ligne["us"] != groupe[-1]["us"]:
            groupes.append(groupe)
            groupe = []
        groupe.append(ligne)
        if ligne["resultat"] == "validé":
            groupes.append(groupe)
            groupe = []
    if groupe:
        groupes.append(groupe)
    return groupes


# Tous les joueurs qui ont voté au moins une fois, dans l'ordre alphabétique
def joueurs_de_l_historique(historique):
    joueurs = set()
    for ligne in historique:
        for joueur in ligne["votes"]:
            joueurs.add(joueur)
    return sorted(joueurs, key=str.lower)


# ---------- export ----------

def exporter_json(salon):
    sauvegarde = {
        "projet": salon["projet"],
        "createur": salon["createur"],
        "date_export": maintenant(),
        "historique": salon["historique"],
    }
    return json.dumps(sauvegarde, ensure_ascii=False, indent=2)


def exporter_excel(salon):
    historique = salon["historique"]
    joueurs = joueurs_de_l_historique(historique)
    classeur = Workbook()

    # feuille 1 : les infos de la partie
    infos = classeur.active
    infos.title = "Infos"
    infos.append(["Champ", "Valeur"])
    infos.append(["Projet", salon["projet"]])
    infos.append(["Créateur", salon["createur"]])
    infos.append(["Date d'export", maintenant()])

    # feuille 2 : une ligne par tour, une colonne par joueur
    tours = classeur.create_sheet("Historique")
    tours.append(colonnes_fixes + joueurs)
    for ligne in historique:
        debut = [ligne["us"], ligne["tour"], ligne["regle"], ligne["resultat"],
                 ligne["valeur"], ligne["date"], ligne.get("duree_min")]
        votes = [ligne["votes"].get(joueur) for joueur in joueurs]
        tours.append(debut + votes)

    # feuille 3 : juste les US estimées, plus lisible pour quelqu'un qui ouvre le fichier
    us = classeur.create_sheet("US estimées")
    us.append(["US", "Estimation retenue", "Nombre de tours", "Règle", "Durée (min)"])
    for ligne in us_estimees(historique):
        us.append([ligne["us"], ligne["valeur"], ligne["tour"], ligne["regle"], ligne.get("duree_min")])

    fichier = io.BytesIO()
    classeur.save(fichier)
    return fichier.getvalue()


# ---------- import (reprise d'une partie) ----------

# Vérifie que le fichier a la bonne structure, sinon ValueError (extension a2 du CU-01)
def verifier_sauvegarde(donnees):
    if not isinstance(donnees, dict):
        raise ValueError("Le fichier ne contient pas une sauvegarde de partie")
    for cle in ("projet", "createur", "historique"):
        if cle not in donnees:
            raise ValueError(f"Il manque « {cle} » dans le fichier")
    if not str(donnees["projet"]).strip() or not str(donnees["createur"]).strip():
        raise ValueError("Le nom du projet ou du créateur est vide")
    if not isinstance(donnees["historique"], list):
        raise ValueError("L'historique n'est pas une liste")
    for ligne in donnees["historique"]:
        if not isinstance(ligne, dict):
            raise ValueError("Une ligne de l'historique est mal formée")
        for cle in ("us", "tour", "resultat", "votes"):
            if cle not in ligne:
                raise ValueError("Une ligne de l'historique est mal formée")
        if not isinstance(ligne["votes"], dict):
            raise ValueError("Une ligne de l'historique est mal formée")


def lire_json(contenu):
    try:
        donnees = json.loads(contenu)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError("Le fichier n'est pas un JSON valide")
    verifier_sauvegarde(donnees)
    return donnees


# Une case Excel -> texte (ou None si vide)
# si quelqu'un a retouché le fichier, Excel a pu transformer "5" en 5 ou 5.0
def texte(valeur):
    if valeur is None or valeur == "":
        return None
    if isinstance(valeur, float) and valeur.is_integer():
        valeur = int(valeur)
    return str(valeur)


def lire_excel(contenu):
    try:
        classeur = load_workbook(io.BytesIO(contenu), read_only=True)
    except Exception:
        raise ValueError("Le fichier n'est pas un fichier Excel valide")
    if "Infos" not in classeur.sheetnames or "Historique" not in classeur.sheetnames:
        raise ValueError("Il manque la feuille « Infos » ou « Historique » dans le fichier")

    infos = {}
    for champ, valeur in classeur["Infos"].iter_rows(min_row=2, max_col=2, values_only=True):
        infos[champ] = valeur

    lignes = list(classeur["Historique"].iter_rows(values_only=True))
    classeur.close()
    if not lignes:
        raise ValueError("La feuille « Historique » est vide")

    entete = list(lignes[0])
    for colonne in colonnes_fixes:
        if colonne not in entete:
            raise ValueError(f"Il manque la colonne « {colonne} » dans l'historique")
    joueurs = [colonne for colonne in entete if colonne and colonne not in colonnes_fixes]

    historique = []
    for valeurs in lignes[1:]:
        ligne = dict(zip(entete, valeurs))
        # ligne vide en bas du tableau, on saute
        if ligne.get("US") is None and ligne.get("Tour") is None:
            continue

        votes = {}
        for joueur in joueurs:
            vote = texte(ligne.get(joueur))
            if vote is not None:
                votes[joueur] = vote

        try:
            numero_tour = int(ligne.get("Tour"))
        except (TypeError, ValueError):
            raise ValueError("Une ligne de l'historique est mal formée")
        duree = ligne.get("Durée (min)")

        historique.append({
            "us": texte(ligne.get("US")),
            "tour": numero_tour,
            "regle": texte(ligne.get("Règle")),
            "resultat": texte(ligne.get("Résultat")),
            "valeur": texte(ligne.get("Valeur retenue")),
            "date": texte(ligne.get("Date")),
            "duree_min": float(duree) if duree not in (None, "") else None,
            "votes": votes,
        })

    donnees = {
        "projet": texte(infos.get("Projet")) or "",
        "createur": texte(infos.get("Créateur")) or "",
        "historique": historique,
    }
    verifier_sauvegarde(donnees)
    return donnees


# Point d'entrée utilisé par l'app : on regarde l'extension du fichier
def lire_sauvegarde(nom_fichier, contenu):
    nom_fichier = nom_fichier.lower()
    if nom_fichier.endswith(".json"):
        return lire_json(contenu)
    if nom_fichier.endswith(".xlsx"):
        return lire_excel(contenu)
    raise ValueError("Format non reconnu, il faut un fichier .json ou .xlsx")