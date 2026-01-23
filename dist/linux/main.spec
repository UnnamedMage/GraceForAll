# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from pathlib import Path

# Obtener la ruta base del proyecto de manera alternativa
# Usamos sys.argv[0] que contiene la ruta al script que se está ejecutando
if getattr(sys, 'frozen', False):
    # Si estamos en modo ejecutable
    project_path = Path(sys.executable).parent
else:
    # Si estamos en modo construcción
    project_path = Path(sys.argv[0]).resolve().parent.parent.parent

a = Analysis(
    [str(project_path / 'src' / 'main.py')],
    pathex=[str(project_path), str(project_path / 'src')],
    binaries=[],
    datas=[
        (str(project_path / 'src' / 'ui'), 'ui'),
        (str(project_path / 'src' / 'Qtive'), 'Qtive'),
        (str(project_path / 'src' / 'core'), 'core'),
        (str(project_path / 'src' / 'common'), 'common'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='GraceForAll',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)