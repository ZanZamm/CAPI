import time

from fonctionnement_app import (
    creer_salon,
    rejoindre_salon,
    quitter_salon,
    voter,
    afficher_votes,
    tous_ont_vote,
    nouveau_tour,
    definir_regle_de_validation,
    regle_du_tour,
    temps_restant,
)

def test_creer_salon():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    assert code in salons
    assert salons[code]["createur"] == "Alice"
    assert salons[code]["joueurs"] == ["Alice"]

def test_rejoindre_salon_succes():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    succes = rejoindre_salon(salons, code, "Bob")
    assert succes is True
    assert "Bob" in salons[code]["joueurs"]

def test_rejoindre_salon_invalide():
    salons = {}
    creer_salon(salons, "Alice", "Projet test")
    succes = rejoindre_salon(salons, "99999", "Bob")
    assert succes is False

def test_rejoindre_salon_pas_de_doublon():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Alice")
    assert salons[code]["joueurs"].count("Alice") == 1

def test_voter_carte():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    succes = voter(salons, code, "Alice", "5")
    assert succes is True
    assert salons[code]["votes"]["Alice"] == "5"

def test_afficher_votes():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    succes = afficher_votes(salons, code)
    assert succes is True
    assert salons[code]["cartes_visibles"] is True

def test_afficher_votes_invalide():
    salons = {}
    creer_salon(salons, "Alice", "Projet test")
    succes = afficher_votes(salons, "99999")
    assert succes is False

def test_tous_ont_vote():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    assert tous_ont_vote(salons[code]) is True

def test_tous_ont_vote_invalide():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    voter(salons, code, "Alice", "5")
    assert tous_ont_vote(salons[code]) is False

def test_nouveau_tour():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    afficher_votes(salons, code)
    nouveau_tour(salons, code)
    assert salons[code]["tour"] == 2
    assert salons[code]["cartes_visibles"] is False
    assert salons[code]["resultat_tour"] is None
    assert salons[code]["valeur_resultat"] is None
    for joueur in salons[code]["joueurs"]:
        assert salons[code]["votes"][joueur] is None

def test_nouveau_tour_invalide():
    salons = {}
    creer_salon(salons, "Alice", "Projet test")
    succes = nouveau_tour(salons, "99999")
    assert succes is False

def test_definir_regle_de_validation():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    succes = definir_regle_de_validation(salons, code, "stricte", "US test")
    assert succes is True
    assert salons[code]["regle_de_validation"] == "stricte"
    assert salons[code]["tour_demarre"] is True

def test_definir_regle_de_validation_invalide():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    regle_invalide = "règle invalide"
    succes = definir_regle_de_validation(salons, code, regle_invalide, "US test")
    assert succes is False
    assert salons[code]["regle_de_validation"] is None
    assert salons[code]["tour_demarre"] is False


# Tests US-04 (règles annexes)

# fonction pour pas réécrire la même chose dans chaque test
# Alice crée le salon, les autres rejoignent, on choisit la règle.
# Le tour 1 est toujours en stricte : pour tester une autre règle, on rate
# d'abord le tour 1 (tout le monde vote "?"), puis on joue le tour 2.
def partie_terminee(regle, votes):
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    for joueur in votes:
        if joueur != "Alice":
            rejoindre_salon(salons, code, joueur)
    definir_regle_de_validation(salons, code, regle, "US test")
    if regle != "stricte":
        for joueur in votes:
            voter(salons, code, joueur, "?")
        afficher_votes(salons, code)
        nouveau_tour(salons, code)
    for joueur, carte in votes.items():
        voter(salons, code, joueur, carte)
    afficher_votes(salons, code)
    return salons[code]


# --- moyenne ---

def test_moyenne_arrondi_en_dessous():
    # (5 + 3 + 8) / 3 = 5.33 donc 5
    salon = partie_terminee("moyenne", {"Alice": "5", "Hicham": "3", "Samantha": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_moyenne_arrondi_au_dessus():
    # (5 + 7 + 8) / 3 = 6.67 donc 7
    salon = partie_terminee("moyenne", {"Alice": "5", "Hicham": "7", "Samantha": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "7"

def test_moyenne_avec_point_interrogation():
    salon = partie_terminee("moyenne", {"Alice": "5", "Hicham": "?", "Samantha": "8"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None


# --- médiane ---

def test_mediane_paire_4_et_5():
    # 3 4 5 8 -> (4 + 5) / 2 = 4.5 -> on arrondit à 4
    salon = partie_terminee("médiane", {"Alice": "5", "Hicham": "3", "Samantha": "4", "Inès": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "4"

def test_mediane_paire_5_et_6():
    # 3 5 6 8 -> 5.5 -> 5
    salon = partie_terminee("médiane", {"Alice": "5", "Hicham": "3", "Samantha": "6", "Inès": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_mediane_tombe_juste():
    # 3 5 5 8 -> 5
    salon = partie_terminee("médiane", {"Alice": "5", "Hicham": "3", "Samantha": "5", "Inès": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_mediane_impaire():
    # 3 5 8 -> celle du milieu
    salon = partie_terminee("médiane", {"Alice": "3", "Hicham": "8", "Samantha": "5"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_mediane_avec_cafe():
    salon = partie_terminee("médiane", {"Alice": "5", "Hicham": "☕", "Samantha": "8"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None


# --- majorité absolue ---

def test_majorite_absolue_ok():
    # 3 votes sur 4 pour le 5
    salon = partie_terminee("majorité absolue", {"Alice": "5", "Mathis": "5", "Yanis": "5", "Samantha": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_majorite_absolue_pas_atteinte():
    # 2 sur 4 c'est pas plus de la moitié
    salon = partie_terminee("majorité absolue", {"Alice": "5", "Mathis": "5", "Yanis": "6", "Samantha": "8"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None

def test_majorite_absolue_sur_point_interrogation():
    salon = partie_terminee("majorité absolue", {"Alice": "?", "Hicham": "?", "Inès": "?", "Yanis": "5"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None


# --- majorité relative ---

def test_majorite_relative_ok():
    salon = partie_terminee("majorité relative", {"Alice": "5", "Inès": "5", "Mathis": "6", "Hicham": "8"})
    assert salon["resultat_tour"] is True
    assert salon["valeur_resultat"] == "5"

def test_majorite_relative_que_des_votes_differents():
    salon = partie_terminee("majorité relative", {"Alice": "5", "Inès": "4", "Mathis": "6", "Hicham": "8"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None

def test_majorite_relative_egalite():
    # 2 pour le 5 et 2 pour le 8 donc personne gagne
    salon = partie_terminee("majorité relative", {"Alice": "5", "Samantha": "5", "Yanis": "8", "Hicham": "8"})
    assert salon["resultat_tour"] is False
    assert salon["valeur_resultat"] is None


# Tests du schéma des règles

def test_stricte_au_premier_tour_supprimee():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    assert definir_regle_de_validation(salons, code, "stricte au premier tour", "US test") is False

def test_toutes_les_regles_choisissables_des_le_depart():
    for regle in ("stricte", "moyenne", "médiane", "majorité absolue", "majorité relative"):
        salons = {}
        code = creer_salon(salons, "Alice", "Projet test")
        assert definir_regle_de_validation(salons, code, regle, "US test") is True
        assert salons[code]["tour_demarre"] is True

def test_premier_tour_toujours_en_stricte():
    # Règle choisie : moyenne, mais au tour 1 c'est la stricte qui s'applique
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "moyenne", "US test")
    assert regle_du_tour(salons[code]) == "stricte"
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    afficher_votes(salons, code)
    assert salons[code]["resultat_tour"] is False
    assert salons[code]["valeur_resultat"] is None

def test_premier_tour_unanime_victoire_retour_au_choix():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "moyenne", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "5")
    afficher_votes(salons, code)
    assert salons[code]["resultat_tour"] is True
    assert salons[code]["valeur_resultat"] == "5"
    nouveau_tour(salons, code)
    assert salons[code]["tour"] == 1
    assert salons[code]["regle_de_validation"] is None
    assert salons[code]["tour_demarre"] is False

def test_echec_premier_tour_passe_a_la_regle_choisie():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "moyenne", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    afficher_votes(salons, code)
    nouveau_tour(salons, code)
    assert salons[code]["tour"] == 2
    assert salons[code]["regle_de_validation"] == "moyenne"
    assert salons[code]["tour_demarre"] is True
    assert regle_du_tour(salons[code]) == "moyenne"

def test_echec_stricte_reste_en_stricte():
    salons = {}
    code = creer_salon(salons, "Alice", "Projet test")
    rejoindre_salon(salons, code, "Bob")
    definir_regle_de_validation(salons, code, "stricte", "US test")
    voter(salons, code, "Alice", "5")
    voter(salons, code, "Bob", "8")
    afficher_votes(salons, code)
    nouveau_tour(salons, code)
    assert salons[code]["tour"] == 2
    assert salons[code]["regle_de_validation"] == "stricte"
    assert salons[code]["tour_demarre"] is True
    assert regle_du_tour(salons[code]) == "stricte"

def test_echec_regle_autre_relance_avec_la_meme_regle():
    salon = partie_terminee("moyenne", {"Alice": "5", "Hicham": "?"})
    assert salon["tour"] == 2
    assert salon["resultat_tour"] is False
    salons = {"1234": salon}
    nouveau_tour(salons, "1234")
    assert salon["tour"] == 3
    assert salon["regle_de_validation"] == "moyenne"
    assert salon["tour_demarre"] is True


# Tests US-05 (paramètres de session)

# --- nom du projet ---

def test_projet_bien_enregistre():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    assert salons[code]["projet"] == "Appli CAPI"

def test_projet_vide_pas_de_salon():
    # le nom du projet est obligatoire, sans lui on ne crée rien
    salons = {}
    code = creer_salon(salons, "Hicham", "")
    assert code is None
    assert len(salons) == 0

def test_projet_juste_des_espaces():
    # "   " c'est pareil que vide pour nous
    salons = {}
    code = creer_salon(salons, "Hicham", "   ")
    assert code is None


# --- nom de l'US ---

def test_us_sans_nom_refusee():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    ok = definir_regle_de_validation(salons, code, "stricte", "")
    assert ok is False
    # le tour ne doit pas avoir démarré
    assert salons[code]["tour_demarre"] is False

def test_us_gardee_quand_on_relance():
    # le vote rate -> on revote sur la même US donc le nom reste
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    rejoindre_salon(salons, code, "Samantha")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres")
    voter(salons, code, "Hicham", "3")
    voter(salons, code, "Samantha", "8")
    afficher_votes(salons, code)
    nouveau_tour(salons, code)
    assert salons[code]["nom_us"] == "US-05 paramètres"

def test_us_videe_apres_victoire():
    # le vote passe -> on passe à l'US suivante, il faudra en ressaisir une
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    rejoindre_salon(salons, code, "Samantha")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres")
    voter(salons, code, "Hicham", "5")
    voter(salons, code, "Samantha", "5")
    afficher_votes(salons, code)
    nouveau_tour(salons, code)
    assert salons[code]["nom_us"] is None


# --- sécurité des pseudos ---

def test_voler_le_pseudo_du_createur():
    # c'est le bug qu'on avait trouvé : quelqu'un rentre "Hicham" + le code
    # et prenait la main sur le salon
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    ok = rejoindre_salon(salons, code, "Hicham")
    assert ok is False

def test_pseudo_avec_majuscules_et_espaces():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    rejoindre_salon(salons, code, "Samantha")
    # même pseudo mais écrit autrement, doit être refusé quand même
    assert rejoindre_salon(salons, code, "samantha") is False
    assert rejoindre_salon(salons, code, " SAMANTHA ") is False
    assert len(salons[code]["joueurs"]) == 2

def test_pseudo_vide():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    assert rejoindre_salon(salons, code, "") is False
    assert rejoindre_salon(salons, code, "    ") is False


# --- timer ---

def test_pas_de_timer_par_defaut():
    # le créateur n'est pas obligé d'en mettre un
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres")
    assert salons[code]["duree_timer"] is None
    assert temps_restant(salons[code]) is None

def test_timer_qui_tourne():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres", 60)
    reste = temps_restant(salons[code])
    # on vient juste de lancer donc il reste quasiment 60 s
    assert 55 <= reste <= 60

def test_timer_depasse():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres", 30)
    # on triche un peu : on fait comme si le tour avait commencé il y a 45 s
    salons[code]["debut_timer"] = time.time() - 45
    assert temps_restant(salons[code]) < 0

def test_timer_depasse_on_peut_encore_voter():
    # le timer c'est juste un indicateur, il ne bloque rien
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    definir_regle_de_validation(salons, code, "stricte", "US-05 paramètres", 30)
    salons[code]["debut_timer"] = time.time() - 100
    assert voter(salons, code, "Hicham", "8") is True


# --- départ des joueurs ---

def test_createur_part_ordre_alphabetique():
    # Samantha crée, Yanis et Inès arrivent après
    # quand Samantha part c'est Inès qui récupère (I avant Y)
    salons = {}
    code = creer_salon(salons, "Samantha", "Appli CAPI")
    rejoindre_salon(salons, code, "Yanis")
    rejoindre_salon(salons, code, "Inès")
    quitter_salon(salons, code, "Samantha")
    assert salons[code]["createur"] == "Inès"
    assert "Samantha" not in salons[code]["joueurs"]

def test_joueur_normal_part():
    # si c'est pas le créateur qui part, rien ne change pour le créateur
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    rejoindre_salon(salons, code, "Mathis")
    quitter_salon(salons, code, "Mathis")
    assert salons[code]["createur"] == "Hicham"
    assert salons[code]["joueurs"] == ["Hicham"]

def test_pseudo_libre_apres_depart():
    # Mathis part puis revient avec le même pseudo, ça doit marcher
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    rejoindre_salon(salons, code, "Mathis")
    quitter_salon(salons, code, "Mathis")
    assert rejoindre_salon(salons, code, "Mathis") is True

def test_dernier_joueur_part():
    salons = {}
    code = creer_salon(salons, "Hicham", "Appli CAPI")
    quitter_salon(salons, code, "Hicham")
    # plus personne dedans -> le salon disparaît
    assert code not in salons


# --- codes de salon ---

def test_pas_deux_fois_le_meme_code():
    # avant on pouvait tomber 2 fois sur le même code et écraser un salon
    # avec 200 salons la proba d'avoir un doublon est grosse donc bon test
    salons = {}
    for i in range(200):
        creer_salon(salons, "Hicham", "Projet " + str(i))
    assert len(salons) == 200
