#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extract all weapon names and their mappings from the page
"""

import requests
from bs4 import BeautifulSoup
import re

url = "https://bindgenerator.app/killfeed-generator/"

print("Fetching page...")
response = requests.get(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})

soup = BeautifulSoup(response.text, 'html.parser')

print("\n" + "="*60)
print("EXTRACTING ALL WEAPONS")
print("="*60 + "\n")

# Find the weapon select element
weapon_select = soup.find('select', id='weapon-killer')

if weapon_select:
    weapons = []
    for option in weapon_select.find_all('option'):
        value = option.get('value', '')
        name = option.text.strip()
        if value and value != 'default':
            weapons.append((value, name))

    print(f"Found {len(weapons)} weapons:\n")
    for value, name in weapons:
        print(f"  {value:20s} -> {name}")

    print("\n" + "="*60)
    print("WEAPON LIST (for renaming)")
    print("="*60 + "\n")

    for value, name in weapons:
        print(value)
else:
    print("Weapon select not found!")

# Now let's check if the CSS defines weapon icon backgrounds
print("\n\n" + "="*60)
print("CHECKING CSS FOR WEAPON ICON PATTERNS")
print("="*60 + "\n")

# Look for killfeed.css
css_link = soup.find('link', href=re.compile(r'killfeed\.css'))
if css_link:
    css_url = css_link.get('href')
    print(f"Found killfeed CSS: {css_url}\n")

    # Fetch the CSS
    if not css_url.startswith('http'):
        if css_url.startswith('//'):
            css_url = 'https:' + css_url
        elif css_url.startswith('/'):
            css_url = 'https://bindgenerator.app' + css_url

    try:
        css_response = requests.get(css_url)
        css_content = css_response.text

        # Look for background-image patterns
        icon_patterns = re.findall(
            r'\.weapon-([a-z0-9-]+)[^{]*{[^}]*background-image:\s*url\(["\']?([^"\'()]+)["\']?\)',
            css_content,
            re.I
        )

        if icon_patterns:
            print("Found weapon icon mappings in CSS:\n")
            for weapon, icon_url in icon_patterns:
                print(f"  {weapon:20s} -> {icon_url}")
        else:
            # Try alternative pattern
            print("Looking for alternative patterns...")

            # Save CSS for manual inspection
            with open('weapon_icons/killfeed.css', 'w', encoding='utf-8') as f:
                f.write(css_content)
            print(f"\nCSS saved to: weapon_icons/killfeed.css")

            # Find all URL references
            all_urls = re.findall(r'url\(["\']?([^"\'()]+)["\']?\)', css_content)
            print(f"\nFound {len(all_urls)} URL references in CSS")

            # Filter for images
            image_urls = [url for url in all_urls if any(ext in url.lower() for ext in ['.png', '.svg', '.jpg'])]
            print(f"Found {len(image_urls)} image URLs:\n")
            for url in image_urls[:20]:  # Show first 20
                print(f"  {url}")

    except Exception as e:
        print(f"Error fetching CSS: {e}")
