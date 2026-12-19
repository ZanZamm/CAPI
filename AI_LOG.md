# AI_LOG.md : journal d'usage de l'IA

> À placer à la racine du dépôt. À remplir **au fil de l'eau**, pas en fin de projet. Une entrée par tâche (pas par message), en 5 lignes.
> Rappel : l'IA est autorisée pour le **code de production** et la **configuration d'outils** uniquement. Qui a fait la demande, les fichiers touchés et les commits se retrouvent dans l'historique Git : ne les recopiez pas.

## Outils utilisés (à remplir une fois)

| Outil | Modèle (si connu) | Mode (autocomplétion, chat, agent) |
|---|---|---|
| Gemini | Argon | chat |
| Claude | Opus | chat |

Fichier d'instructions pour agent versionné (`CLAUDE.md`, `AGENTS.md`...) : <oui : chemin / non>

## Entrées

### AAAA-MM-JJ : <tâche en une ligne> (US-xx)

- **Demande (résumé fidèle)** : <ce que vous avez demandé, avec le contexte fourni : fichiers, tests...>
- **Résultat** : <accepté tel quel / modifié / rejeté>
- **Ce que nous avons vérifié** : <tests lancés, lecture ligne à ligne, essai manuel...>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Savoir s'il est possible de créer un planning poker via streamlit et de publier l'app (gratuitement) de sorte qu'on puisse jouer en ligne> (US-011)

- **Demande (résumé fidèle)** : <Savoir s'il est possible de créer un planning poker via streamlit et de publier l'app (gratuitement) de sorte qu'on puisse jouer en ligne>
- **Résultat** : <possible de developper la solution sur streamlit avec l'exigence de la gestion de plusieurs utilisateurs simultané>
- **Ce que nous avons vérifié** : <nous avons tester en créant un salon test pour nous en assurer>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Ecriture fonction de création de salon de planning poker> (US-011)

- **Demande (résumé fidèle)** : <Ecrire une creer_salon(salons, pseudo)` prenant un dictionnaire et un pseudo en paramètres, qui génère un code à 4 chiffres entre 1000 et 9999, stocke {"createur": pseudo, "joueurs": [pseudo]}> 
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Ecriture fonction d'ajout d'un joueur dans un salon existant> (US-011)

- **Demande (résumé fidèle)** : <Ecrire la fonction rejoindre_salon(salons, code, pseudo) qui vérifie si "code" existe dans le dictionnaire "salons", ajoute "pseudo" une liste salons[code]["joueurs"] uniquement s'il n'est pas déjà présent>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Mise en place du système de gestion simultané sur le futur serveur streamlit> (US-011)

- **Demande (résumé fidèle)** : <Après avoir demander comment pouvoir gérer la gestion de plusieurs joueurs en simultané, nous avons un exemple de code puis nous avons adapter avec l'IA le squelette de code à notre besoin>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Ecran d'accueil Streamlit avec formulaires de création et connexion> (US-011)

- **Demande (résumé fidèle)** : <Utilisation des fonction de "fonctionnement_app.py" avec la demande du pseudo, création de salon (nous avons adapté le code manuellement et en rapportant différentes erreurs...)>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Ecran du salon de jeu et liste des joueurs connectés> (US-011)

- **Demande (résumé fidèle)** : <Après la création de session, après avoir demander comment rafraichir la page avec les joueurs s'ajoutant à la session, puis nous avons demander à avoir le code de session, un bouton actualiser et pouvoir quitter la session>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-08 : <Aide à l'utilisation de bibliothèque des tests unitaires> (US-011)

- **Demande (résumé fidèle)** : <Aide sur l'utilisation de pytest, assert... Sur des exemples, nous avons ensuite coder l'ensemble des tests à partir de la base fourni par l'IA>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-11-16 : <Fonction de vote et sélection de carte> (US-012)

- **Demande (résumé fidèle)** : <Ajouter une liste de carte et une fonction voter(salons, code, pseudo, carte) et met les données dans un dictionnaire "votes" et intégrer du coup les boutons pour les votes de chaque cartes (streamlit)>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Test manuel avec deux joueurs pour vérifier l'enregistrement du vote>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Fonctions d'arrondi et de comptage des votes> (US-04)

- **Demande (résumé fidèle)** : <Ecrire une fonction arrondir_valeur qui arrondi à l'inférieur jusqu'à x,5 compris et au supérieur au dessus, et une fonction compter_votes qui retourne un dictionnaire avec le nombre de votes pour chaque carte>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Calcul de la valeur retenue selon la règle choisie (moyenne, médiane, majorité absolue, majorité relative)> (US-04)

- **Demande (résumé fidèle)** : <Compléter les règles qui étaient en commentaire dans resultat_tour en créant une fonction calculer_valeur_resultat qui renvoie la valeur retenue ou None si le tour est invalide (carte "?" ou "☕", pas de majorité, égalité...)>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <nous avons ajouté "valeur_resultat" dans le salon pour pouvoir l'afficher dans l'app>

### 2026-12-19 : <Affichage du résultat du tour selon la règle dans streamlit> (US-04)

- **Demande (résumé fidèle)** : <Afficher un message différent selon la règle et si le tour est valide ou non, avec la valeur retenue>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Test manuel avec plusieurs joueurs sur chaque règle>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Tests unitaires des règles annexes> (US-04)

- **Demande (résumé fidèle)** : <Aide pour faire une fonction partie_terminee pour pas réécrire la même chose dans chaque test, puis nous avons écrit les tests pour la moyenne, la médiane et les majorités>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et lancement de pytest>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Mise en conformité des règles avec notre schéma> (US-02)

- **Demande (résumé fidèle)** : <Nous avons fourni notre schéma des règles avec les fichiers app, fonctionnement et tests (V1 et version modifiée) pour que le code respecte le schéma sans créer de conflit sur github>
- **Résultat** : <rejeté>
- **Ce que nous avons vérifié** : <Lecture du code généré>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <l'IA avait mal compris le schéma, elle gardait "stricte au premier tour" et bloquait les autres règles au tour 1, nous avons donc réexpliqué le schéma>

### 2026-12-19 : <Premier tour forcément en stricte et suppression de "stricte au premier tour"> (US-02)

- **Demande (résumé fidèle)** : <Après avoir réexpliqué que toutes les règles peuvent être choisies dès le début mais que le premier tour se fait toujours en stricte, retirer "stricte au premier tour" et adapter les trois fichiers (fonction regle_du_tour, nouveau_tour...)>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Adaptation des tests unitaires au schéma> (US-02)

- **Demande (résumé fidèle)** : <Adapter partie_terminee pour rater le premier tour avant de tester une autre règle et ajouter les tests du schéma (victoire, échec, règle stricte...)>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et lancement de pytest>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Relecture des trois fichiers avant le push> (US-02)

- **Demande (résumé fidèle)** : <Demander si les fichiers app, fonctionnement et tests étaient bons avant de les push>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture des remarques de l'IA>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <l'IA a signalé l'unanimité sur "☕" et les codes de salon en double, nous l'avons noté pour plus tard>

### 2026-12-19 : <Réflexion sur le contenu des paramètres de session> (US-05)

- **Demande (résumé fidèle)** : <Nous avons donné à l'IA notre liste de besoins pour l'US-05 (nom du projet, nom de l'US, sécurité sur les pseudos, actualisation automatique, timer) en lui demandant de reformuler ce qu'elle comprenait et de proposer des idées en plus>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Relecture des propositions avant de coder>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <Nous avons gardé la couronne pour le créateur et la vérification des codes de salon déjà pris. Nous avons rejeté le bouton pour exclure un joueur et l'historique des votes pour l'instant (l'historique sera fait avec l'US-06). Pour le timer nous avons préféré un simple indicateur plutôt que de bloquer les votes>

### 2026-12-19 : <Nom du projet obligatoire et code de salon unique> (US-05)

- **Demande (résumé fidèle)** : <Ajouter un champ nom du projet obligatoire à la création du salon, l'afficher dans le salon et le stocker pour l'historisation plus tard. Empêcher aussi qu'un nouveau salon prenne le code d'un salon déjà existant>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Nom de l'US obligatoire avant chaque vote> (US-05)

- **Demande (résumé fidèle)** : <Demander au créateur le nom de l'US à estimer en même temps que le choix de la règle, le garder si le tour est relancé et le vider quand on passe à une nouvelle US>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Sécurité des pseudos et départ du créateur> (US-05)

- **Demande (résumé fidèle)** : <Pendant nos tests nous avons vu qu'en entrant le pseudo d'un autre joueur et le même code on pouvait prendre sa place (même celle du créateur). Nous avons demandé à bloquer les pseudos identiques, puis à libérer le pseudo quand un joueur quitte et à passer le rôle de créateur au joueur suivant dans l'ordre alphabétique>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <Au départ seuls les pseudos identiques étaient bloqués, nous avons fait ignorer les majuscules et les espaces ("Alice" et "alice ") et supprimer le salon quand le dernier joueur part>

### 2026-12-19 : <Actualisation automatique du salon> (US-05)

- **Demande (résumé fidèle)** : <Demander comment actualiser la page de chaque joueur automatiquement sans faire planter streamlit, l'IA nous a proposé st.fragment qui rafraîchit seulement le salon toutes les 2 secondes>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Test manuel avec deux joueurs sur deux navigateurs>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <Nous avons retiré le bouton actualiser qui ne servait plus et mis le choix de la règle dans un formulaire pour que le nom de l'US ne s'efface pas pendant la saisie>

### 2026-12-19 : <Timer indicatif et couronne du créateur> (US-05)

- **Demande (résumé fidèle)** : <Ajouter un timer au choix du créateur pour chaque tour (ou aucun), qui passe en rouge quand le temps est dépassé sans bloquer les votes, et afficher une couronne à côté du créateur dans la liste des joueurs>
- **Résultat** : <accepté tel quel>
- **Ce que nous avons vérifié** : <Lecture du code généré et test>
- **Ce que nous avons changé ou rejeté, et pourquoi** :

### 2026-12-19 : <Mise à jour des tests unitaires pour l'US-05> (US-05)

- **Demande (résumé fidèle)** : <Adapter les anciens tests aux nouveaux paramètres (nom du projet, nom de l'US) et ajouter des tests sur les pseudos, le départ du créateur, le code de salon unique et le timer>
- **Résultat** : <modifié>
- **Ce que nous avons vérifié** : <Lancement de pytest>
- **Ce que nous avons changé ou rejeté, et pourquoi** : <Nous avons dû comprendre monkeypatch pour forcer le tirage du code de salon dans le test>

## Bilan (à compléter en séance 4, 3 lignes)

- Nombre d'entrées et de propositions rejetées ou corrigées :
- Tâches où l'IA a fait gagner du temps :
- Tâches où l'IA a fait perdre du temps :
