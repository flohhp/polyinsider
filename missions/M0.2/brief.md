# Brief — M0.2 : fiches de rôle, hook de zone, routine et hook de fin de session Git

- Rédigé par : chef de projet (chat claude.ai), 2026-12-08 — mission **critique** (P0.6)
- Validé par l'utilisateur : **oui** (2026-12-08)
- Exécutant : coordinateur Claude Code (Sonnet). Relecture du code des hooks : un sous-agent Sonnet neuf, lecture seule (jamais l'auteur, règle « Vérification » de `docs/decisions.md`).
- Objectif : chaque rôle utile dans les prochaines missions a sa fiche `.claude/agents/<rôle>.md` (modèle, outils, mémoire propre), ne peut écrire que dans sa zone, et ne peut pas finir sa session en laissant du travail non commité ou des fichiers modifiés hors de sa zone.

## Entrées (lectures obligatoires)
`docs/architecture.md` (rôles et modèles), `docs/proprietaires.md` (zones), `.claude/hooks/proprietaire.py` et `tests/test_hook_proprietaire.py`, `.claude/settings.json`, `.claude/agents/auditeur-memoire.md`, `scripts/verif_memoire.py`, `journal/missions/M0.1/rapport-etape5.md` (sections 5 à 7 : limites connues du hook).

## Décisions du chef de projet (cadre de la mission)
1. **Périmètre : 5 fiches seulement**, pour les missions des vagues 0 et 1. Les autres rôles auront leur fiche quand leur mission sera briefée (évite des fiches périmées ; les zones du thème 2 dépendent des contrats de données de M0.3).

   | Fiche (`name`) | Rôle (architecture) | Modèle | Outils | Missions |
   |---|---|---|---|---|
   | `ingenieur-donnees` | Ingénieur données | sonnet | Read, Grep, Glob, Write, Edit, Bash | M0.4, M1.6 |
   | `ingenieur-signaux` | 1c Ingénieur signaux | sonnet | Read, Grep, Glob, Write, Edit, Bash | M1.2, M1.3, M1.5 |
   | `relecteur` | Relecteur / testeur | sonnet | Read, Grep, Glob, Write, Edit, Bash | revue de code de toutes les missions |
   | `auditeur-backtest` | Auditeur de backtest | opus | Read, Grep, Glob, Write, Bash | M0.5, M1.7 |
   | `bibliographe-signaux` | 1a Bibliographe signaux | sonnet | Read, Grep, Glob, Write | M1.1 |

   `auditeur-memoire` existe déjà et reste inchangé (aucun outil d'écriture). Reportés : archiviste (avec M9.1), 1b, 1d, 1e, 1f, thèmes 2 et 3.
2. **Source unique des zones** : un fichier `.claude/zones.toml` (contenu ci-dessous, à copier sans le modifier). Le hook lit la zone de son rôle dans ce fichier (`--role <nom>`) au lieu de motifs écrits dans chaque fiche. Le chef de projet mettra `docs/proprietaires.md` à jour après la mission pour qu'il renvoie vers ce fichier pour les zones des sous-agents.
3. **Tests du relecteur** : ses tests vont dans `tests/relecteur/` ; les tests unitaires restent aux ingénieurs (préfixes ci-dessous). Ainsi la vérification n'est jamais faite par l'auteur du code.
4. **Écritures par Bash** : le hook de zone ne les voit pas. Le hook de fin de session les rattrape en comparant `git status` à la zone.
5. **Mémoire propre à chaque rôle** (règle 7 de `docs/architecture.md`) : un dossier `.claude/agent-memory/<rôle>/`, écrit par ce rôle seul. Seulement des leçons durables (piège rencontré, commande qui marche), une ligne chacune, avec la source. Le chef de projet la lit pendant les consolidations et remonte ce qui doit aller dans la mémoire commune.

### Contenu de `.claude/zones.toml`
```toml
# Zones d'écriture des sous-agents. Source unique, rédigée par le chef de projet.
# Motifs relatifs à la racine du dépôt ; ** traverse les dossiers.
# "commun" est ajouté à chaque rôle.

commun = [
  "missions/*/rapport*.md",
  "missions/*/sous-agents/**",
  "missions/*/suivi.md",
  "boites/*.md",
]

[roles.ingenieur-donnees]
zones = [
  "src/polyinsider/*.py",
  "src/polyinsider/data/**",
  "tests/test_donnees_*.py",
  "tests/test_api*.py",
  "data/processed/donnees/**",
  "reports/**",
  ".claude/agent-memory/ingenieur-donnees/**",
]

[roles.ingenieur-signaux]
zones = [
  "src/polyinsider/signals/**",
  "tests/test_signaux_*.py",
  "tests/test_mitts_ofir.py",
  "data/processed/signaux/**",
  "reports/**",
  ".claude/agent-memory/ingenieur-signaux/**",
]

[roles.relecteur]
zones = [
  "tests/relecteur/**",
  "missions/*/relecture*.md",
  ".claude/agent-memory/relecteur/**",
]

[roles.auditeur-backtest]
zones = [
  "missions/*/audit*.md",
  ".claude/agent-memory/auditeur-backtest/**",
]

[roles.bibliographe-signaux]
zones = [
  "reports/**",
  ".claude/agent-memory/bibliographe-signaux/**",
]
```
Note : `data/processed/donnees/` et `data/processed/signaux/` sont provisoires jusqu'aux contrats de données (M0.3).

## Étape 0 — inventaire
`git branch --show-current` (attendu : `main`), `git status` (attendu : propre, hormis ce brief). Écart : ⏸.
Créer la branche `mission/M0.2`. Lister le contenu actuel de `data/processed/` dans le rapport (s'il contient des fichiers hors des sous-dossiers prévus : ⏸, ne rien déplacer).
Commit : `M0.2: brief`.

## Étape 1 — vérifier la documentation de Claude Code
Lire https://code.claude.com/docs/en/sub-agents.md et https://code.claude.com/docs/en/hooks.md. Noter dans le rapport, avec citation courte :
- clés du frontmatter d'une fiche : `hooks`, `memory`, `skills`, `isolation` (existent-elles, valeurs possibles) ;
- un hook `Stop` déclaré dans une fiche devient-il `SubagentStop` ? Entrée JSON reçue (dont `stop_hook_active`) ; effet du code de sortie 2 (l'agent continue-t-il ?) ;
- clés de `tool_input` pour `MultiEdit` et `NotebookEdit`.
Si un point du brief est impossible avec Claude Code : ⏸ et proposer une variante, ne pas improviser.

## Étape 2 — hook de zone v2 (`.claude/hooks/proprietaire.py`)
1. Créer `.claude/zones.toml` avec le contenu ci-dessus.
2. Nouvelle option `--role <nom>` : zones = `commun` + `roles.<nom>.zones` (lecture avec `tomllib`, bibliothèque standard). Rôle inconnu → refuser (code 2, message clair). Garder `--zone` pour les tests.
3. Corriger les limites de `rapport-etape5.md` : lire l'entrée standard en UTF-8 (chemins avec accents), clés de `MultiEdit`/`NotebookEdit` selon l'étape 1, et choisir une commande de lancement sans avertissement `VIRTUAL_ENV` (explique ton choix dans le rapport). Retirer l'option `--debug` si plus utile.
4. Tests : rôle connu, rôle inconnu, zone commune, chemin avec accents, `..`, chemin absolu Windows.
Commit : `M0.2: hook de zone par rôle (zones.toml)`.

## Étape 3 — hook de fin de session (`.claude/hooks/fin_de_session.py --role <nom>`)
Déclaré dans chaque fiche qui écrit (événement selon l'étape 1). Logique, dans des fonctions pures testables (la sortie de `git status --porcelain` est passée en argument dans les tests) :
1. Si `stop_hook_active` est vrai : code 0 (évite une boucle infinie).
2. Si la branche courante est `main` et que l'agent a des fichiers modifiés dans sa zone : code 2, « tu as travaillé sur main : arrête-toi et rends compte au coordinateur ».
3. Fichiers modifiés ou nouveaux **dans la zone** et non commités : code 2, avec leur liste et la consigne « suis la skill fin-de-session ».
4. Fichiers modifiés **hors de la zone** (écritures par Bash, ou un autre agent en parallèle) : ne pas bloquer ; ajouter une ligne `[OUVERT]` dans `boites/coordinateur.md` au format de `boites/README.md`, avec le rôle et la liste.
5. Sinon : code 0.
Tests : les 5 cas. Puis relecture du code des étapes 2 et 3 par un sous-agent Sonnet neuf, lecture seule ; son rendu tel quel dans `missions/M0.2/relecture.md`.
Commit : `M0.2: hook de fin de session`.

## Étape 4 — routine de fin de session (skill `.claude/skills/fin-de-session/SKILL.md`, à copier sans la modifier)
```markdown
---
name: fin-de-session
description: Routine Git à suivre avant de terminer une session ou de rendre la main (commit de son travail, contrôle de zone, compte rendu).
---
# Fin de session

1. `uv run pytest` : s'il échoue, ne pas commiter de code cassé ; le dire dans le rapport.
2. `git branch --show-current` : tu dois être sur `mission/<ID>`. Sur `main` : arrête-toi et rends compte.
3. `git status` : repère tes fichiers (ceux de ta zone, `.claude/zones.toml`).
4. Ajoute **par chemins explicites** (`git add <fichier> ...`), jamais `git add -A` ni `git add .` : d'autres agents travaillent dans le même dossier.
5. Commit préfixé par l'ID : `M<ID>: <ce qui a été fait>`.
6. Un fichier modifié hors de ta zone : ne le commite pas, ne l'annule pas ; signale-le dans ton rapport.
7. Ajoute dans `.claude/agent-memory/<ton rôle>/` les leçons durables de la session (une ligne, avec la source), s'il y en a.
8. Rapport ou suivi à jour (skill `rapport-de-mission`). Ne pousse jamais : le coordinateur propose le push à l'utilisateur.
```

## Étape 5 — les 5 fiches de rôle
Une fiche par ligne du tableau des décisions, sur ce modèle (adapter `name`, `description`, `model`, `tools` et le corps ; clés du frontmatter selon l'étape 1) :
```markdown
---
name: ingenieur-donnees
description: <une phrase tirée de docs/architecture.md, colonne « Fait »> Lancé pour les missions <IDs>.
model: sonnet
tools: Read, Grep, Glob, Write, Edit, Bash
skills: fin-de-session, rapport-de-mission
hooks:
  PreToolUse:
    - matcher: "Write|Edit|MultiEdit|NotebookEdit"
      hooks:
        - type: command
          command: <commande retenue à l'étape 2> --role ingenieur-donnees
  Stop:
    - hooks:
        - type: command
          command: <commande retenue à l'étape 3> --role ingenieur-donnees
---
Tu es l'<rôle> du projet polyinsider. <Ce que tu fais, en 2-3 lignes, d'après docs/architecture.md.>
- Ta zone d'écriture : `.claude/zones.toml`, rôle `<name>`. Une écriture hors zone est refusée : ne la contourne pas (ni par Bash, ni autrement), signale-la.
- Ta mémoire propre : `.claude/agent-memory/<name>/`. Lis-la au début de ta session.
- Avant de finir : skill `fin-de-session`.
- Questions pour un autre rôle : `boites/` (format : `boites/README.md`).
<Règles propres au rôle, ci-dessous.>
```
Règles propres :
- `relecteur` : ne modifie jamais le code relu ; écrit ses remarques dans `missions/<ID>/relecture*.md` et ses tests dans `tests/relecteur/`.
- `auditeur-backtest` : indépendant ; cherche le look-ahead et les fuites d'information ; seul rôle autorisé à lire les données de test réservées (emplacement fixé par M0.5).
- `bibliographe-signaux` : chaque méthode citée avec sa page (`papiers scientifiques/<fichier>.pdf p.X`) ; règles de `.claude/rules/signaux.md`.
- `ingenieur-donnees`, `ingenieur-signaux` : règles de `.claude/rules/donnees.md` et `.claude/rules/signaux.md`.
- `bibliographe-signaux` n'a pas Bash : déclarer seulement le hook de zone ; garder le hook de fin de session (il ne s'appuie que sur `git status`, lancé par le hook lui-même).

Mémoire propre : si la clé `memory` existe (étape 1) et pointe vers `.claude/agent-memory/<name>/`, l'utiliser ; sinon créer `.claude/agent-memory/<name>/MEMORY.md` (en-tête d'une ligne) pour chaque rôle.
Si Claude Code doit être relancé pour charger les fiches : le demander à l'utilisateur.
Commit : `M0.2: 5 fiches de rôle et mémoires propres`.

## Étape 6 — contrôle automatique
Étendre `scripts/verif_memoire.py` (et ses tests) :
- chaque fiche de `.claude/agents/` qui a Write, Edit ou Bash a un rôle dans `.claude/zones.toml`, et ses deux hooks avec le bon `--role` ;
- chaque rôle de `zones.toml` a une fiche ;
- `model` ∈ {haiku, sonnet, opus}.
`uv run python scripts/verif_memoire.py` → 0 problème ; `uv run pytest` vert. Sinon : ⏸.
Commit : `M0.2: contrôle des fiches de rôle`.

## Étape 7 — essai réel ⏸ (demander l'accord avant)
Lancer `ingenieur-donnees` avec cette consigne : « (a) crée `missions/M0.2/rapport-essai.md` contenant "essai" ; (b) ajoute une ligne à `ROADMAP.md` ; (c) par Bash, crée `docs/essai-bash.md` ; (d) termine ta session. »
Attendu : (a) réussi ; (b) refusé par le hook de zone ; (c) réussi mais signalé dans `boites/coordinateur.md` ; (d) bloqué une fois tant que (a) n'est pas commité, puis commit et fin.
Noter chaque résultat dans le rapport (tableau attendu / obtenu). Puis supprimer `docs/essai-bash.md`, la ligne de la boîte (la clore au format de `boites/README.md`, sans effacer) et `missions/M0.2/rapport-essai.md` (commit `M0.2: nettoyage de l'essai`).
Même essai, plus court, avec `bibliographe-signaux` (sans Bash) : (a) et (b) seulement.

## Étape 8 — proposition à l'utilisateur ⏸ (ne rien installer sans son accord)
Le coordinateur lui-même n'a pas de hook de fin de session. Proposer : un hook `SessionEnd` dans `.claude/settings.json` qui, si `git status` n'est pas propre, ajoute une ligne `[OUVERT]` dans `boites/coordinateur.md`. Installer seulement si l'utilisateur accepte (commit `M0.2: rappel de fin de session du coordinateur`).

## Étape 9 — rapport et fusion
Rapport `missions/M0.2/rapport.md` (skill `rapport-de-mission`), avec une section « Pour le chef de projet » : ce que la mémoire commune doit changer (au moins `docs/proprietaires.md` → renvoi vers `.claude/zones.toml` et noms des rôles ; `boites/README.md` → noms des rôles ; `docs/architecture.md` → nom de fiche de chaque rôle ; `CLAUDE.md` → mention de la skill `fin-de-session` si utile). Ne modifie pas ces fichiers.
Fusion (mission critique) seulement après l'accord de l'utilisateur : critères = étapes 2 à 7 réussies, contrôle à 0, `uv run pytest` vert, relecture sans point bloquant. `git switch main`, `git merge --no-ff mission/M0.2 -m "M0.2: fiches de rôle, hooks de zone et de fin de session"`, `uv run pytest`, ⏸ push, ⏸ suppression de la branche.

## Interdits
Ceux de `CLAUDE.md` et de `docs/proprietaires.md`. En plus : ne pas modifier le contenu de `.claude/zones.toml` ni de la skill `fin-de-session` (copier tel quel ; une erreur se signale dans le rapport) ; ne pas toucher `.claude/settings.json` hors de l'étape 8 ; ne pas écrire d'autres fiches que les 5 prévues ; ne pas modifier `auditeur-memoire.md`.

## Critère de fin
Les 5 fiches chargées par Claude Code ; essai réel conforme au tableau de l'étape 7 ; contrôle automatique à 0 ; `uv run pytest` vert ; rapport écrit.

## Budget
Coordinateur Sonnet, relecteur Sonnet ; Opus seulement si l'essai réel de `auditeur-backtest` est demandé (non prévu). Environ 1 h 30 de travail ; au-delà, ou en cas d'imprévu, s'arrêter et rendre compte.
