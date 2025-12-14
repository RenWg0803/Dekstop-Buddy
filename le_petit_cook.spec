# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['le_petit_cook.py'],
    pathex=[],
    binaries=[],
    datas=[('buddy_idle.png', '.'), ('buddy_walking.gif', '.'), ('buddy_jumping.gif', '.'), ('buddy_sleep.gif', '.'), ('buddy_sleep.png', '.'), ('bubble.png', '.')],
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
    name='le_petit_cook',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
