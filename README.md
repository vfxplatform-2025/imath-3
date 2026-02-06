# imath 3.2.0 (Major v3)

VFX Platform 2025 compatible build package for imath.

## Package Information

- **Package Name**: imath
- **Version**: 3.2.0
- **Major Version**: 3
- **Repository**: vfxplatform-2025/imath-3
- **Description**: Imath: C++ library of 2D and 3D vector, matrix, math utilities

## Build Instructions

```bash
rez-build -i
```

## Package Structure

```
imath/
├── 3.2.0/
│   ├── package.py      # Rez package configuration
│   ├── rezbuild.py     # Build script
│   ├── get_source.sh   # Source download script (if applicable)
│   └── README.md       # This file
```

## Installation

When built with `install` target, installs to: `/core/Linux/APPZ/packages/imath/3.2.0`

## Version Strategy

This repository contains **Major Version 3** of imath. Different major versions are maintained in separate repositories:

- Major v3: `vfxplatform-2025/imath-3`

## VFX Platform 2025

This package is part of the VFX Platform 2025 initiative, ensuring compatibility across the VFX industry standard software stack.
