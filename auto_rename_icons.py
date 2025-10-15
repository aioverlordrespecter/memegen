#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatically rename weapon icons based on the CSS mappings
"""

import re
import os
from pathlib import Path
from urllib.parse import urlparse

def extract_mappings_from_css(css_file):
    """Extract weapon name to icon URL mappings from CSS"""
    with open(css_file, 'r', encoding='utf-8') as f:
        css_content = f.read()

    # Pattern: .weapon-name { ... background: url("...") ... }
    pattern = r'\.([a-z0-9-]+)\s*\{[^}]*background(?:-image)?:\s*url\(["\']?([^"\'()]+)["\']?\)'

    matches = re.findall(pattern, css_content, re.IGNORECASE)

    mappings = {}
    for weapon_name, icon_url in matches:
        # Extract the filename from the URL
        filename = os.path.basename(urlparse(icon_url).path)
        mappings[filename] = weapon_name

    return mappings

def rename_icons(icons_dir, mappings):
    """Rename icon files based on mappings"""
    icons_dir = Path(icons_dir)

    renamed = 0
    skipped = 0

    print("=" * 60)
    print("Renaming weapon icons...")
    print("=" * 60 + "\n")

    for old_filename, weapon_name in mappings.items():
        old_path = icons_dir / old_filename

        if not old_path.exists():
            continue

        # Create new filename
        new_filename = f"{weapon_name}.png"
        new_path = icons_dir / new_filename

        # Skip if already named correctly
        if old_path == new_path:
            print(f"  OK: {new_filename}")
            skipped += 1
            continue

        # Skip if target already exists
        if new_path.exists():
            print(f"  SKIP: {old_filename} -> {new_filename} (target exists)")
            skipped += 1
            continue

        # Rename the file
        try:
            old_path.rename(new_path)
            print(f"  RENAMED: {old_filename} -> {new_filename}")
            renamed += 1
        except Exception as e:
            print(f"  ERROR: {old_filename} - {e}")

    # Also extract special icons (headshot, wallbang, etc.)
    special_icons = [
        'headshot', 'flashbang-assist', 'blinded', 'smoke-killfeed',
        'no-scope', 'wallbang'
    ]

    print("\n" + "-" * 60)
    print(f"Renamed {renamed} files")
    print(f"Skipped {skipped} files (already named or target exists)")
    print("-" * 60)

def main():
    css_file = "weapon_icons/killfeed.css"
    icons_dir = "weapon_icons"

    if not os.path.exists(css_file):
        print(f"Error: {css_file} not found!")
        return

    print("Extracting mappings from CSS...")
    mappings = extract_mappings_from_css(css_file)

    print(f"Found {len(mappings)} weapon icon mappings\n")

    rename_icons(icons_dir, mappings)

    print("\n" + "=" * 60)
    print("Done! Check your weapon_icons folder")
    print("=" * 60)

if __name__ == "__main__":
    main()
