# ADR-02 : Décisions sur les règles de validation

- **Date** : Octobre 2026
- **Statut** : acceptée
- **Auteurs** : Hicham Belghachem, Samantha Schneibel (binôme B3-1)
- **Liens** : US-02, US-03, US-04, CA-02.1–CA-04.8, `R1.md`, `R2.md`, `fonctionnement_app.py`

## Contexte

Lors des votes de Planning Poker, les équipes peuvent diverger dès le premier tour, voter des cartes non chiffrées (`?`, `☕`) ou obtenir des moyennes/médianes non entières. Il fallait définir une règle de tour 1, des modes de repli et un arrondi déterministe.

## Options envisagées

1. **Règle stricte** : simplicité maximale, mais risque de blocage si l'écart persiste.
2. **Règle choisie dès le tour 1** : validation rapide, mais réduit la discussion initiale sur les écarts.
3. **Tour 1 imposé en `stricte`, puis règles sélectionnables** : avec arrondi `<= x.5` vers le bas et `> x.5` vers le haut

## Décision

Retenue : Imposer la règle **stricte au tour 1**, autoriser la sélection des autres règles pour les tours suivants, et appliquer l'arrondi `<= x.5` vers le bas / `> x.5` vers le haut (tout en rejetant les égalités en majorité relative et les votes `☕`/`?` hors pause café).

## Conséquences

- Positives : favorise le débat au premier tour tout en permettant de conclure sur les tours suivants
- **Négatives** (ce que l'on accepte de perdre) : au moins un tour supplémentaire si le consensus n'est pas immédiat
- Ce qui nous ferait revenir sur cette décision : un retour d'utilisateurs demandant le snapping strict vers la carte Fibonacci la plus proche ou la désactivation du tour 1 strict