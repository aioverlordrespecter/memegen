# CS:GO NFT Chat & Killfeed Generator

Generate pixel-perfect CS:GO chat messages and killfeeds using authentic styling from the game.

## 🚀 Quick Start

### Method 1: Web Interface (Easiest)
1. Install dependencies: `pip install flask pillow python-dotenv`
2. Set your OpenAI API key in `.env` file
3. Run: `python chat_builder.py`
4. Open: http://127.0.0.1:5001

### Method 2: HTML/CSS Killfeed (Pixel-Perfect)
1. Install dependencies: `pip install -r requirements.txt`
2. Run demo: `python demo_killfeed.py`
3. Check `output/` folder for generated killfeeds

## ✨ Features

### Chat Generator
- Generate authentic CS:GO chat overlays
- Support for different player colors and teams
- Customizable messages and player names

### Killfeed Generators
- **HTML/CSS Method** (`csgo_killfeed_html.py`) - Pixel-perfect rendering using your csgo.html and csgo.css
- **PIL Method** (`killfeed_generator.py`) - Python-only generator with authentic colors
- **Authentic Method** (`csgo_killfeed_authentic.py`) - Enhanced PIL with weapon icons
- Support for headshots, wallbangs, and multiple weapons
- Customizable team colors (CT blue, T yellow/gold)

## 📁 Project Structure

### Core Files
- `csgo.html` - HTML structure for killfeed (CodePen-style)
- `csgo.css` - Authentic CS:GO styling with exact colors and fonts
- `csgo_killfeed_html.py` - **NEW**: HTML/CSS-based killfeed generator
- `killfeed_generator.py` - PIL-based killfeed with CSS colors
- `csgo_killfeed_authentic.py` - Enhanced killfeed with weapon icons
- `chat_builder.py` - Web interface for chat/killfeed generation
- `demo_killfeed.py` - Demo script showing all features

### Supporting Files
- `csgo_chat_generator.py` - Chat overlay generator
- `templates/` - Web UI templates
- `stratumNo2/` - CS:GO Stratum No2 font files
- `weapon_icons/` - Weapon icon images (AWP, AK47, USP, etc.)
- `requirements.txt` - Python dependencies

## 🎮 Usage Examples

### Generate Killfeed (HTML/CSS Method - Recommended)
```python
from csgo_killfeed_html import generate_killfeed_simple

kills = [
    {
        'killer': 'ProPlayer',
        'victim': 'Enemy1',
        'weapon': 'ak47',      # Options: ak47, awp, usp
        'headshot': True,
        'wallbang': False
    },
    {
        'killer': 'Sniper_God',
        'victim': 'Rusher',
        'weapon': 'awp',
        'headshot': True,
        'wallbang': True
    }
]

generate_killfeed_simple(kills, 'output/my_killfeed.png')
```

### Generate Killfeed (PIL Method)
```python
from killfeed_generator import generate_csgo_killfeed

kills = [
    {
        'killer': 'AWP_God',
        'victim': 'Enemy1',
        'weapon': 'AWP',
        'headshot': True,
        'killer_team': 'ct',
        'victim_team': 't'
    }
]

generate_csgo_killfeed(kills, 'output/killfeed.png', width=400, height=200)
```

## 🎨 Customization

### Adding Weapon Icons
1. Add weapon image to `weapon_icons/` folder (e.g., `weapon_icons/m4a1.png`)
2. Add CSS styling to `csgo.css`:
```css
.weapon.m4a1 {
    margin-top: 8px;
    height: 25px;
    width: 80px;
    background: url(path/to/m4a1.png) no-repeat;
    background-size: cover;
    float: left;
}
```
3. Use in your kills data: `'weapon': 'm4a1'`

### Styling Colors
All colors are defined in `csgo.css` and match authentic CS:GO styling:
- Killer (T): `#ECCE51` (yellow/gold)
- Victim (CT): `#71A6FF` (blue)
- Background: `rgba(0,0,0,0.5)` (semi-transparent black)
- Border: `#B50000` (red)

## 🔧 Dependencies

```bash
pip install -r requirements.txt
```

Main dependencies:
- `Pillow` - Image generation
- `selenium` - HTML rendering (requires Chrome/chromedriver)
- `webdriver-manager` - Automatic chromedriver management
- `html2image` - Alternative HTML rendering method
- `flask` - Web interface
- `python-dotenv` - Environment variables

## 📝 Notes

- The HTML/CSS method provides pixel-perfect results matching the authentic CS:GO styling
- Make sure Chrome and chromedriver are installed for the HTML rendering method
- Fonts are loaded from Google Fonts (Rajdhani) and local Stratum No2 files
- Generated images have transparent backgrounds by default

## 🆕 What's New

- ✅ Integrated `csgo.html` and `csgo.css` for pixel-perfect rendering
- ✅ New `csgo_killfeed_html.py` generator using Selenium
- ✅ Updated color scheme to match CSS exactly
- ✅ Support for headshot and wallbang indicators
- ✅ Demo script for easy testing

