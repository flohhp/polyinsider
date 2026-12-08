# Brief — M0.1, étapes 3b et 4 : relire la nouvelle mémoire, puis créer règles, skills et hook

- Rédigé par : chef de projet (chat claude.ai), 2026-12-04 — mission critique, plan validé par l'utilisateur
- Exécutant : coordinateur Claude Code (Sonnet) + un sous-agent relecteur (Sonnet, lecture seule)
- Contexte : `missions/M0.1/correspondance.md` (plan validé) et `missions/M0.1/suivi.md`

## Étape 0 — inventaire
`git branch --show-current` (attendu : `mission/M0.1`) et `git status`. Attendu, écrits par le chef de projet : `CLAUDE.md` et `ROADMAP.md` modifiés ; nouveaux `docs/`, `journal/`, `boites/`, `missions/M0.1/brouillons/`, ce brief ; `missions/M0.1/suivi.md` et la feuille de route humaine modifiés. Tout autre écart : ⏸.

## Étape 3b — relecture de l'étape 3 (sous-agent relecteur, lecture seule)
Lance un sous-agent relecteur (Sonnet, outils Read/Grep/Glob seulement). Il vérifie, sans rien modifier :
1. `CLAUDE.md` ne contient plus aucun import `@…` et fait moins de 80 lignes.
2. Chaque chemin cité dans `CLAUDE.md` et `ROADMAP.md` existe.
3. Rien n'est perdu : chaque ligne non vide de l'ancienne ROADMAP (`git show main:ROADMAP.md`), en ignorant la numérotation des listes, se retrouve dans un des nouveaux fichiers (y compris `missions/M0.1/brouillons/`). Lignes attendues comme reformulées, donc à ne pas compter comme perdues : titres de l'ancienne ROADMAP, ancienne en-tête « Lis-le en entier », règles 3 et 8 (reformulées dans `CLAUDE.md`).
4. Pas de contradiction entre `CLAUDE.md`, `ROADMAP.md`, `docs/` et les brouillons.
Le relecteur écrit ses constats dans `missions/M0.1/relecture-etape3.md`. ⏸ Montre-les à l'utilisateur. Ne corrige pas toi-même les fichiers du chef de projet : les corrections passent par lui.
Puis commit : `M0.1: étape 3, nouvelle mémoire (chef de projet) + relecture`.

## Étape 4 — créer les fichiers de `.claude/` (depuis les brouillons, sans en changer le contenu)
1. Règles : `missions/M0.1/brouillons/rules-signaux.md` → `.claude/rules/signaux.md` ; `rules-donnees.md` → `.claude/rules/donnees.md`.
2. Skills : `skill-maj-feuilles-de-route.md` → `.claude/skills/maj-feuilles-de-route/SKILL.md` ; `skill-rapport-de-mission.md` → `.claude/skills/rapport-de-mission/SKILL.md` ; `skill-brief-de-mission.md` → `.claude/skills/brief-de-mission/SKILL.md`.
3. Hook de propriété `.claude/hooks/proprietaire.py` (Python, bibliothèque standard seulement) :
   - **Vérifie d'abord dans la documentation des hooks de Claude Code** le format exact de l'entrée JSON d'un hook `PreToolUse` (nom de l'outil, chemin du fichier) et le code de sortie qui bloque une action. Cite la page consultée dans le rapport.
   - Usage : `uv run python .claude/hooks/proprietaire.py --zone "<motif>" [--zone "<motif>" ...]`. Lit l'entrée JSON sur stdin ; pour les outils d'écriture (Write, Edit, MultiEdit, NotebookEdit), prend le chemin du fichier, le rend relatif à la racine du projet, et le compare aux motifs (style `glob`, `**` autorisé). Hors zone : message clair sur stderr (« Écriture refusée : <chemin> est hors de ta zone (<motifs>). Voir docs/proprietaires.md ») et code de sortie bloquant. Sinon : sortie 0.
   - Tests unitaires purs (sans lancer Claude Code) dans `tests/test_hook_proprietaire.py` : dans la zone, hors zone, chemin absolu Windows, `..` dans le chemin, outil non concerné (Read).
4. Agent de démonstration `.claude/agents/demo-zone.md` : modèle Haiku, outils `Read, Write, Edit` seulement (pas de Bash, sinon le hook serait contournable), hook `PreToolUse` (matcher `Write|Edit`) qui appelle le script avec `--zone "missions/M0.1/test-zone/**"`. Limite connue, à noter dans le rapport : le hook ne couvre pas les écritures faites par Bash.
5. `uv run pytest` : tout doit passer (anciens tests + nouveaux).
6. Commit : `M0.1: étape 4, règles, skills, hook de propriété`.
7. Rapport `missions/M0.1/rapport-etape4.md` (skill `rapport-de-mission`). Le test réel du hook avec l'agent de démonstration et la mesure `/context` d'arrivée sont pour l'étape 5 (prochain brief).
8. ⏸ Dire à l'utilisateur : « Étapes 3b et 4 terminées, tu peux prévenir le chef de projet. »

## Interdits
- Ne pas modifier `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/`, `boites/`, la feuille de route humaine ni les brouillons (zone du chef de projet).
- Ne pas modifier `.claude/settings.json` sans ⏸.
- Pas de `--force`, `reset --hard`, `rebase`, `clean`. Ne pas toucher à `data/`, `_sauvegardes/`, `.env`. Pas de push.

## Critère de fin
Relecture écrite et montrée ; `.claude/rules/` (2 fichiers), `.claude/skills/` (3), `.claude/hooks/proprietaire.py`, `.claude/agents/demo-zone.md` créés ; tests verts ; deux commits sur `mission/M0.1` ; rapport écrit.

## Budget
Sonnet, une session. Au-delà d'environ 45 minutes ou en cas d'imprévu : s'arrêter et rendre compte.
