import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

basedir = '/home/oddv/Documentos/Projects/tesisJosePadron'

a = Analysis(
    ['src/main.py'],
    pathex=[basedir],
    binaries=[],
    datas=[
        (os.path.join(basedir, 'src', 'assets'), 'src/assets'),
        (os.path.join(basedir, 'src', 'styles'), 'src/styles'),
    ],
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'werkzeug.security',
        'werkzeug',
        'matplotlib',
        'matplotlib.backends.backend_qtagg',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='FundacionCreandoMiVidaOS',
    debug=False,
    bootloader_ignore_signals=False,
    console=False,
    disable_integrated_encoding=False,
)
