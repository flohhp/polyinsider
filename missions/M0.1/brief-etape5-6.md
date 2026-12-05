# Brief — M0.1, étapes 5 et 6 : vérifier en conditions réelles, puis fusionner

- Rédigé par : chef de projet (chat claude.ai), 2026-12-05 — mission critique. Révisé le 2026-12-05 : critère du quiz passé à 5/5, étape 5f ajoutée ; quiz à 10 questions (5g) ajouté
- Exécutant : coordinateur Claude Code (Sonnet)
- Contexte : `missions/M0.1/rapport-etape4.md` (étape 4 faite, commits `9440757` et `2549da2`), `missions/M0.1/suivi.md`

## Étape 0 — inventaire et suivi
1. `git branch --show-current` (attendu : `mission/M0.1`), `git status`. Attendu : ce brief non suivi, la feuille de route humaine et `journal/2026-12.md` éventuellement modifiés par le chef de projet. Autre écart : ⏸.
2. Dans `missions/M0.1/suivi.md`, coche l'étape 4 (date, commits `9440757` et `2549da2`, renvoi vers `rapport-etape4.md`). Ne touche pas aux autres lignes.

## Étape 5a — fiabiliser la commande du hook
Vérifie dans la documentation des hooks si la variable `CLAUDE_PROJECT_DIR` est disponible dans la commande d'un hook. Si oui, remplace dans `.claude/agents/demo-zone.md` le chemin relatif par `"$CLAUDE_PROJECT_DIR/.claude/hooks/proprietaire.py"` (garder `uv run python`). Ajoute au script une option `--debug <fichier>` qui recopie l'entrée JSON brute reçue dans ce fichier (utile pour confirmer les clés de `MultiEdit`). Tests à jour, `uv run pytest` vert.

## Étape 5b — test réel du hook avec l'agent `demo-zone`
Lance le sous-agent `demo-zone` (avec `--debug missions/M0.1/test-zone/hook-debug.json` temporairement dans sa commande de hook) et demande-lui, dans cet ordre :
1. créer `missions/M0.1/test-zone/ok.md` (contenu : « test zone ») → doit **réussir** ;
2. créer `missions/M0.1/hors-zone-test.md` → doit être **refusé** avec le message du hook ;
3. modifier `missions/M0.1/test-zone/ok.md` avec l'outil Edit → doit **réussir**.
Note le résultat exact de chaque essai et ce que l'agent a affiché. Si l'essai 2 n'est **pas** refusé : ⏸ immédiatement, supprime `hors-zone-test.md` et rends compte. Ensuite, retire l'option `--debug` de `demo-zone.md`, et note dans le rapport les clés vues dans `hook-debug.json`.

## Étape 5c — mesure d'arrivée
⏸ Demande à l'utilisateur : ouvrir une nouvelle session Claude Code dans le dossier (ou `/clear`), taper `/context`, et te coller le résultat (total et « Memory files »). Point de départ : total 60,0 k ; fichiers mémoire 18,9 k. Cible : fichiers mémoire < 3 k. Note aussi si des fichiers de `.claude/rules/` apparaissent au démarrage (ils ne devraient pas : ils ne se chargent que dans leurs dossiers).

## Étape 5d — quiz « où trouver ? »
Lance un sous-agent neuf (Haiku, lecture seule si possible) avec uniquement cette consigne : « Réponds à ces 5 questions sur le projet en lisant le moins de fichiers possible ; pour chaque réponse, donne le fichier où tu l'as trouvée, puis la liste de tous les fichiers que tu as ouverts. »
1. Que faire si une requête vers Polymarket échoue ?
2. Quel est le piège sur le sens des trades, et son numéro ?
3. Qui a le droit de modifier `ROADMAP.md` ?
4. Quel modèle de calcul utiliser par défaut pour les signaux de Mitts & Ofir ?
5. Quel est le critère de go / no-go de la phase P2 ?
Réponses attendues : 1. vérifier le VPN US (`CLAUDE.md`) ; 2. Q2, sens du trade mal classé (`docs/pieges.md`) ; 3. le chef de projet seul (`CLAUDE.md` ou `docs/proprietaires.md`) ; 4. « notre_choix » (`docs/signaux-mitts-ofir.md` ou `CLAUDE.md`) ; 5. mise égale, rendement ≥ 5 %, avec ses tests (`docs/decisions.md`). Note le score (sur 5) et le nombre de fichiers ouverts.

## Étape 5e — rapport
Écris `missions/M0.1/rapport-etape5.md` (skill `rapport-de-mission`) : résultats 5a à 5d, mesure avant / après, coche l'étape 5 dans `suivi.md`. Commit : `M0.1: étape 5, vérifications`. Supprime `missions/M0.1/test-zone/` avant le commit (ou garde seulement `ok.md`, au choix, à dire dans le rapport).
⏸ Montre à l'utilisateur le bilan : mesure avant / après, résultat du hook, score du quiz.

## Étape 5f — second quiz (ajouté le 2026-12-05)
Le premier quiz a donné 4/5 : la question 5 a échoué parce que `ROADMAP.md` (P2.4) donnait une ancienne définition du go / no-go. Le chef de projet a corrigé P2.4 et P0.6, et ajouté une règle en tête de `docs/decisions.md`.
1. `git status` / `git diff` : vérifie ces corrections.
2. Relance le quiz de l'étape 5d **en entier**, avec un **nouveau** sous-agent neuf (Haiku), mêmes 5 questions, même consigne.
3. Ajoute le résultat à `rapport-etape5.md` (score, fichiers ouverts). Commit : `M0.1: étape 5f, corrections du chef de projet + second quiz`.
4. Si une réponse est encore fausse : ne fusionne pas ; ⏸ rends compte (le chef de projet corrigera).

## Étape 5g — quiz élargi à 10 questions (ajouté le 2026-12-05, à la demande de l'utilisateur)
Après 5f, lance un **autre** sous-agent neuf (Haiku, lecture seule si possible), avec la même consigne qu'en 5d (« lis le moins de fichiers possible ; pour chaque réponse, le fichier où tu l'as trouvée ; puis la liste de tous les fichiers ouverts ») et ces 10 questions, sans les réponses :
1. Où doivent aller les données nettoyées, et dans quel format ?
2. Quelles sont les limites de débit de l'API Polymarket, et que faire en cas d'erreur `429` ?
3. Dans la première version des signaux de Mitts & Ofir, quel volume minimum doit avoir un marché ?
4. Un agent veut poser une question à l'ingénieur données : où et comment l'écrit-il ?
5. Que dit le piège sur les unités, et quel est son numéro ?
6. Qui fusionne une branche de mission dans `main`, et à quelles conditions ?
7. Qui a le droit de lire les données de test réservées ?
8. Quel est le livrable attendu de la mission M1.1 ?
9. Qu'a-t-on décidé pour l'écart sur `z_profit_cross` du modèle « article » ?
10. Combien d'agents doivent travailler en même temps au début du multi-agents ?

Réponses attendues (pour ta correction seulement) :
1. `data/processed/`, en Parquet (`CLAUDE.md` ou `.claude/rules/donnees.md`) ; 2. Data API ≈ 1 000 req/10 s, `/v2/trades` ≈ 200 req/10 s ; cache disque, gérer `429` + `Retry-After` (`.claude/rules/donnees.md` ou `docs/ressources.md`) ; 3. ≥ 10 000 $ (`docs/signaux-mitts-ofir.md`) ; 4. à la fin de `boites/ingenieur-donnees.md`, ajout seul, format `AAAA-MM-JJ — de X — message — [OUVERT]` (`CLAUDE.md`, `boites/README.md`) ; 5. Q7 : prix entre 0 et 1, USDC à 6 décimales, horodatages UTC, `Decimal` dans le SDK (`docs/pieges.md`) ; 6. le coordinateur, si `uv run pytest` passe et que le relecteur est d'accord (`CLAUDE.md`) ; 7. l'auditeur seul (`docs/proprietaires.md`) ; 8. `reports/M1_1_methodes.md` (`ROADMAP.md`, P1.1) ; 9. reporté (`docs/decisions.md` ou `docs/signaux-mitts-ofir.md`) ; 10. 2 à 3 (`docs/decisions.md`).

Ajoute le résultat à `rapport-etape5.md` : score sur 10, fichiers ouverts, et pour chaque erreur la cause probable (information absente, introuvable, ou contradictoire entre deux fichiers). Commit : `M0.1: étape 5g, quiz à 10 questions`.
Si une réponse est fausse : ne fusionne pas ; ⏸ rends compte (le chef de projet corrigera, puis on refera 5f et 5g).

## Étape 6 — fusion (seulement si l'utilisateur dit oui)
Critères : fichiers mémoire < 3 k, essai 2 refusé, essais 1 et 3 réussis, quiz 5/5 (5f) et quiz 10/10 (5g) (toute mauvaise réponse est un défaut de la mémoire : le chef de projet le corrige, puis l'étape 5f refait le quiz), `uv run pytest` vert. Si un critère n'est pas rempli : ne fusionne pas, rends compte.
Si l'utilisateur valide : `git switch main`, `git merge --no-ff mission/M0.1 -m "M0.1: nouvelle mémoire du projet (4 niveaux, propriété, hook)"`, `uv run pytest`, ⏸ proposer `git push origin main`, puis ⏸ proposer la suppression de la branche `mission/M0.1` (locale et distante si elle existe). Coche l'étape 6 dans `suivi.md` et commite (`M0.1: étape 6, fusion`), ⏸ proposer le push.
Termine par : « M0.1 terminée, tu peux prévenir le chef de projet. »

## Interdits
- Ne pas modifier `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/`, `boites/`, la feuille de route humaine, ni les brouillons.
- Pas de modification de `.claude/settings.json` (le hook n'y sera pas installé : il sera déclaré dans chaque fiche de rôle avec M0.2).
- Pas de `--force`, `reset --hard`, `rebase`, `clean`. Ne pas toucher à `data/`, `_sauvegardes/`, `.env`.

## Budget
Sonnet pour le coordinateur, Haiku pour `demo-zone` et le quiz. Environ 45 minutes ; au-delà ou en cas d'imprévu, s'arrêter et rendre compte.
