# -*- mode: python ; coding: utf-8 -*-

import os
import sys

a = Analysis(
    ['main.py'],
    pathex=['/Users/shivanshverma/bot/.venv'],
    binaries=[('/opt/homebrew/bin/ffmpeg', 'ffmpeg')],
    datas=[("cogs", "./cogs"),
        ("main.py", "./"),
        ('.env', './'),
        ("serverSetting", "./"),
        ('startup.py', './'),
        ("/Users/shivanshverma/bot/.venv/lib/python3.12/site-packages/dotenv", "dotenv"),
        ("/Users/shivanshverma/bot/.venv/lib/python3.12/site-packages/PyNaCl-1.5.0.dist-info", "PyNaCl"),
        ("/Users/shivanshverma/bot/.venv/lib/python3.12/site-packages/PIL", "PIL"),
        ("/Users/shivanshverma/bot/.venv/lib/python3.12/site-packages/discord", "discord"),
    ],
    hiddenimports = [
        'dotenv',
        'python-dotenv',
        'discord.py',
        'yt_dlp',
        'spotipy',
        'googletrans',
        'PyNaCL',
        'discord.py[voice]',
        'pillow',
        'asyncio',
        'requests',
        'aiohttp',
    ],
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
    name='HeroLauncher',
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
app = BUNDLE(
    exe,
    name='HeroLauncher.app',
    icon=None,
    bundle_identifier=None,
)
