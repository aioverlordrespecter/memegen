#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script to identify and rename weapon icons by examining the website's weapon list
"""

import requests
from bs4 import BeautifulSoup
import re
import os
from urllib.parse import urljoin, urlparse
from pathlib import Path
import json

class WeaponIconMapper:
    def __init__(self, icons_dir="weapon_icons"):
        self.base_url = "https://bindgenerator.app/killfeed-generator/"
        self.icons_dir = Path(icons_dir)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_page(self):
        """Fetch the webpage"""
        print(f"Fetching {self.base_url}...")
        try:
            response = self.session.get(self.base_url, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error: {e}")
            return None

    def extract_weapon_mappings(self, html):
        """Extract weapon names and their corresponding icon URLs"""
        soup = BeautifulSoup(html, 'html.parser')
        mappings = {}

        # Look for weapon selectors, dropdowns, or buttons
        weapon_elements = soup.find_all(class_=re.compile(r'weapon|gun|icon', re.I))

        for elem in weapon_elements:
            # Try to find weapon name
            weapon_name = None
            icon_url = None

            # Check various attributes
            if elem.get('data-weapon'):
                weapon_name = elem.get('data-weapon')
            elif elem.get('data-name'):
                weapon_name = elem.get('data-name')
            elif elem.get('title'):
                weapon_name = elem.get('title')
            elif elem.get('alt'):
                weapon_name = elem.get('alt')

            # Check for text content
            if not weapon_name and elem.text:
                text = elem.text.strip()
                if len(text) < 30 and text:  # Reasonable weapon name length
                    weapon_name = text

            # Find associated image
            img = elem.find('img')
            if img:
                icon_url = img.get('src')
            elif elem.name == 'img':
                icon_url = elem.get('src')

            # Check background-image in style
            style = elem.get('style', '')
            bg_match = re.search(r'background-image:\s*url\(["\']?([^"\'()]+)["\']?\)', style)
            if bg_match:
                icon_url = bg_match.group(1)

            if weapon_name and icon_url:
                full_url = urljoin(self.base_url, icon_url)
                filename = os.path.basename(urlparse(full_url).path)
                weapon_name = self.clean_weapon_name(weapon_name)
                mappings[filename] = weapon_name

        # Also check script tags for weapon data
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                # Look for weapon arrays or objects
                weapon_matches = re.findall(
                    r'["\']([a-z0-9_-]+)["\']:\s*["\']([^"\']*(?:\.png|\.svg))["\']',
                    script.string,
                    re.I
                )
                for weapon, icon_path in weapon_matches:
                    filename = os.path.basename(icon_path)
                    weapon_name = self.clean_weapon_name(weapon)
                    if filename not in mappings:
                        mappings[filename] = weapon_name

        return mappings

    def clean_weapon_name(self, name):
        """Clean and normalize weapon name"""
        # Remove extra whitespace and special chars
        name = re.sub(r'[^\w\s-]', '', name)
        name = name.strip().lower()
        # Replace spaces with underscores
        name = re.sub(r'\s+', '_', name)
        # Remove common prefixes
        name = re.sub(r'^(weapon_|gun_|icon_)', '', name)
        return name

    def create_mapping_file(self):
        """Create a manual mapping file template"""
        print("\nCreating manual mapping template...")

        # Get all icon files in the directory
        icon_files = sorted([f.name for f in self.icons_dir.glob('*.png') if not f.name.startswith('.')])

        # Common CS:GO weapons
        weapon_names = [
            'ak47', 'awp', 'm4a4', 'm4a1_s', 'usp_s', 'glock', 'deagle',
            'p250', 'famas', 'galil', 'aug', 'sg553', 'mac10', 'mp9',
            'mp7', 'ump45', 'p90', 'bizon', 'nova', 'xm1014', 'mag7',
            'sawedoff', 'm249', 'negev', 'zeus', 'knife', 'c4', 'hegrenade',
            'flashbang', 'smokegrenade', 'molotov', 'incgrenade', 'decoy',
            'headshot', 'wallbang', 'inferno', 'scout', 'scar20', 'g3sg1',
            'fiveseven', 'tec9', 'cz75a', 'revolver', 'mp5sd'
        ]

        mapping = {}
        for icon in icon_files:
            mapping[icon] = "weapon_name_here"

        mapping_file = self.icons_dir / 'weapon_mapping.json'
        with open(mapping_file, 'w') as f:
            json.dump(mapping, f, indent=2)

        print(f"Created template: {mapping_file}")
        print("\nAvailable CS:GO weapon names:")
        print(", ".join(weapon_names))
        print("\nInstructions:")
        print("1. Open weapon_mapping.json")
        print("2. Open each .png file to see what weapon it is")
        print("3. Replace 'weapon_name_here' with the actual weapon name")
        print("4. Run this script again with --rename flag")

    def rename_from_mapping(self, mapping_file="weapon_icons/weapon_mapping.json"):
        """Rename icons based on manual mapping file"""
        if not os.path.exists(mapping_file):
            print(f"Error: {mapping_file} not found")
            return

        with open(mapping_file, 'r') as f:
            mappings = json.load(f)

        print("Renaming icons based on mapping...")
        renamed = 0

        for old_name, new_name in mappings.items():
            if new_name == "weapon_name_here" or not new_name:
                continue

            old_path = self.icons_dir / old_name
            if not old_path.exists():
                continue

            # Ensure .png extension
            if not new_name.endswith('.png'):
                new_name = f"{new_name}.png"

            new_path = self.icons_dir / new_name

            # Skip if already named correctly
            if old_path == new_path:
                continue

            # Avoid overwriting existing files
            if new_path.exists():
                print(f"  Skipped {old_name} -> {new_name} (already exists)")
                continue

            old_path.rename(new_path)
            print(f"  Renamed: {old_name} -> {new_name}")
            renamed += 1

        print(f"\nRenamed {renamed} icons")

    def analyze_icons(self):
        """Main analysis method"""
        print("=" * 60)
        print("CS:GO Weapon Icon Mapper")
        print("=" * 60)

        html = self.fetch_page()
        if not html:
            print("Failed to fetch page")
            return

        print("\nSearching for weapon-to-icon mappings...")
        mappings = self.extract_weapon_mappings(html)

        if mappings:
            print(f"\nFound {len(mappings)} weapon mappings:")
            for icon_file, weapon_name in sorted(mappings.items()):
                print(f"  {icon_file} -> {weapon_name}")

            # Apply renames
            print("\nApplying automatic renames...")
            for old_name, weapon_name in mappings.items():
                old_path = self.icons_dir / old_name
                if old_path.exists():
                    new_name = f"{weapon_name}.png"
                    new_path = self.icons_dir / new_name

                    if not new_path.exists():
                        old_path.rename(new_path)
                        print(f"  Renamed: {old_name} -> {new_name}")
        else:
            print("No automatic mappings found.")
            print("Creating manual mapping template...")
            self.create_mapping_file()

def main():
    import sys

    mapper = WeaponIconMapper()

    if len(sys.argv) > 1 and sys.argv[1] == '--rename':
        mapper.rename_from_mapping()
    elif len(sys.argv) > 1 and sys.argv[1] == '--template':
        mapper.create_mapping_file()
    else:
        mapper.analyze_icons()

if __name__ == "__main__":
    main()
