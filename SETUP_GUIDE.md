# CS:GO Killfeed Generator - Setup Guide

## 📦 Installation

### Step 1: Install Python Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- `Pillow` - For image manipulation
- `selenium` - For HTML/CSS rendering
- `webdriver-manager` - Automatic chromedriver management
- `html2image` - Alternative rendering method

### Step 2: Install Chrome/ChromeDriver

#### Windows:
1. **Option A: Automatic (Recommended)**
   - The `webdriver-manager` package will automatically download chromedriver
   - Just run the demo and it will handle everything!

2. **Option B: Manual**
   - Download Chrome: https://www.google.com/chrome/
   - Download ChromeDriver: https://chromedriver.chromium.org/
   - Add chromedriver to your PATH

#### macOS:
```bash
brew install chromedriver
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install chromium-chromedriver

# Or download manually
wget https://chromedriver.storage.googleapis.com/LATEST_RELEASE
```

### Step 3: Verify Installation
```bash
python demo_killfeed.py
```

If everything is set up correctly, you should see:
```
✅ Generated killfeed: output/basic_killfeed.png
✅ Generated killfeed: output/advanced_killfeed.png
✅ Generated killfeed: output/wide_killfeed.png
```

## 🚀 Quick Start

### Option 1: Command Line
```python
from csgo_killfeed_html import generate_killfeed_simple

kills = [
    {'killer': 'ProPlayer', 'victim': 'Enemy', 'weapon': 'ak47', 'headshot': True}
]

generate_killfeed_simple(kills, 'my_killfeed.png')
```

### Option 2: Web Interface
```bash
python chat_builder.py
```
Then open: http://127.0.0.1:5001

## 🔧 Troubleshooting

### Issue: "ChromeDriver not found"
**Solution:**
```bash
pip install webdriver-manager
```

Then update the code to use automatic driver management:
```python
from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)
```

### Issue: "selenium module not found"
**Solution:**
```bash
pip install selenium
```

### Issue: "Connection refused" or browser won't start
**Solution:**
1. Make sure Chrome is installed
2. Try using html2image instead:
```python
from csgo_killfeed_html import generate_killfeed_html2image

generate_killfeed_html2image(kills, 'output.png')
```

### Issue: Fonts not loading correctly
**Solution:**
1. Check that `stratumNo2/` folder exists with font files
2. Fonts are also loaded from Google Fonts as fallback
3. The HTML generator uses web fonts automatically

## 🎨 Customization Guide

### Adding New Weapons

1. **Add weapon icon image:**
   - Save to `weapon_icons/m4a1.png`
   - Recommended size: 80x25px (or maintain aspect ratio)

2. **Add CSS styling:**
   Open `csgo.css` and add:
   ```css
   .weapon.m4a1 {
       margin-top: 8px;
       height: 25px;
       width: 80px;
       background: url(http://example.com/m4a1.png) no-repeat;
       background-size: cover;
       float: left;
   }
   ```

3. **Use in your code:**
   ```python
   {'killer': 'Player', 'victim': 'Enemy', 'weapon': 'm4a1'}
   ```

### Changing Colors

Edit `csgo.css`:
```css
.killer {
    color: #ECCE51;  /* Killer name color (T - gold) */
}

.killed {
    color: #71A6FF;  /* Victim name color (CT - blue) */
}

.killFeed {
    background: rgba(0,0,0,0.5);  /* Background */
    border: 2px #B50000 solid;    /* Border color */
}
```

## 📚 Usage Examples

### Example 1: Simple Killfeed
```python
from csgo_killfeed_html import generate_killfeed_simple

kills = [
    {'killer': 'Player1', 'victim': 'Enemy1', 'weapon': 'ak47'},
    {'killer': 'Player2', 'victim': 'Enemy2', 'weapon': 'awp', 'headshot': True}
]

generate_killfeed_simple(kills, 'simple_killfeed.png')
```

### Example 2: Advanced with Modifiers
```python
kills = [
    {
        'killer': 'ProSniper',
        'victim': 'Rusher',
        'weapon': 'awp',
        'headshot': True,
        'wallbang': True
    },
    {
        'killer': 'AK_Master',
        'victim': 'Camper',
        'weapon': 'ak47',
        'headshot': True,
        'wallbang': False
    }
]

generate_killfeed_simple(kills, 'advanced_killfeed.png')
```

### Example 3: Custom Sizing
```python
from csgo_killfeed_html import generate_killfeed_with_browser

generate_killfeed_with_browser(kills, 'wide_killfeed.png', width=1200)
```

## 💡 Tips & Best Practices

1. **Use lowercase weapon names**: `'ak47'`, `'awp'`, `'usp'`
2. **Keep player names reasonable length**: Very long names may overflow
3. **Test with different kill counts**: 3-5 kills looks best
4. **Use headshot/wallbang sparingly**: Too many modifiers can look cluttered
5. **Match weapon names to CSS classes**: Check `csgo.css` for available weapons

## 🐛 Known Issues

1. **First run may be slow**: Chrome needs to download/start (subsequent runs are faster)
2. **Font loading**: Wait 1-2 seconds for Google Fonts to load properly
3. **Transparency**: Some viewers may show transparent areas as white/black

## 📞 Need Help?

If you're still having issues:
1. Check that all dependencies are installed: `pip list`
2. Verify Chrome is installed and accessible
3. Try the PIL-based generators as fallback
4. Check the `output/` folder for error screenshots

## 🎯 Next Steps

Once everything works:
1. Customize colors in `csgo.css`
2. Add more weapon icons to `weapon_icons/`
3. Create your own killfeed templates
4. Integrate into your NFT workflow

Happy generating! 🎮

