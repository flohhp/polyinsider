# Carte de propriété : qui écrit où
> Niveau 3. Règle : un fichier, un rédacteur. Deux exceptions seulement : `missions/<ID>/suivi.md` (chaque étape est cochée par son responsable, le premier nommé sur la ligne) et `boites/` (tout le monde, en ajout seul ; format : `boites/README.md`). Tout le monde peut lire, sauf la section « Lecture interdite ». Les zones exactes de chaque sous-agent, appliquées par le hook de zone, sont dans `.claude/zones.toml`.
>
> **Mémoire commune** = `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/`, la feuille de route humaine et le contenu de `.claude/rules/` et `.claude/skills/`.

| Zone | Rédacteur |
|---|---|
| `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/` (sauf `journal/missions/`) | chef de projet (+ utilisateur) |
| `journal/missions/` (dossiers des missions validées) | coordinateur, qui les y déplace à la demande du chef de projet |
| `Aide et explications/Feuille de route — Trading Polymarket.md` (feuille de route humaine) | chef de projet (+ utilisateur) |
| reste de `Aide et explications/` (PDF et notes) | utilisateur seul |
| `missions/<ID>/brief*.md` | chef de projet |
| `missions/<ID>/sous-agents/` (briefs des sous-agents d'une mission) | l'agent qui lance ces sous-agents |
| `missions/<ID>/suivi.md` | exception : voir en-tête |
| autres fichiers de `missions/<ID>/` (rapports, audits, résultats) | l'exécutant de la mission |
| `.claude/rules/`, `.claude/skills/` | contenu rédigé par le chef de projet, installé par le coordinateur sur brief validé |
| `.claude/zones.toml` | contenu rédigé par le chef de projet, installé par le coordinateur sur brief validé |
| `.claude/agent-memory/<rôle>/` (mémoire propre d'un rôle) | ce rôle seul |
| reste de `.claude/` (hooks, fiches de rôle, réglages) | coordinateur, seulement sur brief validé (+ utilisateur) |
| `scripts/` | coordinateur, seulement sur brief validé |
| `src/polyinsider/signals/` et ses tests | ingénieur signaux |
| `tests/relecteur/` (tests indépendants du code relu) | relecteur |
| `src/polyinsider/*.py` (modules de premier niveau, ex. client d'API), `src/polyinsider/data/`, et leurs tests | ingénieur données |
| `data/processed/` | le producteur désigné par le contrat du fichier (`docs/contrats.toml`) : `donnees/` → ingénieur données, `signaux/` → ingénieur signaux |
| `data/cache/` (réponses d'API mises en cache, hors contrats) | ingenieur-donnees |
| `data/raw/` | personne (lecture seule) |
| `reports/` (livrables des missions : analyses, tableaux, figures ; le compte rendu de la mission, lui, va dans `missions/<ID>/rapport*.md`) | l'exécutant de la mission ; un fichier par livrable, nommé comme dans `ROADMAP.md` |
| `boites/` | exception : voir en-tête |

## Lecture interdite
- `.env` : à tous les agents.
- `_sauvegardes/` : à tous les agents.
- Données de test réservées (emplacement fixé par M0.5) : **seul l'auditeur de backtest peut les lire** ; lecture interdite à tous les autres agents.
