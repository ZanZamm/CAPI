# CAPI — Planning Poker

Application web de Planning Poker développée en Python et Streamlit dans le cadre du sujet CAPI (Conception agile, M1-INFO, binôme **B3-1** : **Hicham Belghachem** et **Samantha Schneibel**).

## Architecture du dépôt

- **src/app.py** : Interface Streamlit (accueil, reprise de partie, onglets Vote / Statistiques / Mes statistiques, bandeau latéral et exports).
- **src/fonctionnement_app.py** : Logique métier (salons, votes, pause café, timer, calcul des règles de validation et transitions de tours).
- **src/historique.py** : Persistance et exports/imports JSON et Excel (`openpyxl`), regroupement par US et calcul des durées.
- **src/aide_decision.py** : Indicateurs statistiques du tour, du projet et personnels (moyenne, médiane, consensus, intervalles, graphiques).
- **tests/tests_unitaires.py** : Suite de tests unitaires `pytest` vérifiant les règles et critères d'acceptation (DoD).
- **requirements.txt** : Dépendances Python nécessaires à l'exécution de l'application et des tests.

## Installation et lancement

### Prérequis
- **Git** (pour cloner le dépôt)
- **Python** `>= 3.10` (avec `pip`)

### Commandes sur une machine neuve

```bash

# 1. Cloner le repo
git clone https://github.com/ZanZamm/CAPI
cd CAPI

# 2. Vérifier l'installation de python et ses mises à jour
python -m pip install --upgrade pip

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'app en local*
python -m streamlit run app.py

# 5. lancer les tests unitaires en local
python -m streamlit run tests/tests_unitaires.py

```
## Format des fichiers JSON

### Fichiers JSON d'exemple
Des exemples de fichiers (backlog, sauvegarde et export final) sont disponibles dans le dossier [`exemples/`](./exemples/).

### Règles implémentées et sélection
- **Règles disponibles** : `stricte`, `moyenne` (arrondi : inférieur ou égal à `x.5` vers le bas, supérieur vers le haut), `médiane` (même règle d'arrondi), `majorité absolue`, `majorité relative`.
- **Cartes spéciales** : `?` et `☕` invalident le calcul chiffré ; si tous les joueurs votent `☕`, la partie passe en pause et invite à sauvegarder.
- **Comment les choisir** : au **tour 1**, la règle `stricte` est appliquée par défaut ; le créateur saisit le nom de l'US, choisit la règle cible et le timer éventuel dans l'onglet **Vote** (`Préparer le vote`). En cas d'échec, la règle choisie prend le relais dès le tour 2.

## Documentation

La documentation générée (notamment les décisions d'architecture) se trouve dans le dossier [`docs/adr/`](./docs/adr/).

## Choix et limites

Sauvegarde et reprise manuelles : l'export JSON/Excel couvre bien la pause café et la reprise de session, mais reste sensible aux retouches manuelles dans Excel (colonnes, types, durées).

Règle stricte au tour 1 : force un premier alignement avant d'autoriser moyenne, médiane ou majorités, au prix d'un tour supplémentaire si l'équipe diverge d'emblée.

Statistiques d'aide à la décision : excluent ? et ☕ et n'affichent certains intervalles qu'à partir d'un seuil minimal de votes ou d'US.

Périmètre des fichiers : l'import de backlog JSON n'est pas encore intégré directement au flux de création de salon.