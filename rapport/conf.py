"""Configuration Sphinx du rapport.

Construire le site depuis PROJECT :
    uv run --group docs sphinx-build -b html rapport rapport/_build/html
Le site est ensuite dans rapport/_build/html/index.html.
"""
import sys
from pathlib import Path

# Rend le paquet prb importable pour la référence du code (autodoc).
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

project = "Comprendre les réseaux bayésiens, illustrés par l'impression 3D"
author = "Projet PRB"
language = "fr"

extensions = [
    "myst_parser",               # pages écrites en Markdown, comme le reste du projet
    "sphinx.ext.autodoc",        # documentation tirée des docstrings
    "sphinx.ext.viewcode",       # lien vers le code source de chaque fonction
    "sphinx.ext.mathjax",        # formules
    "sphinxcontrib.mermaid",     # graphes des réseaux
]

# Markdown : formules $...$, blocs ```mermaid``` rendus comme des graphes,
# ancres automatiques sur les titres.
myst_enable_extensions = ["dollarmath", "colon_fence", "deflist"]
myst_fence_as_directive = ["mermaid"]
myst_heading_anchors = 3

autodoc_member_order = "bysource"
autodoc_default_options = {"members": True, "undoc-members": False}

exclude_patterns = ["_build"]

html_theme = "furo"
html_title = "Réseaux bayésiens et impression 3D"
html_static_path = []

# Les README et CPT.md des modèles, repris tels quels dans les pages des
# modèles, se renvoient l'un à l'autre et vers des fichiers hors du site
# (comptes rendus, code). Ces liens n'ont pas de cible dans le site : on
# n'affiche pas l'avertissement, le texte du lien reste visible.
suppress_warnings = ["myst.xref_missing"]
