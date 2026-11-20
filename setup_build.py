"""
Script de compilation du module Cython core/_optim_cython.pyx.

Usage :
    python setup_build.py build_ext --inplace

Nécessite un compilateur C (MSVC, MinGW ou clang) et les paquets
`cython` + `setuptools`.
"""

from setuptools import setup
from Cython.Build import cythonize
import numpy as np

setup(
    ext_modules=cythonize(
        "simulateur_trafic/core/_optim_cython.pyx",
        compiler_directives={"language_level": "3"},
    ),
    include_dirs=[np.get_include()],
)
