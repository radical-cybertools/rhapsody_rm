# Sphinx configuration for rhapsody_rm
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys

sys.path.insert(0, os.path.abspath("../src"))

from rhapsody_rm import __version__  # noqa: E402

project = "rhapsody_rm"
author = "RADICAL Cybertools"
copyright = "2026, RADICAL Cybertools"
release = __version__

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

html_theme = "sphinx_rtd_theme"
