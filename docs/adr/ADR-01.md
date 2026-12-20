# ADR-01 : Choix du langage et de l'organisation du code

- **Date** : Octobre 2026
- **Statut** : acceptée
- **Auteurs** : Hicham Belghachem, Samantha Schneibel (binôme B3-1)
- **Liens** : US-011, US-012, US-013, US-05, US-06, `R0.md`, `R1.md`, `AI_LOG.md`

## Contexte

Concevoir une application web de Planning Poker multi-joueurs, avec un temps contraint et appliquer les notions du cours de méthode agile.

## Options envisagées

1. **Python + Streamlit** : gère le multijoueur très facilement / on ne peut publier l'app qu'une fois terminée (ou alors re publier tous les x temps)
2. **Application web complète (backend REST + frontend JS + BDD)** : on peut tout faire nous même sans se renseigner sur une app qu'on ne connait pas (Streamlit) / ca nous prendrait beaucoup plus de temps à mettre en place

## Décision

Retenue : **Python + Streamlit** car plus rapide à mettre en place et gère le mutli tout seul, la publication de l'app se fera à la toute fin du projet.

## Conséquences

- Positives : un fonctionnement sur deux machines différentes externes
- **Négatives** (ce que l'on accepte de perdre) : du temps sur la compréhension de Streamlit
- Ce qui nous ferait revenir sur cette décision : Aucune