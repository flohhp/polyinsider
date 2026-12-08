# M0.1 — Tableau de correspondance (étape 1/6)

- Rédigé par : chef de projet (chat claude.ai), 2026-12-04 — **à valider par l'utilisateur**
- Principe : rien n'est supprimé. Chaque morceau de l'ancien `CLAUDE.md` et de l'ancienne `ROADMAP.md` part vers **un seul** endroit, rangé selon les 4 niveaux de chargement (règle 1 du tableau blanc).
- État de départ : `CLAUDE.md` (0,9 Ko) importe `ROADMAP.md` (≈ 40 Ko) → ≈ 11 000 tokens chargés par chaque agent au démarrage.

## 1. Où va chaque morceau

### Ancien CLAUDE.md
| Morceau | Destination | Niveau |
|---|---|---|
| Description du projet (1 ligne) | `CLAUDE.md` | 1 |
| « Lis ROADMAP.md en entier » + `@ROADMAP.md` | **supprimé** → remplacé par l'index de `CLAUDE.md` | — |
| « Mets à jour ROADMAP et la feuille de route » | **change** : les agents rendent compte dans `missions/<ID>/rapport.md` ; seul le chef de projet met à jour les feuilles de route (règle 3) | 1 + skill |
| Commandes `uv run`, `uv add` | `CLAUDE.md` | 1 |
| Rappels (utilisateur apprend Python, VPN, clés) | `CLAUDE.md` | 1 |

### ROADMAP.md, en-tête et section 0 (règles)
| Morceau | Destination | Niveau |
|---|---|---|
| Conventions de statut, identifiants stables | `ROADMAP.md` allégée | 3 |
| R1 / R1b mise à jour des deux feuilles de route, historique des échecs | skill `maj-feuilles-de-route` (pour le chef de projet puis l'archiviste) | 2 |
| R2 relire un fichier avant de l'écrire | `CLAUDE.md` | 1 |
| R2b fin de session : rendre compte + commit | `CLAUDE.md` (règle Git en 3 lignes) + skill `rapport-de-mission` | 1 + 2 |
| R3 expliquer les choix (utilisateur apprend Python) | `CLAUDE.md` | 1 |
| R4 reproduire avant d'innover | `.claude/rules/signaux.md` | 2 |
| R5 citer PDF + page, `SEUIL INCONNU` | `.claude/rules/signaux.md` (s'applique aussi à `reports/`) | 2 |
| R6 aucun trading réel, aucune clé privée | `CLAUDE.md` | 1 |
| R7 `data/raw` intouchable, Parquet dans `data/processed` | `CLAUDE.md` (1 ligne) + détail dans `.claude/rules/donnees.md` | 1 + 2 |
| R8 `uv`, jamais `pip` | `CLAUDE.md` | 1 |
| R9 VPN US obligatoire | `CLAUDE.md` (1 ligne) + détail dans `.claude/rules/donnees.md` | 1 + 2 |
| R10 cache disque, limites de débit, `429` | `.claude/rules/donnees.md` | 2 |

### ROADMAP.md, sections 1 à 7
| Section | Destination | Niveau |
|---|---|---|
| §1 Objectif, unité d'analyse, phases, contraintes | `ROADMAP.md` allégée ; résumé en 3 lignes dans `CLAUDE.md` | 3 (+1) |
| §2 Stack technique, routes API, lien doc Polymarket | `docs/ressources.md` ; 1 ligne de stack dans `CLAUDE.md` | 3 (+1) |
| §3 Ressources (papiers, notes) | `docs/ressources.md` | 3 |
| §4 Feuille de route : lignes de tâches et statuts | `ROADMAP.md` allégée, avec la correspondance P… ↔ M… | 3 |
| §4 Historique détaillé de P0.9 (essai multi-agents) | `journal/2026-12.md` | 4 |
| §4 Détails techniques de P1.4 (choix MODELE, points incertains, résultats, bugs) | nouvelle fiche `docs/signaux-mitts-ofir.md` | 3 |
| §5 Pièges Q1 à Q24 | `docs/pieges.md` ; les règles par dossier renvoient aux Q utiles (Q1–Q10 pour les données, Q11–Q17 pour les signaux) | 3 |
| §6 Journal | `journal/2026-11.md`, `journal/2026-12.md` (déplacé tel quel) | 4 |
| §7 Messages | `boites/<rôle>.md` (un fichier par destinataire, ajout seul). Le seul message ouvert (extraction des « seuils ») est rendu obsolète par la nouvelle M1.1 → marqué résolu | 3 |

### Nouveaux fichiers (n'existaient pas)
| Fichier | Contenu | Niveau |
|---|---|---|
| `docs/decisions.md` | décisions datées et validées (celles du tableau blanc des 3–4 déc.), avec leur statut | 3 |
| `docs/proprietaires.md` | carte « dossier → rôle » (voir §3), lue par le hook | 3 |
| `missions/<ID>/` | `brief.md`, `rapport.md`, `suivi.md` | 3 |
| skill `brief-de-mission` | modèle de brief (objectif, entrées, inventaire Git de départ, étapes avec ⏸, interdits, critère de fin, budget) | 2 |
| `.claude/hooks/proprietaire.py` | refuse une écriture hors de la zone de l'agent | — |

La feuille de route humaine (`Aide et explications/…`) ne change pas.

## 2. Squelette du nouveau CLAUDE.md (cible ≤ 80 lignes, ≈ 1 000 tokens)
1. **Le projet** (3 lignes) : détection d'informed trading sur Polymarket → copy-trading ; Python 3.12, uv, DuckDB/Parquet ; Windows.
2. **Règles absolues** : VPN US ; `uv` jamais `pip` ; pas de clé privée ni de trading réel ; `data/raw` en lecture seule ; relire un fichier avant de l'écrire ; ne pas écrire hors de sa zone (`docs/proprietaires.md`) ; expliquer brièvement les choix à l'utilisateur.
3. **Comment on travaille** : chaque mission a un brief (`missions/<ID>/brief.md`) ; on rend compte dans `rapport.md` ; on ne modifie pas `ROADMAP.md`, `docs/` ni la feuille de route humaine (chef de projet seul).
4. **Git** (règle 9, 3 lignes).
5. **Index — où trouver quoi** : ROADMAP (phases, statuts), `docs/pieges.md`, `docs/ressources.md`, `docs/decisions.md`, `docs/signaux-mitts-ofir.md`, `journal/`, tableau blanc (lien).
6. **Commandes** : `uv run …`, `uv run pytest`, `uv add …`.

## 3. Carte de propriété (première version, pour `docs/proprietaires.md`)
| Zone | Rédacteur unique |
|---|---|
| `CLAUDE.md`, `ROADMAP.md`, `docs/`, `journal/`, feuille de route humaine, `missions/*/brief.md` | chef de projet (+ toi) |
| `missions/<ID>/rapport.md`, `suivi.md` | l'exécutant de la mission |
| `.claude/` (règles, skills, hooks, agents, réglages) | coordinateur, seulement sur brief validé (+ toi) |
| `src/polyinsider/signals/`, ses tests | 1c ingénieur signaux |
| code de données et d'API, ses tests | ingénieur données |
| `data/processed/` | le producteur désigné par le contrat de données (M0.3) |
| `data/raw/` | personne (lecture seule) |
| `reports/` | l'auteur de la mission, un fichier par mission |
| `boites/<rôle>.md` | tout le monde, **ajout seul** (exception assumée à la règle 2) |

## 4. Comment on vérifiera (étape 5)
- `/context` dans Claude Code avant et après : cible < 3 000 tokens au démarrage.
- Script « rien de perdu » : chaque paragraphe de l'ancienne `ROADMAP.md` doit se retrouver mot pour mot dans un des nouveaux fichiers ; la liste des absents doit être vide (ou justifiée).
- Test du hook : un agent de démonstration essaie d'écrire hors de sa zone → refusé.
- Quiz « où trouver X ? » (5 questions) posé à un agent neuf, qui doit trouver sans tout lire.

## 5. Points à trancher
1. **Fiche `docs/signaux-mitts-ofir.md`** : d'accord pour sortir les détails techniques de P1.4 de la ROADMAP vers cette fiche ?
2. **Boîtes aux lettres** : d'accord pour l'exception « ajout seul » à la règle « un fichier, un rédacteur » ?
