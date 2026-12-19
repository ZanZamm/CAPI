import streamlit as st
from fonctionnement_app import (
    cartes,
    regles_de_validation,
    regle_du_tour,
    creer_salon,
    pseudo_deja_pris,
    rejoindre_salon,
    quitter_salon,
    definir_regle_de_validation,
    voter,
    tous_ont_vote,
    afficher_votes,
    nouveau_tour,
    temps_restant,
)

# Durées proposées pour le timer (US-05)
options_timer = {
    "Pas de timer": None,
    "30 secondes": 30,
    "1 minute": 60,
    "2 minutes": 120,
    "5 minutes": 300,
}

def formater_duree(secondes):
    return f"{secondes // 60}:{secondes % 60:02d}"

@st.cache_resource
def get_salons():
    return {}

salons = get_salons()


# Écran du salon, actualisé automatiquement toutes les 2 secondes (US-011 + US-05)
@st.fragment(run_every=2)
def ecran_salon():
    code = st.session_state.code_salon
    pseudo = st.session_state.pseudo
    salon = salons.get(code)

    # Salon supprimé ou joueur plus dans le salon -> retour à l'accueil
    if salon is None or pseudo not in salon["joueurs"]:
        st.session_state.pop("code_salon", None)
        st.rerun()

    est_createur = pseudo == salon["createur"]
    visibles = salon.get("cartes_visibles", False)
    tour = salon.get("tour", 1)
    tour_demarre = salon.get("tour_demarre", False)
    regle = salon.get("regle_de_validation", None)
    regle_appliquee = regle_du_tour(salon)
    resultat_tour = salon.get("resultat_tour")
    valeur_resultat = salon.get("valeur_resultat")
    tous_voté = tous_ont_vote(salon)

    st.title(f"Salon de jeu - Tour **{tour}**")
    st.write(f"Projet : **{salon['projet']}**")
    st.write(f"Code à partager : **{code}** | Joueur : **{pseudo}**")
    if salon.get("nom_us"):
        st.write(f"US en cours d'estimation : **{salon['nom_us']}**")
    if regle:
        st.write(f"Règle de validation : **{regle}**")
        if tour == 1 and regle != "stricte":
            st.info("Premier tour : la règle **stricte** s'applique. En cas d'échec, la règle choisie prend le relais au tour suivant.")

    # Timer : simple indicateur, en rouge une fois dépassé (US-05)
    restant = temps_restant(salon)
    if tour_demarre and not visibles and restant is not None:
        if restant >= 0:
            st.write(f"⏱️ Temps restant : **{formater_duree(restant)}**")
        else:
            st.markdown(f"⏱️ :red[**Temps dépassé de {formater_duree(-restant)}**]")
    st.write("---")

    # Nom de l'US + règle + timer, réservés au créateur de session (US-02 + US-05)
    if not tour_demarre:
        if est_createur:
            st.write("### Préparer le vote :")
            with st.form("form_regle"):
                nom_us = st.text_input("Nom de l'US à estimer :")
                regle_selectionnee = st.selectbox("Règle :", regles_de_validation)
                choix_timer = st.selectbox("Timer :", list(options_timer))
                if st.form_submit_button("Lancer le vote"):
                    if definir_regle_de_validation(salons, code, regle_selectionnee, nom_us, options_timer[choix_timer]):
                        st.rerun()
                    else:
                        st.error("Le nom de l'US est obligatoire")
        else:
            st.warning("En attente de la préparation du vote par le créateur du salon...")

    else:

        # Sélection d'une carte (US-012)
        st.write("### Choisissez votre carte :")
        colonnes = st.columns(6)
        for i, carte in enumerate(cartes):
            with colonnes[i % 6]:
                if st.button(carte, key=f"btn_{carte}"):
                    voter(salons, code, pseudo, carte)
                    st.rerun()

        mon_vote = salon["votes"].get(pseudo)
        if mon_vote is not None:
            st.info(f"Votre carte sélectionnée : **{mon_vote}**")

        st.write("---")

        # Afficher les résultats d'un tour + conditions de validité d'un tour (US-02 + US-03 + US-04)
        if visibles and resultat_tour is not None:
            if resultat_tour is True:
                if regle_appliquee == "stricte":
                    st.success(f"Résultat du tour : tous les votes sont identiques. Le tour est **valide** !! Valeur retenue : **{valeur_resultat}**")
                elif regle_appliquee == "moyenne":
                    st.success(f"Résultat du tour : moyenne calculée. Le tour est **valide** !! Valeur retenue : **{valeur_resultat}**")
                elif regle_appliquee == "médiane":
                    st.success(f"Résultat du tour : médiane calculée. Le tour est **valide** !! Valeur retenue : **{valeur_resultat}**")
                elif regle_appliquee == "majorité absolue":
                    st.success(f"Résultat du tour : majorité absolue atteinte. Le tour est **valide** !! Valeur retenue : **{valeur_resultat}**")
                elif regle_appliquee == "majorité relative":
                    st.success(f"Résultat du tour : majorité relative atteinte. Le tour est **valide** !! Valeur retenue : **{valeur_resultat}**")
            else:
                if regle_appliquee == "stricte":
                    st.error("Résultat du tour : tous les votes ne sont pas identiques. Le tour est **invalide**, relancez un nouveau tour !")
                elif regle_appliquee == "moyenne" or regle_appliquee == "médiane":
                    st.error("Résultat du tour : impossible de calculer la valeur avec une carte '?' ou '☕'. Le tour est **invalide**, relancez un nouveau tour !")
                elif regle_appliquee == "majorité absolue":
                    st.error("Résultat du tour : aucune majorité absolue (ou carte '?'/'☕' majoritaire). Le tour est **invalide**, relancez un nouveau tour !")
                elif regle_appliquee == "majorité relative":
                    st.error("Résultat du tour : aucune majorité relative (ou carte '?'/'☕' majoritaire). Le tour est **invalide**, relancez un nouveau tour !")

        # Afficher les cartes / relancer un tour, réservés au créateur de session (US-013 + US-02 + US-05)
        if est_createur:
            if not visibles:
                if not tous_voté:
                    st.warning("En attente des votes de tous les joueurs...")
                if st.button("Afficher les cartes", key="btn_afficher", disabled=not tous_voté):
                    afficher_votes(salons, code)
                    st.rerun()
            elif resultat_tour is True:
                if st.button("Lancer un nouveau tour", key="btn_relancer"):
                    nouveau_tour(salons, code)
                    st.rerun()
            else:
                choix_timer = st.selectbox("Timer pour le prochain tour :", list(options_timer), key=f"timer_tour_{tour}")
                if st.button("Relancer un tour", key="btn_relancer"):
                    nouveau_tour(salons, code, options_timer[choix_timer])
                    st.rerun()

    st.write("---")

    # Liste des joueurs + état de leur vote, avec une couronne pour le créateur (US-011 + US-05)
    st.write("### Joueurs connectés :")
    for joueur in salon["joueurs"]:
        nom_affiche = f"👑 {joueur}" if joueur == salon["createur"] else joueur
        vote_joueur = salon["votes"].get(joueur)
        if vote_joueur is not None:
            if visibles:
                st.write(f"- {nom_affiche} : **{vote_joueur}**")
            else:
                st.write(f"- {nom_affiche} : a choisi une carte")
        else:
            st.write(f"- {nom_affiche} : en attente...")

    st.write("---")
    if st.button("Quitter"):
        quitter_salon(salons, code, pseudo)
        st.session_state.pop("code_salon", None)
        st.rerun()


# Écran d'accueil (US-011 + US-05)
if "code_salon" not in st.session_state:
    st.title("Planning Poker")
    pseudo = st.text_input("Votre pseudo :").strip()
    st.write("---")

    st.write("### Créer un salon")
    projet = st.text_input("Nom du projet :")
    if st.button("Créer"):
        code = creer_salon(salons, pseudo, projet)
        if code:
            st.session_state.code_salon = code
            st.session_state.pseudo = pseudo
            st.rerun()
        else:
            st.error("Pseudo et nom du projet requis")

    st.write("### Rejoindre un salon")
    code_saisi = st.text_input("Code du salon :").strip()
    if st.button("Rejoindre"):
        if not pseudo:
            st.error("Pseudo requis")
        elif code_saisi not in salons:
            st.error("Erreur : ce code de salon n'existe pas")
        elif pseudo_deja_pris(salons[code_saisi], pseudo):
            st.error("Ce pseudo est déjà utilisé dans ce salon, choisissez-en un autre")
        elif rejoindre_salon(salons, code_saisi, pseudo):
            st.session_state.code_salon = code_saisi
            st.session_state.pseudo = pseudo
            st.rerun()

# Écran du salon (US-011)
else:
    ecran_salon()
