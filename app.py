import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.ticker import MaxNLocator

import aide_decision as aide
from fonctionnement_app import (
    cartes,
    regles_de_validation,
    regle_du_tour,
    creer_salon,
    pseudo_deja_pris,
    rejoindre_salon,
    anciens_joueurs_libres,
    quitter_salon,
    definir_regle_de_validation,
    voter,
    tous_ont_vote,
    afficher_votes,
    reprendre_apres_pause,
    nouveau_tour,
    temps_restant,
)
from historique import exporter_json, exporter_excel, lire_sauvegarde, us_estimees

# toute la largeur de l'écran pour profiter des bords (US-06)
st.set_page_config(page_title="Planning Poker", page_icon="🃏", layout="wide")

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


# ---------- graphiques avec matplotlib (US-06) ----------

# Diagramme en barres. lignes = [{"Carte": "5", "Effectif": 2}, ...]
# ordre : pour remettre les barres dans l'ordre du jeu de cartes
def graphique_barres(lignes, colonne_x, colonne_y, titre, titre_x, titre_y, ordre=None):
    if not lignes:
        return
    if ordre:
        lignes = sorted(lignes, key=lambda ligne: ordre.index(ligne[colonne_x]))

    etiquettes = [str(ligne[colonne_x]) for ligne in lignes]
    hauteurs = np.array([ligne[colonne_y] for ligne in lignes])
    positions = np.arange(len(etiquettes))

    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar(positions, hauteurs, color="#4C78A8")
    ax.set_xticks(positions)
    ax.set_xticklabels(etiquettes)
    if len(etiquettes) > 5:
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    ax.set_title(titre)
    ax.set_xlabel(titre_x)
    ax.set_ylabel(titre_y)
    # on ne compte que des nombres entiers (joueurs, US, cartes d'écart)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(axis="y", alpha=0.3)
    # pour le graphique des écarts perso qui peut descendre sous zéro
    if hauteurs.min() < 0:
        ax.axhline(0, color="black", linewidth=0.8)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)  # sinon les figures s'accumulent avec l'actualisation toutes les 2 s


# Courbes min / médiane / max à chaque tour de l'US en cours
def graphique_dispersion(lignes):
    tours = np.array([ligne["Tour"] for ligne in lignes])

    fig, ax = plt.subplots(figsize=(7, 3.5))
    for indicateur in ("Minimum", "Médiane", "Maximum"):
        valeurs = np.array([ligne[indicateur] for ligne in lignes])
        ax.plot(tours, valeurs, marker="o", label=indicateur)
    ax.set_xticks(tours)
    ax.set_title("Évolution de la dispersion des votes au fil des tours")
    ax.set_xlabel("Tour de vote")
    ax.set_ylabel("Valeur du vote (en points)")
    ax.legend(title="Indicateur")
    ax.grid(alpha=0.3)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# ---------- bandeau de gauche : joueurs, historique, sauvegarde (US-06) ----------

@st.fragment(run_every=2)
def bandeau_lateral():
    code = st.session_state.get("code_salon")
    pseudo = st.session_state.get("pseudo")
    salon = salons.get(code)
    if salon is None:
        return

    st.header(salon["projet"])
    st.write(f"Code à partager : **{code}**")

    # Liste des joueurs + état de leur vote, avec une couronne pour le créateur (US-011 + US-05)
    st.write("**Joueurs connectés**")
    for joueur in salon["joueurs"]:
        nom_affiche = f"👑 {joueur}" if joueur == salon["createur"] else joueur
        vote_joueur = salon["votes"].get(joueur)
        if vote_joueur is None:
            st.write(f"- {nom_affiche} : en attente...")
        elif salon["cartes_visibles"]:
            st.write(f"- {nom_affiche} : **{vote_joueur}**")
        else:
            st.write(f"- {nom_affiche} : a choisi une carte")

    st.divider()
    st.subheader("Historique")
    estimees = us_estimees(salon["historique"])
    if not estimees:
        st.caption("Aucune US estimée pour l'instant.")
    for ligne in reversed(estimees):
        st.write(f"**{ligne['us']}** : {ligne['valeur']} pts · {ligne['tour']} tour(s)")

    # Téléchargement réservé au créateur (US-06)
    if pseudo == salon["createur"]:
        st.divider()
        st.subheader("Sauvegarde")
        if salon["tour_demarre"] and not salon["cartes_visibles"]:
            st.caption("⚠️ Le tour en cours n'est pas dans le fichier : un tour entre dans l'historique seulement quand les cartes sont révélées.")
        nom_fichier = salon["projet"].replace(" ", "_")
        st.download_button(
            "Télécharger en JSON",
            data=exporter_json(salon),
            file_name=f"{nom_fichier}.json",
            mime="application/json",
            key="telecharger_json",
        )
        st.download_button(
            "Télécharger en Excel",
            data=exporter_excel(salon),
            file_name=f"{nom_fichier}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="telecharger_excel",
        )

    st.divider()
    if st.button("Quitter le salon", key="btn_quitter"):
        quitter_salon(salons, code, pseudo)
        st.session_state.pop("code_salon", None)
        st.rerun()


# ---------- onglet Vote ----------

def onglet_vote(salon, code, pseudo):
    est_createur = pseudo == salon["createur"]
    visibles = salon.get("cartes_visibles", False)
    en_pause = salon.get("en_pause", False)
    tour = salon.get("tour", 1)
    regle_appliquee = regle_du_tour(salon)
    resultat_tour = salon.get("resultat_tour")
    valeur_resultat = salon.get("valeur_resultat")
    tous_voté = tous_ont_vote(salon)

    # Nom de l'US + règle + timer, réservés au créateur de session (US-02 + US-05)
    if not salon.get("tour_demarre", False):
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
        return

    # Sélection d'une carte (US-012), bloquée une fois les cartes révélées (US-06)
    st.write("### Choisissez votre carte :")
    colonnes = st.columns(6)
    for i, carte in enumerate(cartes):
        with colonnes[i % 6]:
            if st.button(carte, key=f"btn_{carte}", disabled=visibles or en_pause):
                voter(salons, code, pseudo, carte)
                st.rerun()

    mon_vote = salon["votes"].get(pseudo)
    if mon_vote is not None:
        st.info(f"Votre carte sélectionnée : **{mon_vote}**")

    st.write("---")

    # Pause café : tout le monde a joué ☕ (US-06)
    if en_pause:
        st.warning("☕ Tout le monde a joué la carte café : la partie est en pause. Pensez à télécharger la sauvegarde dans le bandeau de gauche.")
        if est_createur:
            if st.button("Reprendre le vote", key="btn_reprendre"):
                reprendre_apres_pause(salons, code)
                st.rerun()
        else:
            st.info("En attente du créateur pour reprendre le vote...")
        return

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
        st.caption("📊 Les statistiques de ce tour sont dans l'onglet Statistiques.")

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


# ---------- onglet Statistiques (US-06) ----------

def stats_du_tour(salon):
    votes = salon["votes"]
    # le tour qu'on vient de révéler est déjà dans l'historique, on l'enlève pour comparer aux autres
    historique_avant = salon["historique"][:-1]

    nb_interrogations = list(votes.values()).count("?")
    if nb_interrogations > 0:
        st.warning(f"{nb_interrogations} joueur(s) ont voté « ? » : l'US n'est peut-être pas assez claire, prenez le temps de la reformuler.")

    resume = aide.resume_des_votes(votes)
    if resume is None:
        st.write("Aucun vote chiffré sur ce tour, pas de statistiques possibles.")
        return

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Minimum", resume["minimum"])
    col2.metric("Maximum", resume["maximum"])
    col3.metric("Moyenne arithmétique", resume["moyenne"])
    col4.metric("Médiane", resume["mediane"])
    st.caption("Calculés sur les votes chiffrés uniquement (« ? » et « ☕ » exclus). La médiane est la valeur du milieu : "
               "contrairement à la moyenne, elle est peu sensible à un vote extrême.")

    col1, col2 = st.columns(2)
    col1.metric("Indice de consensus", f"{aide.indice_de_consensus(votes)} %")
    col1.caption("Part maximale des votes regroupés sur trois cartes consécutives du jeu. 100 % = tout le monde est d'accord à une carte près.")
    col2.metric("Étendue en nombre de cartes", aide.ecart_en_cartes(votes))
    col2.caption("Nombre de cartes qui séparent le vote le plus bas du vote le plus haut.")

    extremes = aide.votes_extremes(votes)
    if extremes:
        st.info(
            f"Vote le plus bas : **{extremes['bas']}** ({', '.join(extremes['joueurs_bas'])}) · "
            f"vote le plus haut : **{extremes['haut']}** ({', '.join(extremes['joueurs_haut'])}). "
            "Ce sont eux qui ont le plus d'informations à partager : laissez-les expliquer leur choix avant de revoter."
        )

    # Intervalle A : un vote isolé tire la moyenne vers le haut
    intervalle = aide.intervalle_du_tour(votes)
    if intervalle:
        isoles = ", ".join(f"{carte} ({joueur})" for joueur, carte in intervalle["isoles"].items())
        st.warning(
            f"Intervalle de votes plausible : **{intervalle['bas']} à {intervalle['haut']} points**. "
            f"La moyenne ({resume['moyenne']}) est tirée vers le haut par un vote isolé : {isoles}."
        )
    elif resume["nb_votes"] < aide.nb_votes_minimum:
        st.caption(f"L'intervalle de votes plausible s'affiche à partir de {aide.nb_votes_minimum} votes chiffrés.")

    # Intervalle B : plus haut que d'habitude sur ce projet
    habitudes = aide.au_dessus_des_habitudes(historique_avant, votes)
    if habitudes:
        st.warning(
            f"Sur ce projet, la moitié centrale des US est estimée entre **{habitudes['bas']} et {habitudes['haut']} points** "
            f"(intervalle interquartile sur {habitudes['nb_us']} US). Ce tour est au-dessus : "
            "cette US est-elle vraiment plus grosse que d'habitude, ou faut-il la découper ?"
        )

    if salon.get("resultat_tour") is True:
        autres = aide.us_de_meme_valeur(historique_avant, salon["valeur_resultat"])
        if autres:
            st.write(f"Déjà estimées à **{salon['valeur_resultat']} points** : {', '.join(autres)}. Est-ce bien comparable ?")

    graphique_barres(
        aide.decompte_par_carte(votes), "Carte", "Effectif",
        titre="Distribution des votes du tour",
        titre_x="Carte jouée", titre_y="Effectif (nombre de joueurs)",
        ordre=cartes,
    )


def stats_du_projet(historique):
    bilan = aide.bilan_du_projet(historique)
    if bilan["nb_us"] == 0:
        st.info("Aucune US estimée pour l'instant.")
        return

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("US estimées", bilan["nb_us"])
    col2.metric("Total des points estimés", bilan["total_points"])
    col3.metric("Nombre moyen de tours par US", bilan["tours_moyens"])
    col4.metric("Durée moyenne d'estimation", f"{bilan['duree_moyenne']} min" if bilan["duree_moyenne"] is not None else "—")

    plage = aide.intervalle_du_projet(historique)
    if plage:
        st.write(f"Intervalle interquartile des estimations : la moitié centrale des US est estimée entre "
                 f"**{plage['bas']} et {plage['haut']} points**.")
    else:
        st.caption(f"L'intervalle habituel des estimations s'affiche à partir de {aide.nb_us_minimum} US estimées.")

    graphique_barres(
        aide.repartition_des_estimations(historique), "Estimation", "Nombre",
        titre="Distribution des estimations retenues sur le projet",
        titre_x="Estimation retenue (points)", titre_y="Nombre d'US",
        ordre=aide.cartes_chiffrees,
    )

    difficiles = aide.us_difficiles(historique)
    if difficiles:
        st.write("**US qui ont demandé 3 tours ou plus** (souvent mal comprises ou trop grosses) :")
        for ligne in difficiles:
            st.write(f"- {ligne['us']} : {ligne['tour']} tours, estimée à {ligne['valeur']} points")


def onglet_statistiques(salon):
    historique = salon["historique"]

    st.subheader("Tour en cours")
    if not salon["cartes_visibles"] or salon.get("en_pause"):
        st.info("Les statistiques du tour s'affichent une fois les cartes révélées, pour ne pas influencer les votes.")
    else:
        stats_du_tour(salon)

    nom_us = salon.get("nom_us")
    if nom_us:
        dispersion = aide.dispersion_par_tour(historique, nom_us)
        if len(dispersion) >= 2:
            st.subheader(f"US en cours : {nom_us}")
            graphique_dispersion(dispersion)
            st.caption("Plus les courbes du minimum et du maximum se rapprochent, plus l'équipe converge vers une même estimation.")
            avant, maintenant = aide.evolution_du_desaccord(historique, nom_us)
            if maintenant < avant:
                st.success(f"Les votes se rapprochent : étendue de {avant} carte(s) au tour précédent, {maintenant} maintenant.")
            elif maintenant > avant:
                st.warning(f"Les votes s'éloignent : étendue de {avant} carte(s) au tour précédent, {maintenant} maintenant.")

    st.subheader("Projet")
    stats_du_projet(historique)


# ---------- onglet Mes statistiques (US-06) ----------

def onglet_mes_statistiques(salon, pseudo):
    st.caption("🔒 Ces statistiques ne sont visibles que par toi.")
    stats = aide.stats_personnelles(salon["historique"], pseudo)
    if stats is None:
        st.info("Tes statistiques apparaîtront après la première US estimée à laquelle tu as participé.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("US estimées avec toi", stats["nb_us"])
    col2.metric("Écart moyen du premier vote", f"{stats['ecart_moyen']:+} carte(s)")
    col3.metric("Taux de concordance", f"{stats['taux_concordance']} %")
    col1, col2, col3 = st.columns(3)
    col1.metric("Tours joués", stats["nb_tours"])
    col2.metric("Fréquence des votes extrêmes", f"{stats['taux_extremes']} %")
    if stats["taux_rapprochement"] is not None:
        col3.metric("Taux de rapprochement de la médiane", f"{stats['taux_rapprochement']} %")
    else:
        col3.metric("Taux de rapprochement de la médiane", "—")

    with st.expander("Comment lire ces chiffres ?"):
        st.write("- **Écart moyen du premier vote** : nombre de cartes entre ton premier vote et l'estimation finale, en moyenne. "
                 "Négatif = tu votes en dessous, positif = au-dessus.")
        st.write("- **Taux de concordance** : part des US où ton dernier vote est égal à l'estimation retenue.")
        st.write("- **Fréquence des votes extrêmes** : part des tours où tu as eu le vote le plus bas ou le plus haut.")
        st.write("- **Taux de rapprochement de la médiane** : sur les US votées en plusieurs tours, part de celles où "
                 "tu t'es rapproché de la médiane du groupe entre ton premier et ton dernier vote.")

    if stats["ecart_moyen"] < -0.5:
        st.write("En général, ton premier vote est **en dessous** de l'estimation finale : tu as tendance à sous-estimer.")
    elif stats["ecart_moyen"] > 0.5:
        st.write("En général, ton premier vote est **au-dessus** de l'estimation finale : tu as tendance à surestimer.")
    else:
        st.write("En général, ton premier vote est **proche** de l'estimation finale.")

    graphique_barres(
        stats["ecarts_par_us"], "US", "Ecart",
        titre="Écart entre ton premier vote et l'estimation retenue, par US",
        titre_x="US estimée", titre_y="Écart (en nombre de cartes)",
    )
    st.caption("Barre sous zéro : ton premier vote était plus bas que l'estimation finale. Barre au-dessus : plus haut.")


# ---------- écran du salon, actualisé toutes les 2 secondes (US-011 + US-05 + US-06) ----------

@st.fragment(run_every=2)
def ecran_salon():
    code = st.session_state.code_salon
    pseudo = st.session_state.pseudo
    salon = salons.get(code)

    # Salon supprimé ou joueur plus dans le salon -> retour à l'accueil
    if salon is None or pseudo not in salon["joueurs"]:
        st.session_state.pop("code_salon", None)
        st.rerun()

    tour = salon.get("tour", 1)
    regle = salon.get("regle_de_validation", None)

    st.title(f"Salon de jeu - Tour **{tour}**")
    st.write(f"Joueur : **{pseudo}**")
    if salon.get("nom_us"):
        st.write(f"US en cours d'estimation : **{salon['nom_us']}**")
    if regle:
        st.write(f"Règle de validation : **{regle}**")
        if tour == 1 and regle != "stricte":
            st.info("Premier tour : la règle **stricte** s'applique. En cas d'échec, la règle choisie prend le relais au tour suivant.")

    # Timer : simple indicateur, en rouge une fois dépassé (US-05)
    restant = temps_restant(salon)
    if salon.get("tour_demarre") and not salon.get("cartes_visibles") and restant is not None:
        if restant >= 0:
            st.write(f"⏱️ Temps restant : **{formater_duree(restant)}**")
        else:
            st.markdown(f"⏱️ :red[**Temps dépassé de {formater_duree(-restant)}**]")

    vote, statistiques, mes_stats = st.tabs(["🃏 Vote", "📊 Statistiques", "👤 Mes statistiques"])
    with vote:
        onglet_vote(salon, code, pseudo)
    with statistiques:
        onglet_statistiques(salon)
    with mes_stats:
        onglet_mes_statistiques(salon, pseudo)


# ---------- écran d'accueil (US-011 + US-05 + US-06) ----------

if "code_salon" not in st.session_state:
    st.title("Planning Poker")
    creer, rejoindre = st.columns(2)

    with creer:
        st.write("### Créer un salon")
        # Reprise d'une partie sauvegardée (US-06)
        fichier = st.file_uploader("Reprendre une partie (facultatif) :", type=["json", "xlsx"])
        sauvegarde = None
        if fichier is not None:
            try:
                sauvegarde = lire_sauvegarde(fichier.name, fichier.getvalue())
                st.success(f"Partie retrouvée : {len(us_estimees(sauvegarde['historique']))} US déjà estimées.")
            except ValueError as erreur:
                st.error(f"{erreur}. Merci de charger un fichier de sauvegarde valide.")

        if sauvegarde:
            # on reprend avec le nom du créateur et le projet de la sauvegarde
            pseudo_createur = sauvegarde["createur"]
            projet = sauvegarde["projet"]
            st.text_input("Votre pseudo :", value=pseudo_createur, disabled=True, key="pseudo_reprise")
            st.text_input("Nom du projet :", value=projet, disabled=True, key="projet_reprise")
        else:
            pseudo_createur = st.text_input("Votre pseudo :", key="pseudo_createur").strip()
            projet = st.text_input("Nom du projet :")

        if st.button("Créer"):
            historique = sauvegarde["historique"] if sauvegarde else None
            code = creer_salon(salons, pseudo_createur, projet, historique)
            if code:
                st.session_state.code_salon = code
                st.session_state.pseudo = pseudo_createur
                st.rerun()
            else:
                st.error("Pseudo et nom du projet requis")

    with rejoindre:
        st.write("### Rejoindre un salon")
        code_saisi = st.text_input("Code du salon :").strip()

        # Partie reprise : on peut reprendre son ancien nom pour retrouver ses stats (US-06)
        salon_vise = salons.get(code_saisi)
        anciens = anciens_joueurs_libres(salon_vise) if salon_vise else []
        choix = "Nouveau nom"
        if anciens:
            choix = st.radio("Cette partie a été reprise d'une sauvegarde :", ["Reprendre mon ancien nom", "Nouveau nom"], horizontal=True)
        if choix == "Reprendre mon ancien nom":
            pseudo = st.selectbox("Ton ancien nom :", anciens)
            st.caption("Tu retrouveras tes statistiques personnelles.")
        else:
            pseudo = st.text_input("Votre pseudo :", key="pseudo_joueur").strip()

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

# Écran du salon : bandeau à gauche + partie centrale (US-011 + US-06)
else:
    with st.sidebar:
        bandeau_lateral()
    ecran_salon()
