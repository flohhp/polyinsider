# Audit de la mémoire (niveaux 1 à 3)

- Date : 2026-12-06
- Modèle : Opus (agent générique en lecture seule, consigne identique à celle de `auditeur-memoire` ; la fiche n'était pas encore chargée dans la session)
- Périmètre : `CLAUDE.md`, `.claude/rules/*.md`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`, `ROADMAP.md`, `docs/*.md`, `boites/*.md`, `missions/M0.1b/*.md`. Hors périmètre : `journal/`, `src/`, `tests/`, `data/`, `papiers scientifiques/`, `Aide et explications/`.
- Rendu de l'auditeur reproduit sans modification ci-dessous.

---

# Audit de la mémoire polyinsider (niveaux 1 à 3), 2026-12-06

J'ai lu les 18 fichiers du périmètre en entier, uniquement avec Read et Glob, sans rien modifier. J'ai aussi vérifié par Glob l'existence de quelques chemins cités dans ces fichiers.

## Tableau des problèmes (CONTRADICTION et PÉRIMÉ d'abord)

| # | Catégorie | Fichiers:lignes | Citation courte | Source unique proposée |
|---|---|---|---|---|
| 1 | CONTRADICTION | CLAUDE.md:12 / CLAUDE.md:17 / docs/proprietaires.md:6 | « N'écris que dans ta zone : `docs/proprietaires.md` » contre « Ne modifie pas … `docs/` ». On peut aussi lire la ligne 12 comme « n'écris que dans docs/proprietaires.md », ce qui est **aussi AMBIGU** | docs/proprietaires.md (CLAUDE.md : « ta zone est définie dans … ») |
| 2 | CONTRADICTION | docs/signaux-mitts-ofir.md:6 / ROADMAP.md:15 / docs/ressources.md:25 | « l'unité de l'article est (wallet, marché, token d'issue), pas (wallet, marché) » contre « la paire (wallet, marché) … Repris de Mitts & Ofir » et « score composite par paire (wallet, marché) » | docs/signaux-mitts-ofir.md |
| 3 | CONTRADICTION | docs/signaux-mitts-ofir.md:6 (deux fois dans la même ligne) | « pas encore lancé sur les 51,5 Go » puis « Exécution complète faite le 2026-11-30 (39 min) » | docs/signaux-mitts-ofir.md (garder la seule phrase à jour) |
| 4 | CONTRADICTION | docs/signaux-mitts-ofir.md:6 / :7 | sortie `mo_paires_suspectes.parquet` contre `mo_paires_suspectes_<modele>.parquet` (« le calcul complet du 2026-11-30 = `_notre_choix` ») | docs/signaux-mitts-ofir.md |
| 5 | CONTRADICTION | docs/signaux-mitts-ofir.md:7 / :5 / ROADMAP.md:85 | « 12 tests OK » contre « 25 tests OK + 1 xfail au 2026-12-02 » | ROADMAP.md (statut) ; supprimer « 12 tests OK » |
| 6 | CONTRADICTION | ROADMAP.md:42 / docs/decisions.md:10 / brief-partie-A.md:14 (étape faite, commit 51bdb22) | M0.1 « En cours » alors qu'elle est archivée dans `journal/missions/`, archive réservée aux « missions terminées » | ROADMAP.md |
| 7 | CONTRADICTION | ROADMAP.md:5 / maj-feuilles-de-route/SKILL.md:10 / ROADMAP.md:38-59 / docs/decisions.md:29 / docs/signaux-mitts-ofir.md:8 | Convention unique `[FAIT] [EN COURS] …`, appliquée aussi « à la tâche ou à la mission », contre « En cours », « Fait ✔ », « À faire » dans le tableau des missions, et « Fait, à valider », « Reporté », « [REPORTÉ] » | ROADMAP.md:5 (une convention pour les tâches, une pour les missions, toutes deux explicites) |
| 8 | CONTRADICTION | boites/README.md:5 / docs/proprietaires.md:7 | Les boîtes, « seule exception à la règle un fichier, un rédacteur », alors que `suivi.md` est écrit par l'exécutant **et** par le chef de projet | docs/proprietaires.md |
| 9 | CONTRADICTION | docs/ressources.md:31 / docs/proprietaires.md:6 / maj-feuilles-de-route/SKILL.md:9 | « `Aide et explications/` — PDF pour l'humain … Ne pas modifier » contre la feuille de route humaine `.md` de ce dossier, mise à jour par le chef de projet | docs/proprietaires.md |
| 10 | CONTRADICTION | docs/proprietaires.md:6 / brief-de-mission/SKILL.md:7 / docs/decisions.md:27 | `missions/*/brief*.md` → « chef de projet » seul, contre « Un agent peut écrire le brief de ses propres sous-agents » | docs/proprietaires.md |
| 11 | CONTRADICTION | docs/proprietaires.md:7 / brief-partie-A.md:28,31 | Seuls `rapport.md` et `suivi.md` ont un rédacteur dans `missions/`. Rien n'est prévu pour `audit.md` ni pour `scripts/` (verif_memoire.py), écrits par le coordinateur | docs/proprietaires.md |
| 12 | CONTRADICTION | CLAUDE.md:23 / docs/decisions.md:26 / docs/decisions.md:24 / suivi.md:11 | Fusion « si pytest passe et que le relecteur est d'accord », contre « Code : relecteur **puis utilisateur** » et « Fusion dans main (accord de l'utilisateur) » | docs/decisions.md, renvoyé par CLAUDE.md |
| 13 | CONTRADICTION (mineure) | CLAUDE.md:17 / rapport-de-mission/SKILL.md:7 / brief-partie-A.md:41 | `rapport.md` contre « ou `rapport-etapeN.md` » contre `rapport-partie-A.md` | rapport-de-mission/SKILL.md (CLAUDE.md : `rapport*.md`) |
| 14 | CONTRADICTION (mineure) | brief-de-mission/SKILL.md:9 / CLAUDE.md:16 | « Fichier : `missions/<ID>/brief.md` » contre `brief*.md` (et le fichier réel `brief-partie-A.md`) | brief-de-mission/SKILL.md |
| 15 | PÉRIMÉ | ROADMAP.md:71 | « *Ancienne version : deux sous-agents `codeur.md` … `relecteur.md`* » | à déplacer dans journal/ |
| 16 | PÉRIMÉ | boites/README.md:8-15 | Section « Ancienne section 7 (archive) », texte barré `~~Format…~~`, « (obsolète …) », « [RÉSOLU / obsolète] » | journal/ |
| 17 | PÉRIMÉ | boites/README.md:11 | « Trois collaborateurs : l'utilisateur, le chat claude.ai, Claude Code », contraire à l'organisation multi-agents (decisions.md:16,19) | docs/decisions.md |
| 18 | PÉRIMÉ | docs/ressources.md:25,26 | « Seuils et pondérations exacts : à extraire (P1.1) », alors que P1.1 porte sur les méthodes, « pas des seuils » (decisions.md:31, ROADMAP.md:77) | ROADMAP.md:77 |
| 19 | PÉRIMÉ | .claude/agents/demo-zone.md:3,11 | Zone `missions/M0.1/test-zone/`, dossier déplacé et supprimé (brief-partie-A.md:14-15) | — (sort réglé par M0.2) |
| 20 | PÉRIMÉ | docs/ressources.md:30 | `Futures questions.docx` n'existe pas à la racine ; le fichier réel est `Aide et explications/Futures questions.docx` | docs/ressources.md |
| 21 | PÉRIMÉ | docs/signaux-mitts-ofir.md:7 / :8 | « on reviendra à "notre_choix" pour la suite » et « (c) revenir au modèle "notre_choix" », alors que la même ligne le donne déjà comme « (défaut) » (rules/signaux.md:11) | docs/signaux-mitts-ofir.md |
| 22 | PÉRIMÉ | ROADMAP.md:4 | « Dernière mise à jour : 2026-12-04 », alors que le fichier contient M0.1b (décisions du 2026-12-05) | ROADMAP.md |
| 23 | PÉRIMÉ | ROADMAP.md:88 | « Faire relire par le sous-agent `relecteur` » : ce sous-agent n'existe pas (ancienne version, M0.2 à faire) | ROADMAP.md, après M0.2 |
| 24 | PÉRIMÉ | docs/pieges.md:2,4 / docs/ressources.md:2,4,23 / docs/signaux-mitts-ofir.md:2 / boites/README.md:2 | « Déplacé de l'ancienne ROADMAP.md … sans modification », titres numérotés « ## 5. », « ## 2. », « ## 3. » repris de l'ancien fichier | journal/ (historique) |
| 25 | PÉRIMÉ | missions/M0.1b/suivi.md:4-5 | A0 et A1 non cochées, alors que les commits 35fe39a et 51bdb22 sont faits | suivi.md (à cocher par le coordinateur) |
| 26 | AMBIGU | ROADMAP.md:42 | « En cours (validée avec M0.1b) » : déjà validée, ou à valider avec M0.1b ? | ROADMAP.md |
| 27 | AMBIGU | ROADMAP.md:94 / docs/decisions.md:25 | « rendement d'au moins 5 % » : par trade, net, annualisé ? | docs/decisions.md |
| 28 | AMBIGU | docs/decisions.md:20,24 / docs/proprietaires.md:18 / .claude/agents/auditeur-memoire.md | « l'auditeur » désigne à la fois l'auditeur de backtest (données de test réservées) et l'auditeur de mémoire | docs/proprietaires.md (noms de rôles, M0.2) |
| 29 | AMBIGU | CLAUDE.md:18 / boites/README.md:4 | « `boites/<rôle>.md` … crée le fichier s'il n'existe pas », alors que « les noms de rôles seront fixés par M0.2 » | boites/README.md |
| 30 | AMBIGU | boites/README.md:5 | « Ajout seul … on ne modifie jamais » et « le destinataire marque `[RÉSOLU]` » : on modifie la ligne ou on ajoute une ligne ? | boites/README.md |
| 31 | AMBIGU | docs/proprietaires.md:9 | « 1c ingénieur signaux » : « 1c » n'est défini nulle part | docs/proprietaires.md |
| 32 | AMBIGU | ROADMAP.md:59 | « M9.1, M9.2 … En cours / À faire » : quel statut pour quelle mission ? | ROADMAP.md (une ligne par mission) |
| 33 | AMBIGU | ROADMAP.md:67 / docs/ressources.md:14 / CLAUDE.md:1 | Projet « `polymarket` » contre paquet `polyinsider` (« le nom polymarket est déjà pris ») | docs/ressources.md |
| 34 | INTROUVABLE | ROADMAP.md:51 / CLAUDE.md:33 | « bug σ nul » (M1.2) : aucune description dans docs/signaux-mitts-ofir.md, pourtant annoncé comme le lieu des « bugs » | docs/signaux-mitts-ofir.md |
| 35 | INTROUVABLE | docs/decisions.md:28,10 ; en-têtes « Niveau 3 » | Les « 4 niveaux de chargement » ne sont définis dans aucun fichier du périmètre | CLAUDE.md (une ligne) ou docs/proprietaires.md |
| 36 | INTROUVABLE | docs/decisions.md:17-18 | « thème 2 », « thème 3 » : non définis dans les niveaux 1 à 3 (tableau blanc seulement), à ne pas confondre avec P2 et P3 | ROADMAP.md §1 |
| 37 | INTROUVABLE | docs/proprietaires.md:2 | « Règle 2 de l'architecture » : non définie dans le périmètre | docs/proprietaires.md |
| 38 | INTROUVABLE | docs/signaux-mitts-ofir.md:6 | Ligne très longue où sont noyés la découverte de l'unité, 5 points incertains et la durée d'exécution | docs/signaux-mitts-ofir.md (une information par ligne) |
| 39 | INTROUVABLE | docs/signaux-mitts-ofir.md:8 | « sauf `z_profit_cross` (voir journal) » : ni le fichier ni la date ne sont donnés | docs/signaux-mitts-ofir.md |
| 40 | INTROUVABLE | docs/pieges.md:9 | Le résultat clé de Q1 (lignes `role='taker'` = aggregate fills, 99,9 %) est noyé dans une ligne de description | docs/pieges.md (ligne séparée) |
| 41 | INTROUVABLE | .claude/rules/donnees.md:12 / docs/ressources.md:17 | Limites de débit (≈ 1 000 req/10 s, `/v2/trades` ≈ 200) absentes de ressources.md, où se trouvent les routes de l'API | docs/ressources.md |
| 42 | INTROUVABLE | docs/proprietaires.md:19 / CLAUDE.md:9 | Lecture de `_sauvegardes/` interdite : absent de CLAUDE.md, qui ne cite que `.env` | CLAUDE.md:9 (renvoi vers docs/proprietaires.md) |
| 43 | INTROUVABLE | CLAUDE.md:17 | « la feuille de route humaine » sans chemin, donné seulement dans proprietaires.md:6 et maj-feuilles-de-route:9 | docs/proprietaires.md |
| 44 | DOUBLON | ROADMAP.md:85 / docs/signaux-mitts-ofir.md:5 | Ligne P1.4 copiée presque à l'identique (statut, 25 tests + 1 xfail, commande) | ROADMAP.md (statut), smo (détails) |
| 45 | DOUBLON | ROADMAP.md:94 / docs/decisions.md:25 | Critère go / no-go P2 copié presque à l'identique | docs/decisions.md (ROADMAP : renvoi seulement) |
| 46 | DOUBLON | ROADMAP.md:48 / ROADMAP.md:77 / docs/decisions.md:31 | M1.1 : méthodes statistiques, livrable `reports/M1_1_methodes.md`, M1.1b, M1.1c | ROADMAP.md:77 |
| 47 | DOUBLON | docs/signaux-mitts-ofir.md:3 / :8 / docs/decisions.md:30 | Écart `z_profit_cross` reporté le 2026-12-04, « la justesse prime » | docs/decisions.md |
| 48 | DOUBLON | CLAUDE.md:40 / rules/signaux.md:11 / docs/signaux-mitts-ofir.md:7 | Modèle par défaut `notre_choix`, `article` pour la vérification seulement | docs/signaux-mitts-ofir.md |
| 49 | DOUBLON | CLAUDE.md:7 / rules/donnees.md:11 / docs/pieges.md:36 (Q22) / ROADMAP.md:69 | Blocage depuis la France, VPN US, demander à l'utilisateur | CLAUDE.md:7 |
| 50 | DOUBLON | CLAUDE.md:10 / rules/donnees.md:10 / docs/proprietaires.md:12 | `data/raw/` en lecture seule, `data/processed/` en Parquet | CLAUDE.md:10 |
| 51 | DOUBLON | CLAUDE.md:9 / docs/pieges.md:38 (Q24) / docs/proprietaires.md:17 / ROADMAP.md:108 / brief-de-mission:15 | Clé privée et `.env` interdits ; `SecureClient` seulement en P5 | CLAUDE.md:9 |
| 52 | DOUBLON | CLAUDE.md:22-24 / docs/decisions.md:26 | Branche par mission, commits préfixés, fusion, push sur accord | CLAUDE.md (décision datée dans decisions.md) |
| 53 | DOUBLON | CLAUDE.md:15 / docs/decisions.md:16 | Rôles chef de projet et coordinateur ; Sonnet n'est mentionné que dans decisions.md | docs/decisions.md |
| 54 | DOUBLON | CLAUDE.md:16 / brief-de-mission:7,14 / docs/decisions.md:27 | Qui écrit les briefs ; ⏸ = attendre l'accord de l'utilisateur | brief-de-mission/SKILL.md |
| 55 | DOUBLON | CLAUDE.md:19 / docs/decisions.md:24 | Vérification jamais par l'auteur | docs/decisions.md |
| 56 | DOUBLON | CLAUDE.md:18 / boites/README.md:6 / boites/chef-de-projet.md:2 | Format des boîtes (`[OUVERT]` contre `[OUVERT\|RÉSOLU]`) | boites/README.md |
| 57 | DOUBLON | CLAUDE.md:26-36 / ROADMAP.md:7 | Table « où trouver quoi » | CLAUDE.md |
| 58 | DOUBLON | ROADMAP.md:5-6 / maj-feuilles-de-route:10 | Convention de statut et identifiants jamais renumérotés | ROADMAP.md |
| 59 | DOUBLON | CLAUDE.md:11 / maj-feuilles-de-route:9 | Relire avant d'écrire, ne jamais écraser depuis la mémoire | CLAUDE.md |
| 60 | DOUBLON | CLAUDE.md:17 / rapport-de-mission:18 / ROADMAP.md:3 | Ne pas modifier ROADMAP, docs, journal ; rendre compte dans le rapport | CLAUDE.md |
| 61 | DOUBLON | CLAUDE.md:22 / brief-de-mission:13 | Commencer par `git status` (et `git branch --show-current`) | brief-de-mission/SKILL.md |
| 62 | DOUBLON | CLAUDE.md:3 / ROADMAP.md:26,67,72 / docs/ressources.md:9-13 | Taker uniquement, Python 3.12, uv, DuckDB, dépôt `flohhp/polyinsider` | docs/ressources.md (CLAUDE.md : résumé d'une ligne) |
| 63 | DOUBLON | ROADMAP.md:79 / docs/pieges.md:14 (Q6) / docs/ressources.md:27 | Polymarket-v1 ne couvre que CTF v1, jusqu'au 2026-04-28 | docs/ressources.md |
| 64 | DOUBLON | ROADMAP.md:91 / docs/pieges.md:17 (Q9) | Historique de prix grossier avant juillet 2026 | docs/pieges.md |
| 65 | DOUBLON | docs/pieges.md:10 (Q2) / docs/ressources.md:27 | Sens des trades mal classé dans Polymarket-v1 | docs/pieges.md |
| 66 | DOUBLON | ROADMAP.md:84 / docs/pieges.md:25 (Q15) | Van Dyke n'est pas un Orca, test de faux négatif | ROADMAP.md:84 |
| 67 | DOUBLON | ROADMAP.md:23,107,109 / docs/pieges.md:36 | P5 hors de France ; France = close-only | docs/pieges.md (Q22) |
| 68 | DOUBLON | ROADMAP.md:43 / docs/decisions.md:6-13 / brief-partie-A.md:5 | Contenu de M0.1b (source unique, archives, contrôle, quiz de 30 questions) | docs/decisions.md |

## Nombre de faits relevés par fichier (environ)

| Fichier | Faits |
|---|---|
| CLAUDE.md | 32 |
| ROADMAP.md | 95 |
| docs/decisions.md | 32 |
| docs/proprietaires.md | 15 |
| docs/pieges.md | 48 |
| docs/ressources.md | 26 |
| docs/signaux-mitts-ofir.md | 30 |
| .claude/rules/donnees.md | 7 |
| .claude/rules/signaux.md | 6 |
| .claude/skills/brief-de-mission/SKILL.md | 12 |
| .claude/skills/maj-feuilles-de-route/SKILL.md | 9 |
| .claude/skills/rapport-de-mission/SKILL.md | 10 |
| .claude/agents/demo-zone.md | 5 |
| .claude/agents/auditeur-memoire.md | 8 |
| boites/README.md | 10 |
| boites/chef-de-projet.md | 2 |
| missions/M0.1b/brief-partie-A.md | 40 |
| missions/M0.1b/suivi.md | 10 |
| **Total** | **≈ 398** |

## Décompte des problèmes par catégorie

| Catégorie | Nombre |
|---|---|
| CONTRADICTION | 14 (n° 1 à 14) |
| PÉRIMÉ | 11 (n° 15 à 25) |
| AMBIGU | 8 (n° 26 à 33) |
| INTROUVABLE | 10 (n° 34 à 43) |
| DOUBLON | 25 (n° 44 à 68) |
| **Total** | **68** |

Les deux points les plus urgents :
- **CLAUDE.md:12 (n° 1)** : cette règle est chargée par tous les agents. Lue au pied de la lettre, elle les oblige à n'écrire que dans `docs/proprietaires.md`, ce qui contredit CLAUDE.md:17.
- **docs/signaux-mitts-ofir.md (n° 2 à 5 et 21)** : plusieurs états successifs y sont mélangés (statut du lancement sur les 51,5 Go, nom du fichier de sortie, nombre de tests, unité de paire).

Remarque : le chemin cassé `Futures questions.docx` (n° 20) sera aussi relevé par le contrôle automatique des chemins de l'étape 3.

---

## Contrôle automatique, avant corrections

Commande : `uv run python scripts/verif_memoire.py` (code de sortie 1). Lancé avant la création de ce fichier (qui est lui-même dans le périmètre `missions/M0.1b/*.md`).

## Chemins : 39 problème(s)
- .claude/rules/donnees.md:12 chemin introuvable : /v2/trades
- .claude/skills/rapport-de-mission/SKILL.md:7 chemin introuvable : rapport-etapeN.md
- boites/README.md:4 chemin introuvable : boites/ingenieur-donnees.md
- CLAUDE.md:3 chemin introuvable : flohhp/polyinsider
- docs/pieges.md:9 chemin introuvable : users.parquet
- docs/pieges.md:16 chemin introuvable : /v2/status
- docs/pieges.md:17 chemin introuvable : /v2/prices-history
- docs/proprietaires.md:7 chemin introuvable : suivi.md
- docs/ressources.md:17 chemin introuvable : /v2/trades
- docs/ressources.md:17 chemin introuvable : /v2/activity
- docs/ressources.md:17 chemin introuvable : /v2/holders
- docs/ressources.md:17 chemin introuvable : /v2/positions
- docs/ressources.md:17 chemin introuvable : /v2/user-pnl
- docs/ressources.md:17 chemin introuvable : /v2/user-stats
- docs/ressources.md:17 chemin introuvable : /v2/leaderboard
- docs/ressources.md:17 chemin introuvable : /v2/biggest-winners
- docs/ressources.md:17 chemin introuvable : /v2/prices-history
- docs/ressources.md:17 chemin introuvable : /v2/resolutions
- docs/ressources.md:17 chemin introuvable : /v2/tokens
- docs/ressources.md:17 chemin introuvable : /v2/status
- docs/signaux-mitts-ofir.md:6 chemin introuvable : users.parquet
- docs/signaux-mitts-ofir.md:7 chemin introuvable : mitts_ofir.py
- missions/M0.1b/brief-partie-A.md:15 chemin introuvable : journal/missions/M0.1/test-zone/
- missions/M0.1b/brief-partie-A.md:28 chemin introuvable : missions/M0.1b/audit.md
- missions/M0.1b/brief-partie-A.md:36 chemin introuvable : missions/M0.1b/audit.md
- missions/M0.1b/brief-partie-A.md:41 chemin introuvable : missions/M0.1b/rapport-partie-A.md
- missions/M0.1b/brief-partie-A.md:41 chemin introuvable : mission/M0.1b
- missions/M0.1b/suivi.md:4 chemin introuvable : mission/M0.1b
- missions/M0.1b/suivi.md:4 chemin introuvable : brief-partie-A.md
- missions/M0.1b/suivi.md:6 chemin introuvable : audit.md
- missions/M0.1b/suivi.md:7 chemin introuvable : audit.md
- missions/M0.1b/suivi.md:8 chemin introuvable : rapport-partie-A.md
- ROADMAP.md:69 chemin introuvable : /v2/...
- ROADMAP.md:71 chemin introuvable : codeur.md
- ROADMAP.md:71 chemin introuvable : relecteur.md
- ROADMAP.md:74 chemin introuvable : src/polyinsider/api.py
- ROADMAP.md:74 chemin introuvable : /v2/status
- ROADMAP.md:74 chemin introuvable : /v2/biggest-winners
- ROADMAP.md:87 chemin introuvable : src/polyinsider/signals/orca.py
## Obsolescence : 7 problème(s)
- .claude/agents/auditeur-memoire.md:16 contient « obsolète »
- boites/README.md:12 contient « ~~ »
- boites/README.md:15 contient « obsolète »
- docs/decisions.md:8 contient « obsolète »
- missions/M0.1b/brief-partie-A.md:26 contient « obsolète »
- missions/M0.1b/brief-partie-A.md:33 contient « ~~ »
- ROADMAP.md:71 contient « Ancienne version »
## Quasi-copies : 10 problème(s)
- .claude/agents/auditeur-memoire.md:3 ~ missions/M0.1b/brief-partie-A.md:22 (ratio 0.98) : description: Audite la mémoire du projet (fichiers lus par les agents)
- .claude/agents/auditeur-memoire.md:11 ~ missions/M0.1b/brief-partie-A.md:26 (ratio 0.95) : 2. Relève chaque fait (règle, chiffre, chemin, critère, format, rôle, 
- .claude/agents/auditeur-memoire.md:19 ~ missions/M0.1b/brief-partie-A.md:26 (ratio 0.95) : 5. Pour chaque problème : fichiers et lignes, citation courte, et le f
- .claude/agents/auditeur-memoire.md:21 ~ missions/M0.1b/brief-partie-A.md:27 (ratio 0.91) : Rendu : le tableau des problèmes, trié par gravité (CONTRADICTION et P
- .claude/skills/brief-de-mission/SKILL.md:7 ~ docs/decisions.md:27 (ratio 0.86) : Écrit par le chef de projet (validé par l'utilisateur si la mission es
- .claude/skills/maj-feuilles-de-route/SKILL.md:10 ~ ROADMAP.md:5 (ratio 0.92) : Convention : `[FAIT]` `[EN COURS]` `[A FAIRE]` `[ECHEC]` `[BLOQUE]` `[
- docs/pieges.md:2 ~ docs/ressources.md:2 (ratio 0.95) : Déplacé de l'ancienne `ROADMAP.md` (§5) le 2026-12-04, sans modificati
- docs/pieges.md:2 ~ docs/signaux-mitts-ofir.md:2 (ratio 0.91) : Déplacé de l'ancienne `ROADMAP.md` (§5) le 2026-12-04, sans modificati
- docs/ressources.md:2 ~ docs/signaux-mitts-ofir.md:2 (ratio 0.91) : Déplacé de l'ancienne `ROADMAP.md` (§2 et §3) le 2026-12-04, sans modi
- docs/signaux-mitts-ofir.md:5 ~ ROADMAP.md:85 (ratio 1.00) : - `P1.4` [EN COURS] **Implémenter les 5 signaux de Mitts & Ofir** dans
## Missions : 0 problème(s)

Total : 56 problème(s)
