# Rétrospective

## Partie A : rétrospective de sprint (séance 3, une demi-page)

### Faits

| US prévues | US terminées | Points prévus | Points réalisés (vélocité) |
|---|---|---|---|
| 8 (`US-011`, `US-012`, `US-013`, `US-02`, `US-03`, `US-04`, `US-05`, `US-06`) | 8 | 88 points (`20 + 5 + 5 + 1 + 2 + 2 + 13 + 40`) | 88 points |

### Start / Stop / Continue

Chacun écrit **seul 1 idée par colonne**, puis mise en commun.

| Start (commencer à faire) | Stop (arrêter de faire) | Continue (continuer à faire) |
|---|---|---|
Trancher explicitement pour les cas limites (arrondis, égalités, cartes `?` et `☕`) | Rédiger des tables de décision | Séparer proprement la logique métier (`fonctionnement_app.py`), la persistance (`historique.py`), l'aide à la décision (`aide_decision.py`) et l'UI (`app.py`) |

### Actions pour le sprint suivant (2 maximum)

| # | Action concrète et vérifiable | Comment saura-t-on qu'elle a été faite ? |
|---|---|---|
| 1 | Relire systématiquement les documents de rendu (`R0`, `R1`, `R2`) et les critères d'acceptation avant de coder ou de commiter | Zéro incohérence entre les IDs d'US, les valeurs attendues de la table de décision et les tests unitaires dans `tests_unitaires.py` |
| 2 | | |

---

## Partie B : rétrospective de fin de projet (séance 4, 3 questions)

### 1. Estimation et réalité (3 US)

| US | Estimation (points) | Temps réel passé | Commentaire |
|---|---|---|---|
| **US-02** (règle stricte) | 1 | Faible | Fidèle à l'estimation | ras |
| **US-04** (règles annexes) | 2 | Modéré | Sous-estimée en difficulté | Il a fallu trancher les arrondis (`x,5`), les ex-aequo et l'exclusion des cartes `?` et `☕`. |
| **US-06** (sauvegarde JSON/Excel, historique, statistiques) | 40 | Élevé | Fidèle à l'estimation | ras |

Conclusion sur l'estimation en difficulté (2 lignes) :

Globalement nous avons bien estimé le temps de production de chacunes de nos US même si nous n'avions pas pensé à quelques détails qui se sont révélés lors du travail.

### 2. Une pratique

Parmi la programmation par paires, les tests écrits avant le code, l'intégration continue et la revue croisée : **laquelle vous a été la plus utile, laquelle vous a le plus gênés ?** Pourquoi, avec un exemple précis de votre projet (3 lignes) :

- La plus utile : les tests écrits avant le code, car ils nous ont forcés à formaliser concrètement chaque règle de validation et chaque arrondi avant d'implémenter.
- La plus gênante : l'intégration continue (CI) au début du projet, car la mise en place du workflow rouge puis vert et la synchronisation avec le commit des tests seuls ont demandé du temps de configuration avant de pouvoir intégrer sereinement le code.

### 3. L'IA

- Tâches où elle a fait gagner du temps, et tâches où elle en a fait perdre (d'après `AI_LOG.md`) :
Gain de temps : la mise en place de la plateforme Streamlit pour commencer notre projet et avoir un support simple et efficace pour le multijoueur que propose notre proejt, la mise en place de la sauvegarde de la partie en fichier JSON.
Perte de temps : la réexplication du schéma des règles, l'alignement des tests sur les noms du code (`KeyError` sur `"timer"`, imports manquants) et le diagnostic des erreurs liées à Python 3.14
- Nombre de propositions rejetées ou corrigées : 1
- Ce que nous ferions différemment : Poser dès le départ le schéma exact des règles, les noms de fonctions/clés et l'environnement Python cible, et vérifier les imports et ajouts superflus avant chaque validation.