# Brouillon du chef de projet — mise à jour de la mémoire après M0.3

Rédigé par le chef de projet le 2026-12-11. À installer par le coordinateur, sur `main` : le chat n'a pas pu ouvrir ces fichiers (liens physiques). Relire chaque fichier avant de le modifier, appliquer les changements ci-dessous sans les reformuler, puis `uv run python scripts/verif_memoire.py` (0 problème) et `uv run pytest`. Commit : `M0.3: mémoire commune (CLAUDE.md, ROADMAP.md, règles)`. Ensuite, ouvrir une nouvelle session Claude Code avant de lancer un agent (les règles changent).

## 1. `CLAUDE.md`
- Règles absolues, ligne « Données nettoyées : `data/processed/`, en Parquet. » → remplacer par :
```
- Données nettoyées : `data/processed/`, en Parquet, écrites et lues par `polyinsider.contrats` (formats : `docs/contrats.toml`).
```
- Tableau « Où trouver quoi », ajouter après la ligne « Rôles, modèles, échanges de données entre thèmes » :
```
| Formats des fichiers de données échangés (contrats) | `docs/contrats.toml` |
```

## 2. `ROADMAP.md`
- En-tête : « Dernière mise à jour : 2026-12-11 (M0.3 terminée). »
- Section 2, ligne M0.3 : statut → `Fait, à valider (`docs/contrats.toml`, `src/polyinsider/contrats.py`)`.
- Section 2, ligne M0.2 : statut → `Fait ✔` (validée par l'utilisateur le 2026-12-11), si ce n'est pas déjà le cas.
- Section 3, `P1.4`, ajouter à la fin de la ligne : ` Sorties à passer sous contrat (`fills`, `paires_suspectes`) dans M1.2 ; bugs B1 et B5 en priorité (`docs/signaux-mitts-ofir.md`).`
- Section 3, `P2.1`, ajouter à la fin de la ligne : ` Entrée : contrat `trades_suspects` ; sortie : contrat `gains_copie`, à figer dans le brief de M2.1.`

## 3. `.claude/rules/donnees.md`
Ajouter à la fin :
```
- Fichiers de `data/processed/` : appeler `trouver` de `polyinsider.contrats` avant tout calcul, puis `ecrire` ; lire par `lire`, qui vérifie le format. Formats : `docs/contrats.toml`.
```

## 4. `.claude/rules/signaux.md`
Ajouter à la fin :
```
- Les fichiers de signaux produits ou lus passent par `polyinsider.contrats` (règle : `.claude/rules/donnees.md`).
```
