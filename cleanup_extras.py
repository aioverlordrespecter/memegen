#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clean up extra/duplicate files
"""

import os
from pathlib import Path

icons_dir = Path("weapon_icons")

# Files to remove (old hashed names that are now duplicates, and misc files)
to_remove = [
    'dT1EGjU.png',  # duplicate usp
    'i5Euh7o.png',  # duplicate awp
    'kJhdXGH.png',  # duplicate headshot
    'OsKtcbP.png',  # duplicate wallbang
    'english.png',  # language flags
    'espanol.png',
    'portugues.png',
    'image-1-1024x575.png',  # misc
    'killfeed-generator.jpg',  # misc
    'killfeed-result.png',  # background, not a weapon icon
    'ak47.png',  # old version, we have ak-47.png now
]

print("Cleaning up extra files...")
removed = 0

for filename in to_remove:
    filepath = icons_dir / filename
    if filepath.exists():
        filepath.unlink()
        print(f"  Removed: {filename}")
        removed += 1

print(f"\nRemoved {removed} extra files")
