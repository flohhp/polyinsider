# Audit 2 de la mémoire (agent auditeur-memoire, Opus) — rendu tel quel

# Audit de la mémoire polyinsider (lecture seule)

J'ai lu en entier les 19 fichiers du périmètre et je n'ai rien modifié. J'ai trouvé **39 problèmes** : 7 contradictions, 1 texte périmé, 12 doublons, 13 ambiguïtés et 6 informations introuvables. Les plus importants sont C1 à C4 et P1.

Dans le tableau, « Gravité » indique la priorité : **haute** pour C1 à C4 et P1, **moyenne** pour C5 et C6, **basse** pour le reste.

## Tableau des problèmes (contradictions et périmé d'abord)

| # | Type | Gravité | Fichiers:lignes | Citation courte | Source unique proposée |
|---|---|---|---|---|---|
| C1 | CONTRADICTION | haute | `.claude/skills/maj-feuilles-de-route/SKILL.md:15`, `missions/M0.1b/suivi.md:5` / `docs/proprietaires.md:6`, `CLAUDE.md:17` | « demander au coordinateur de déplacer son dossier dans `journal/missions/<ID>/` », « Archivage … — coordinateur » / `journal/` → « chef de projet (+ utilisateur) », « Ne modifie ni … `journal/` » | `docs/proprietaires.md` : soit ajouter une exception pour `journal/missions/`, soit changer le rédacteur |
| C2 | CONTRADICTION | haute | `docs/decisions.md:28` / `CLAUDE.md:23` | « Code : relecteur puis utilisateur » / fusion « pour une mission critique, si l'utilisateur l'accepte » (donc pas toujours) | `docs/decisions.md` ; `CLAUDE.md` ne garde qu'un renvoi |
| C3 | CONTRADICTION | haute | `ROADMAP.md:87` / `docs/decisions.md:28` | P1.6 (résultats chiffrés) : « Relecture : rôle relecteur » / « Résultats chiffrés : auditeur de backtest puis utilisateur » | `docs/decisions.md` ; P1.6 n'y renvoie que par un lien |
| C4 | CONTRADICTION | haute | `CLAUDE.md:15` et `CLAUDE.md:27` / `docs/proprietaires.md:13` | le chef de projet « tient la mémoire commune », et le niveau 2 de cette mémoire est `.claude/rules/` + skills / `.claude/` : « coordinateur, seulement sur brief validé » | `docs/proprietaires.md` |
| C5 | CONTRADICTION | moyenne | `ROADMAP.md:18`, `ROADMAP.md:78` / `docs/signaux-mitts-ofir.md:17-18` | P1 « sur un petit échantillon », « Commencer petit : 5 à 10 marchés » / calculs complets « février 2024 → février 2026 » | `ROADMAP.md` (périmètre de P1) |
| C6 | CONTRADICTION + INTROUVABLE | moyenne | `docs/ressources.md:13`, `ROADMAP.md:78` / `docs/pieges.md:8`, `docs/pieges.md:16` | jeu de données on-chain = « Polymarket-v1 », P1.2 encore à faire (« Si inexploitable → Data API v2 ») / les calculs de Mitts & Ofir utilisent `users.parquet` de `wilsonwangwang/Polymarket_data_fixed` ; SII-WANGZJ est cité aussi ; aucun des deux n'est dans `ressources.md` | `docs/ressources.md` (section jeux de données) |
| C7 | CONTRADICTION | basse | `docs/ressources.md:14` / `ROADMAP.md:68` | « pandas/Polars » / la liste des dépendances installées ne contient pas Polars ; de plus, cette liste est dans `ROADMAP.md` et pas dans le fichier de la stack | `docs/ressources.md` |
| P1 | PÉRIMÉ | haute | `ROADMAP.md:73` / `ROADMAP.md:41-42` | P0.9 : « En cours : … restructuration de la mémoire (M0.1) » / M0.1 est « Fait, à valider » et M0.1b « En cours » n'est pas cité | `ROADMAP.md` (tableau des missions ; P0.9 n'y renvoie que par un lien) |
| D1 | DOUBLON | basse | `ROADMAP.md:14`, `docs/ressources.md:32`, `docs/signaux-mitts-ofir.md:10-11` | « (wallet, marché, token d'issue) » écrit 3 fois | `docs/signaux-mitts-ofir.md` |
| D2 | DOUBLON | basse | `ROADMAP.md:47-49` / `ROADMAP.md:77` | livrable `reports/M1_1_methodes.md` et suites M1.1b / M1.1c « (utilisateur + chef de projet) » écrits deux fois | `ROADMAP.md` P1.1 seulement |
| D3 | DOUBLON | basse | `ROADMAP.md:41`, `docs/decisions.md:9`, `missions/M0.1b/suivi.md:11` | validation conjointe de M0.1 et M0.1b | `ROADMAP.md` |
| D4 | DOUBLON | basse | `CLAUDE.md:7`, `ROADMAP.md:69`, `docs/pieges.md:36` | « Sans VPN depuis la France : bloqué » | `CLAUDE.md` pour la règle, `pieges.md` Q22 pour le contexte |
| D5 | DOUBLON | basse | `CLAUDE.md:10`, `CLAUDE.md:12` / `docs/proprietaires.md:18`, `docs/proprietaires.md:23-25` ; `docs/decisions.md:24` | `data/raw/` en lecture seule ; `.env`, `_sauvegardes/`, données de test réservées | `docs/proprietaires.md` |
| D6 | DOUBLON | basse | `docs/decisions.md:6`, `docs/proprietaires.md:2`, `docs/proprietaires.md:11`, `docs/proprietaires.md:20`, `boites/README.md:5` | exceptions à « un fichier, un rédacteur », « ajout seul » | `docs/proprietaires.md` pour la règle, `boites/README.md` pour le format |
| D7 | DOUBLON | basse | `CLAUDE.md:15` / `docs/decisions.md:20` | définition du chef de projet et du coordinateur | `docs/decisions.md` (`CLAUDE.md` peut garder un résumé d'une ligne) |
| D8 | DOUBLON | basse | `ROADMAP.md:24` / `docs/decisions.md:22` | rôle des thèmes 2 et 3 | `docs/decisions.md` |
| D9 | DOUBLON | basse | `.claude/rules/signaux.md:12`, `ROADMAP.md:52` / `docs/pieges.md:23` | Q13 reformulé (« jamais de signal qui utilise le résultat… ») | `docs/pieges.md` |
| D10 | DOUBLON | basse | `CLAUDE.md:9` / `ROADMAP.md:107` | « clé dans `.env` » | `CLAUDE.md` |
| D11 | DOUBLON | basse | `ROADMAP.md:50` / `docs/signaux-mitts-ofir.md:33` | « corriger le bug σ nul » dans M1.2 | `docs/signaux-mitts-ofir.md` |
| D12 | DOUBLON | basse | `CLAUDE.md:36` / `docs/pieges.md:1` | nombre de pièges fixé en dur, « Q1–Q24 » (se périme au prochain piège) | `docs/pieges.md` |
| A1 | AMBIGU | moyenne | `CLAUDE.md:23`, `.claude/skills/brief-de-mission/SKILL.md:7`, `.claude/skills/brief-de-mission/SKILL.md:10`, `ROADMAP.md:35` | « mission critique » n'est défini nulle part ; l'« importance » n'existe que sur le tableau blanc | `ROADMAP.md` (colonne importance) ou `docs/decisions.md` |
| A2 | AMBIGU | moyenne | `docs/proprietaires.md:19` / `ROADMAP.md:47`, `ROADMAP.md:87`, `ROADMAP.md:93` | `reports/` : « l'auteur de la mission » (celui qui écrit le brief ou l'exécutant ?), « un fichier par mission », mais les livrables portent tantôt un nom de mission (`M1_1_…`), tantôt un nom de tâche (`P1_6_…`, `P2_…`) | `docs/proprietaires.md` |
| A3 | AMBIGU | moyenne | `ROADMAP.md:55-56` / `ROADMAP.md:80`, `ROADMAP.md:87`, `ROADMAP.md:90-93` | M2.1 → M2.5 (5 missions) pour P2.1–P2.4 (4 tâches), seul « P2.4 = M2.5 » est indiqué ; P1.3 et P1.6 ne disent pas « = M1.4 » ; P1.2 n'a pas de mission | `ROADMAP.md` |
| A4 | AMBIGU | moyenne | `.claude/skills/maj-feuilles-de-route/SKILL.md:12` / `ROADMAP.md:4-5` | la légende de la feuille humaine (5 symboles) ne couvre ni `[REPORTE]`, ni `[ABANDONNE]`, ni les statuts de mission (« Proposée », « Fait, à valider ») | `ROADMAP.md:4-5` + correspondance dans la skill |
| A5 | AMBIGU | moyenne | `docs/decisions.md:21` / `ROADMAP.md:76`, `ROADMAP.md:48-54`, `.claude/rules/signaux.md:9` | « mesurer le gain de copie avant d'affiner les signaux » / P1 « priorité actuelle » avec M1.1b, M1.1c et M1.5 (nouvelles méthodes) placées avant M2 | `docs/decisions.md` (préciser si M1.5 compte comme « affiner ») |
| A6 | AMBIGU | basse | `ROADMAP.md:87` | « les cas connus sont dans le top des paires suspectes » : la taille du top n'est pas donnée | `ROADMAP.md` |
| A7 | AMBIGU | basse | `docs/signaux-mitts-ofir.md:7` / `docs/signaux-mitts-ofir.md:34` | « volume du marché ≥ 10 000 $ » / le code utilise le « volume d'achat par issue » : on ne sait pas si la ligne 7 décrit la règle voulue ou ce que fait le code | `docs/signaux-mitts-ofir.md` |
| A8 | AMBIGU | basse | `docs/signaux-mitts-ofir.md:21-22` / `docs/signaux-mitts-ofir.md:32-37` | les lettres (a), (b) servent à la fois aux écarts et aux bugs : « Piste : bug connu (a) ci-dessous » | `docs/signaux-mitts-ofir.md` (numérotation distincte) |
| A9 | AMBIGU | basse | `missions/M0.1b/suivi.md:6`, `missions/M0.1b/suivi.md:10` / `docs/proprietaires.md:2` | étapes « coordinateur + auditeur », « coordinateur + chef de projet », alors que « chacun coche ses propres étapes » : qui coche ? | `docs/proprietaires.md` |
| A10 | AMBIGU | basse | `docs/pieges.md:7-9` | Q1 est [TRAITEE], mais la piste « vérifier la méthode utilisée par chaque papier » n'est vérifiée que pour Mitts & Ofir | `docs/pieges.md` |
| A11 | AMBIGU | basse | `docs/pieges.md:4` / `docs/pieges.md:7-38` | format annoncé « description — phase — piste », mais les entrées sont écrites « titre — phase. description » | `docs/pieges.md` |
| A12 | AMBIGU | basse | `ROADMAP.md:41` / `ROADMAP.md:71` | M0.1 couvre les « hooks », P0.6 (M0.2) le « hook de zone » et le « hook de fin de session Git » : partage des hooks entre les deux missions flou | `ROADMAP.md` |
| A13 | AMBIGU | basse | `docs/proprietaires.md:16` / `.claude/rules/donnees.md:3-4`, `ROADMAP.md:74` | « code de données et d'API » sans chemin ; la règle données vise `src/polyinsider/*.py`, donc tout module de premier niveau | `docs/proprietaires.md` |
| I1 | INTROUVABLE | moyenne | `ROADMAP.md:35` / `docs/decisions.md:2` | le détail des missions (rôle, modèle, importance, dépendances) est « sur le tableau blanc » ; son URL n'est que dans `decisions.md`, et il est hors du dépôt, donc illisible pour les agents | `ROADMAP.md` (importance, dépendances) ; URL dans `ROADMAP.md:35` |
| I2 | INTROUVABLE | moyenne | `docs/pieges.md:14` (Gamma), `ROADMAP.md:102` (WebSocket, RTDS / PolyBolt), `ROADMAP.md:108` (geoblock) / `docs/ressources.md` | ces API et routes manquent dans `ressources.md`, le fichier de référence pour « routes et limites de l'API » (`CLAUDE.md:35`) | `docs/ressources.md` |
| I3 | INTROUVABLE | basse | `docs/signaux-mitts-ofir.md:13` / `ROADMAP.md:87` | « Les deux modèles seront comparés … en P1.6 » n'apparaît pas dans P1.6 | `ROADMAP.md` P1.6 |
| I4 | INTROUVABLE | basse | `CLAUDE.md:27` | les 4 niveaux de mémoire ne situent ni `.claude/agents/` ni `boites/` | `CLAUDE.md` |
| I5 | INTROUVABLE | basse | `CLAUDE.md:17` / `docs/proprietaires.md:6`, `docs/proprietaires.md:13` | la liste « Ne modifie ni … » oublie `CLAUDE.md` et `.claude/` | `docs/proprietaires.md` (`CLAUDE.md` ne garde qu'un renvoi) |
| I6 | INTROUVABLE | basse | `.claude/skills/maj-feuilles-de-route/SKILL.md:3`, `.claude/skills/maj-feuilles-de-route/SKILL.md:7` | skill réservée au chef de projet (chat claude.ai), mais rangée dans `.claude/skills/`, chargée seulement par Claude Code : celui qui doit l'utiliser ne la voit pas | à décider (`docs/decisions.md`) |

## Décompte par catégorie

| Catégorie | Nombre |
|---|---|
| CONTRADICTION | 7 (C6 est aussi une information introuvable) |
| PÉRIMÉ | 1 |
| DOUBLON | 12 |
| AMBIGU | 13 |
| INTROUVABLE | 6 |
| **Total** | **39** |

## Remarque hors tableau
`docs/decisions.md:16` prévoit un audit Opus « une fois dans M0.1b ». Il a déjà eu lieu à l'étape A2 de `missions/M0.1b/suivi.md:6`. Le présent audit est donc un deuxième passage, et aucune étape du suivi (B2, B3) ne le prévoit. À confirmer par le chef de projet ou l'utilisateur.

## Faits relevés par fichier
Ce sont des estimations faites en lisant ligne par ligne, pas un comptage automatique.

| Fichier | Faits |
|---|---|
| `ROADMAP.md` | ~95 |
| `docs/pieges.md` | ~48 |
| `docs/decisions.md` | ~40 |
| `docs/signaux-mitts-ofir.md` | ~36 |
| `CLAUDE.md` | ~30 |
| `docs/ressources.md` | ~30 |
| `docs/proprietaires.md` | ~22 |
| `.claude/skills/brief-de-mission/SKILL.md` | ~13 |
| `.claude/agents/auditeur-memoire.md` | ~12 |
| `.claude/skills/rapport-de-mission/SKILL.md` | ~11 |
| `.claude/skills/maj-feuilles-de-route/SKILL.md` | ~10 |
| `missions/M0.1b/suivi.md` | ~10 |
| `boites/README.md` | ~6 |
| `.claude/rules/signaux.md` | ~5 |
| `.claude/rules/donnees.md` | ~4 |
| `boites/chef-de-projet.md` | 1 |
| **Total** | **~373** |
