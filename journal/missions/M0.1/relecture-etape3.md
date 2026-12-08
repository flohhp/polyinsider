# Relecture de l'étape 3 — M0.1 (sous-agent relecteur, lecture seule)

Date : 2026-12-04. Constats transmis tels quels ; aucun fichier du chef de projet n'a été modifié.

## 1. CLAUDE.md : imports et longueur — OK
- Aucun import `@…` ; 40 lignes (< 80).
- Mineur (ligne 9) : « (déjà ignoré par Git ? → vérifier `.gitignore`) » est obsolète : `.env` et `data/` sont bien dans `.gitignore` (lignes 14 et 17).

## 2. Chemins cités — aucun chemin cassé parmi les fichiers existants
- Gabarits (normaux) : `boites/<rôle>.md`, `mission/<ID>`, `missions/<ID>/…`.
- Fichiers à créer par une mission prévue (normaux) : `.claude/agents/`, `codeur.md`, `relecteur.md`, `src/polyinsider/api.py`, `signals/orca.py`, `reports/P1_1_seuils.md`, `reports/P1_6_validation.md`, `reports/P2_copiabilite.md`, `data/processed/known_cases.csv`.
- Références internes périmées (ancienne numérotation) :
  - ROADMAP.md l.65 (P0.1) : « voir section 2 » → la pile technique est dans `docs/ressources.md`.
  - ROADMAP.md l.98 (P3.3) : « voir section 5, Q3 » → `docs/pieges.md` (Q3).
  - `docs/ressources.md` l.30 : « Intégrées en section 5 » → `docs/pieges.md` ; l.4 et l.23 gardent les titres « 2. » et « 3. » (cohérent avec « déplacé sans modification »).

## 3. Rien de perdu — OK
Aucune ligne de contenu réellement perdue. Non retrouvées à l'identique, toutes attendues : titres, en-tête « Lis-le en entier », ligne 4 (« Dernière mise à jour », + « chef de projet »), règles 3 et 8 (reformulées). Règle 6 retrouvée presque mot pour mot (CLAUDE.md l.9).

Défaut dans les brouillons : `brouillons/rules-donnees.md` a perdu la première lettre de deux lignes :
- l.9 : « es données brutes… » (→ « Les »)
- l.10 : « ccès réseau à Polymarket… » (→ « Accès »)
À corriger avant la copie vers `.claude/rules/donnees.md`.

## 4. Contradictions et incohérences
1. **P4 ou P5 pour `SecureClient`** : CLAUDE.md l.9 dit « avant la phase P4 » ; ROADMAP.md place `SecureClient` et le trading réel en P5 (P4 = paper trading, Q24 en P5). Proposition : « avant la phase P5 ».
2. **Brouillon `skill-maj-feuilles-de-route.md`** : sa section « Texte d'origine » dit « mettre à jour ce fichier » / « proposer un commit », alors que CLAUDE.md interdit aux agents de modifier ROADMAP.md. Apparente (archivage, skill réservé au chef de projet), mais ce texte sera chargé comme skill.
3. **P1.1 contre M1.1** : ROADMAP.md décrit P1.1 comme extraction des seuils (`reports/P1_1_seuils.md`) ; `docs/decisions.md` et `boites/README.md` disent que M1.1 recense les méthodes statistiques et que « seuils » est obsolète. La correspondance P↔M annoncée dans `correspondance.md` §1 manque.
4. **Qui fusionne dans `main`** : coordinateur (CLAUDE.md, `docs/decisions.md`) contre chef de projet (ancien `journal/2026-12.md`, historique). Acceptable, à ne pas relire comme règle.
5. **`boites/README.md`** (archive de l'ancienne §7) : « Supprimer les messages résolus depuis plus de 2 semaines » contredit « ajout seul, ne jamais supprimer ». À marquer obsolète.
6. `docs/proprietaires.md` / CLAUDE.md : pas de contradiction.
7. Chiffres cohérents (25 tests + 1 xfail ; Q1–Q24 = 24 ; modèle par défaut `notre_choix`).
8. Détail : ROADMAP.md P0.7, « + dépôt GitHub (privé). » en doublon.
