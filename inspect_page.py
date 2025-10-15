#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deep inspection of the killfeed generator page
"""

import requests
from bs4 import BeautifulSoup
import re
import json

url = "https://bindgenerator.app/killfeed-generator/"

print("Fetching page...")
response = requests.get(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
})

soup = BeautifulSoup(response.text, 'html.parser')

print("\n" + "="*60)
print("SEARCHING FOR WEAPON ELEMENTS")
print("="*60)

# Look for select/option elements
print("\n1. SELECT ELEMENTS:")
for select in soup.find_all('select'):
    select_id = select.get('id', 'no-id')
    print(f"\n  Select ID: {select_id}")
    if 'weapon' in select_id.lower() or 'gun' in select_id.lower():
        print("  ^ WEAPON RELATED ^")
        for option in select.find_all('option')[:10]:  # First 10
            print(f"    - {option.get('value', 'no-value')}: {option.text.strip()}")

# Look for divs with weapon classes
print("\n2. ELEMENTS WITH 'WEAPON' IN CLASS:")
weapon_divs = soup.find_all(class_=re.compile(r'weapon', re.I))
for div in weapon_divs[:5]:
    print(f"  Class: {div.get('class')}")
    print(f"  Content: {div.text.strip()[:100]}")
    print()

# Look for buttons or clickable elements
print("\n3. BUTTONS/CLICKABLE WEAPON ELEMENTS:")
buttons = soup.find_all(['button', 'div', 'span'], class_=re.compile(r'weapon|gun|icon', re.I))
for btn in buttons[:10]:
    print(f"  Tag: {btn.name}, Class: {btn.get('class')}")
    print(f"  Data attrs: {[k for k in btn.attrs.keys() if k.startswith('data-')]}")
    if btn.find('img'):
        print(f"  Has image: {btn.find('img').get('src', '')}")
    print()

# Search in scripts for weapon data
print("\n4. WEAPON DATA IN SCRIPTS:")
scripts = soup.find_all('script')
for script in scripts:
    if script.string and ('weapon' in script.string.lower()[:500]):
        # Print first 500 chars that contain 'weapon'
        text = script.string
        idx = text.lower().find('weapon')
        if idx != -1:
            snippet = text[max(0, idx-100):min(len(text), idx+400)]
            print(f"  Found weapon reference:")
            print(f"  ...{snippet}...")
            print()

# Look for lists of weapons
print("\n5. LISTS (UL/OL):")
lists = soup.find_all(['ul', 'ol'])
for lst in lists[:5]:
    items = lst.find_all('li')
    if len(items) > 3:
        print(f"  List with {len(items)} items:")
        for item in items[:5]:
            print(f"    - {item.text.strip()[:50]}")
        print()

# Save full HTML for manual inspection
with open('weapon_icons/page_source.html', 'w', encoding='utf-8') as f:
    f.write(response.text)

print("\n" + "="*60)
print(f"Full page source saved to: weapon_icons/page_source.html")
print("="*60)
