# CS:GO Weapon Icons

Successfully downloaded and renamed all weapon icons from bindgenerator.app/killfeed-generator/

## Downloaded Icons

### Weapons - Rifles
- `ak-47.png` - AK-47
- `m4a4.png` - M4A4
- `m4a1s.png` - M4A1-S
- `aug.png` - AUG
- `famas.png` - FAMAS
- `galil.png` - Galil AR
- `sg.png` - SG 553

### Weapons - Sniper Rifles
- `awp.png` - AWP
- `ssg.png` - SSG 08 (Scout)
- `scar20.png` - SCAR-20
- `g3sg1.png` - G3SG1

### Weapons - SMGs
- `mac10.png` - MAC-10
- `mp9.png` - MP9
- `mp7.png` - MP7
- `mp5.png` - MP5-SD
- `ump.png` - UMP-45
- `p90.png` - P90
- `bizon.png` - PP-Bizon

### Weapons - Pistols
- `usp.png` - USP-S
- `glock.png` - Glock-18
- `p2000.png` - P2000
- `p250.png` - P250
- `deagle.png` - Desert Eagle
- `revolver.png` - R8 Revolver
- `elite.png` - Dual Berettas
- `cz.png` - CZ75-Auto
- `fiveseven.png` - Five-SeveN
- `tec9.png` - Tec-9

### Weapons - Shotguns
- `nova.png` - Nova
- `xm1014.png` - XM1014
- `mag7.png` - MAG-7
- `sawed.png` - Sawed-Off

### Weapons - Heavy
- `m249.png` - M249
- `negev.png` - Negev

### Weapons - Knives
- `bayonet.png` - Bayonet
- `flip.png` - Flip Knife
- `gut.png` - Gut Knife
- `karambit.png` - Karambit
- `m9bayonet.png` - M9 Bayonet
- `knifetr.png` - Default T Knife
- `knifect.png` - Default CT Knife

### Special Icons
- `headshot.png` - Headshot indicator
- `wallbang.png` - Wallbang indicator
- `no-scope.png` - No-scope indicator
- `flashbang-assist.png` - Flash assist
- `blinded.png` - Blinded indicator
- `smoke-killfeed.png` - Smoke kill

### Other
- `hegranade.png` - HE Grenade
- `zeus.png` - Zeus x27
- `suicide.png` - Suicide
- `burned.png` - Fire/Molotov kill

## Scripts Created

1. **download_weapon_icons.py** - Main downloader script
   - Automatically fetches all icons from bindgenerator.app
   - Saves to weapon_icons/ folder

2. **auto_rename_icons.py** - Icon renamer
   - Parses the CSS to find weapon-to-icon mappings
   - Renames all hashed filenames to proper weapon names

3. **cleanup_extras.py** - Cleanup utility
   - Removes duplicate and non-weapon files

## Usage in Your Code

The icons are ready to use in your killfeed generator:

```python
# Example from csgo_killfeed_authentic.py line 186
icon_path = f"weapon_icons/{weapon.lower()}.png"
if os.path.exists(icon_path):
    weapon_icon = Image.open(icon_path)
    # Use the icon...
```

All icons are white/transparent and sized appropriately for killfeed display.
