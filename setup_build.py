"""
Script de compilation du module Cython core/_optim_cython.pyx.

Usage :
    python setup_build.py build_ext --inplace
    python setup_build.py build_ext --inplace --compiler=mingw32   (MinGW-w64)

Nécessite un compilateur C (MSVC, MinGW ou clang) et les paquets
`cython` + `setuptools`.
"""

import sys

import numpy as np
from Cython.Build import cythonize
from setuptools import Extension, setup

# -O3 pour GCC/MinGW ; avec MSVC, setuptools utilise déjà /O2.
ARGS_COMPILATION = ["-O3"] if "mingw32" in sys.argv else []

extension = Extension(
    "simulateur_trafic.core._optim_cython",
    ["simulateur_trafic/core/_optim_cython.pyx"],
    include_dirs=[np.get_include()],
    extra_compile_args=ARGS_COMPILATION,
)

setup(
    ext_modules=cythonize(extension, compiler_directives={"language_level": "3"}),
)
