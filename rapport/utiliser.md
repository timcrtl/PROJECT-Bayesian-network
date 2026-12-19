# Installer et lancer le code

Le projet utilise Python 3.14 et [uv](https://docs.astral.sh/uv/). Depuis le
dossier `PROJECT` :

```bash
uv sync
uv run pytest
```

Construire ce site :

```bash
uv run --group docs sphinx-build -b html rapport rapport/_build/html
```

## Toutes les commandes

```{literalinclude} ../help/commandes.txt
:language: text
```
