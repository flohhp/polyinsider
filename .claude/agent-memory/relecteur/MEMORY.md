# Mémoire du rôle relecteur
> Leçons durables, une ligne chacune, avec la source. Écrit par ce rôle seul.
- Dans les tests, une colonne pandas entièrement None est typée NULL par DuckDB : utiliser `pd.array([...], dtype="string")` (source : M0.3, test contrats).
- `python` seul n'est pas dans le PATH de Bash : tout passe par `uv run` ; la suite complète dure ~100 s (source : M0.3).
- Contrôle de type "pas un bool" : tester aussi `np.bool_` et le dtype pandas `boolean` (isinstance bool les rate) ; en SQL, CAST DOUBLE accepte bool et texte (source : M0.3, relecture id_trade).
