# Mémoire du rôle ingenieur-donnees
> Leçons durables, une ligne chacune, avec la source. Écrit par ce rôle seul.

- DuckDB 2.0.1 : les relations n'ont plus `fetchone()` (utiliser `.fetchall()[0][0]`) et `from_df` convertit les NaN pandas en NULL (M0.3, tests du module contrats).
- Dans le shell Bash de l'outil, `python` n'est pas sur le PATH : toujours `uv run python` (M0.3).
