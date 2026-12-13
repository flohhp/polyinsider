# Architecture multi-agents : rôles, modèles, échanges
> Niveau 3. Rédacteur : chef de projet (+ utilisateur). Fichier de référence pour **qui fait quoi et avec quel modèle**. Version texte du tableau blanc https://claude.ai/artifact/T5e7c6gnz5LDs3MtfX2SSn (vue d'ensemble pour l'utilisateur), mise au propre le 2026-12-08.
> Ailleurs, seulement des renvois : statut et dépendances des missions dans `ROADMAP.md` (section 2), principes validés dans `docs/decisions.md`, zones d'écriture dans `docs/proprietaires.md`. Fiches de rôle existantes : section « Fiches de rôle » ci-dessous.

## Vue d'ensemble
- Trois thèmes : **1 Signaux** (repérer les trades suspects), **2 Copiabilité** (mesurer ce que rapporte leur copie), **3 Stratégie** (décider quand copier, combien, quand sortir). Un **socle commun** sert les trois.
- Ordre : le thème 2 (go / no-go) passe avant l'amélioration des signaux. Raison et définition : `docs/decisions.md` (2026-12-04, « Ordre »).
- Un rôle n'est pas un agent permanent : la plupart sont des sous-agents lancés pour une mission, 2 à 3 en même temps au plus.
- Importance d'un rôle : Critique, Importante ou Secondaire (pas encore nécessaire).

## Pilotage
| Rôle | Qui | Fait |
|---|---|---|
| Utilisateur | Timothée | Décide, valide les missions et les faits clés |
| Chef de projet | le chat du projet claude.ai | Plans, briefs, mémoire commune, décisions avec l'utilisateur |
| Coordinateur | session principale de Claude Code, Sonnet | Lance les agents selon les briefs, fusionne, rend compte |

Échanges : utilisateur ⇄ chef de projet (décisions, validations) ; chef de projet ⇄ coordinateur (briefs dans `missions/<ID>/`, rapports en retour).

## Socle commun
| Rôle | Modèle | Importance | Fait |
|---|---|---|---|
| Ingénieur données | Sonnet | Critique | API, cache, jeux de données, qualité (trous, sens des trades) |
| Relecteur / testeur | Sonnet (Opus si logique complexe) | Critique | Relit le code, écrit les tests |
| Auditeur de backtest | Opus | Critique | Indépendant ; seul à lire les données de test réservées ; traque le look-ahead |
| Auditeur de la mémoire | Opus, lecture seule | Critique | Cherche contradictions, doublons et textes périmés ; quand : `docs/decisions.md` (2026-12-05) |
| Archiviste | Haiku | Importante | Feuilles de route, journal, consolidation hebdomadaire |

## Thème 1 — Signaux
| Rôle | Modèle | Importance | Fait |
|---|---|---|---|
| 1a Bibliographe signaux | Sonnet | Importante | Méthodes statistiques de détection dans les papiers, nouveaux papiers |
| 1b Concepteur de signaux | Opus | Importante | Nouvelles idées de signaux, avec l'utilisateur |
| 1c Ingénieur signaux | Sonnet | Critique | Code et tests des méthodes retenues (Mitts & Ofir, Orca…) |
| 1d Évaluateur / optimiseur | Opus conçoit, Sonnet exécute | Critique | Pertinence des signaux, poids, ML simple |
| 1e Signaux par marché | Sonnet | Importante | Filtrer et adapter par catégorie de marché |
| 1f Portefeuilles liés | Sonnet | Secondaire | Même source de fonds, paris groupés |

## Thème 2 — Copiabilité
| Rôle | Modèle | Importance | Fait |
|---|---|---|---|
| 2a Gain naïf | Sonnet | Critique | Prix juste après le trade suspect, sans délai ni impact |
| 2b Temps de réaction | Sonnet | Importante | Latence (machine et ordre), copieurs déjà présents |
| 2c Impact de mon ordre | Opus | Importante | Liquidité, carnet d'ordres, glissement |
| 2d Durée et gain net | Sonnet | Critique | Temps jusqu'à la résolution ; synthèse : gain net par trade |

## Thème 3 — Stratégie
| Rôle | Modèle | Importance | Fait |
|---|---|---|---|
| 3a Bibliographe stratégies | Sonnet | Secondaire | Stratégies existantes |
| 3b Ingénieur backtest | Sonnet | Importante | Tester les stratégies sur l'historique |
| 3c Innovateur | Opus | Secondaire | Nouvelles stratégies |
| 3d ML stratégies | Sonnet | Secondaire | Plus tard |
| 3e Exécution / paper trading | Sonnet | Importante | Temps réel (P4), aucun ordre réel |

## Fiches de rôle
Une fiche `.claude/agents/<nom>.md` par rôle, écrite quand la première mission du rôle est briefée. Zone : `.claude/zones.toml` ; mémoire propre : `.claude/agent-memory/<nom>/`.

| Rôle | Fiche (`name`) |
|---|---|
| Ingénieur données | `ingenieur-donnees` |
| Relecteur / testeur | `relecteur` |
| Auditeur de backtest | `auditeur-backtest` |
| Auditeur de la mémoire | `auditeur-memoire` |
| 1a Bibliographe signaux | `bibliographe-signaux` |
| 1c Ingénieur signaux | `ingenieur-signaux` |

Rôles sans fiche pour l'instant : archiviste, 1b, 1d, 1e, 1f, thèmes 2 et 3.

## Échanges de données entre thèmes
Formats : `docs/contrats.toml` (contrats `fills`, `marches`, `paires_suspectes`, `trades_suspects`, et `gains_copie` en esquisse) ; écriture et lecture par `src/polyinsider/contrats.py`.
- 1c → 2a : les trades suspects.
- 2d → 1d : le gain de copie de chaque trade, pour juger les signaux.
- 2d → 3b : le gain net attendu, pour les backtests.

## Rôle et modèle prévus par mission
Intitulé, statut et dépendances : `ROADMAP.md`, section 2.

| Mission | Rôle | Modèle |
|---|---|---|
| M0.0, M0.1, M0.1b | chef de projet + utilisateur (M0.1b : + auditeur de la mémoire, coordinateur) | Opus |
| M0.2 | chef de projet | Opus |
| M0.3 | chef de projet + ingénieur données | Opus |
| M0.4 | ingénieur données | Sonnet |
| M0.5 | auditeur de backtest + chef de projet | Opus |
| M0.7 | coordinateur (brief : chef de projet) | Sonnet |
| M1.1, M1.1b | 1a (M1.1b : + recherche web par le chef de projet) | Sonnet |
| M1.1c | utilisateur + chef de projet | Opus |
| M1.2, M1.4, M1.5 | 1c + relecteur | Sonnet |
| M1.3 | 1c | Sonnet |
| M1.6 | ingénieur données | Sonnet |
| M1.7 | 1c + auditeur de backtest | Opus |
| M2.1 | 2a | Sonnet |
| M2.2 | 2d | Sonnet |
| M2.3 | 2c | Opus |
| M2.4 | 2b | Sonnet |
| M2.5 | chef de projet + utilisateur + auditeur de backtest | Opus |
| M3.1 | 1d | Opus |
| M3.2 | 1d + auditeur de backtest | Sonnet |
| M3.3 | 1e | Sonnet |
| M3.4 | 1b | Opus |
| M3.5 | 3a | Sonnet |
| M3.6 | 3b + auditeur de backtest | Sonnet |
| M4.1 | 1f | Sonnet |
| M4.2 | 3c, 3d | Opus |
| M4.3 | 3e | Sonnet |
| M9.1 | archiviste | Haiku |
| M9.2 | coordinateur | Haiku |

## Règles de mémoire et où elles s'appliquent
| Règle | Où |
|---|---|
| 1. Quatre niveaux de chargement | `CLAUDE.md` (« Où trouver quoi ») |
| 2. Un fichier, un rédacteur, garanti par un hook | `docs/proprietaires.md`, `.claude/hooks/proprietaire.py` |
| 3. Mémoire commune écrite par le chef de projet seul | `CLAUDE.md` (« Comment on travaille ») |
| 4. Source et statut de chaque fait (hypothèse, vérifié, décidé) | source : `.claude/rules/signaux.md` ; statut : à mettre en place |
| 5. Contrats de données entre thèmes | `docs/contrats.toml`, `src/polyinsider/contrats.py` |
| 6. Brief de mission type | skill `brief-de-mission` |
| 7. Mémoire propre à chaque rôle | `.claude/agent-memory/<rôle>/` (clé `memory` des fiches) |
| 8. Consolidation hebdomadaire | M9.1 |
| 9. Git : qui fait quoi | `CLAUDE.md` (section Git) |
