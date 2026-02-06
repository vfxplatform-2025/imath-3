# -*- coding: utf-8 -*-
name = "imath"
version = "3.2.0"
authors = ["Academy Software Foundation"]
description = "Imath: C++ library of 2D and 3D vector, matrix, math utilities"

variants = [
    ["python-3.10"],
    ["python-3.11"],
    ["python-3.12"],
    ["python-3.13"],
]

requires = [
    "pybind11-2.11.1",
    "boost-1.85.0",
    "numpy-2.2.6",
]

build_requires = [
    "cmake-3.26.5",
    "gcc-11.5.0",
]

build_command = "python {root}/rezbuild.py {install}"

def commands():
    import os
    env.IMATH_ROOT = "{root}"
    env.CPATH.prepend("{root}/include")
    env.LD_LIBRARY_PATH.prepend("{root}/lib64")
    env.LIBRARY_PATH.prepend("{root}/lib64")
    env.CMAKE_PREFIX_PATH.prepend("{root}")
    env.PKG_CONFIG_PATH.prepend("{root}/lib64/pkgconfig")
    py_ver = os.environ.get("REZ_PYTHON_MAJOR_VERSION", "3")
    py_minor = os.environ.get("REZ_PYTHON_MINOR_VERSION", "13")
    env.PYTHONPATH.prepend(f"{{root}}/lib/python{py_ver}.{py_minor}/site-packages")
