"""
Simple test to verify HTML/CSS rendering is working
This should generate a killfeed with the exact CSS styling and external weapon icons
"""

from csgo_killfeed_html import generate_killfeed_simple
import os

os.makedirs('output', exist_ok=True)

print("🎮 Testing HTML/CSS Killfeed Generator")
print("=" * 60)

# Simple test with weapons that have CSS definitions
kills = [
    {
        'killer': 'banned',
        'victim': 'storM',
        'weapon': 'ak47',
        'headshot': False,
        'wallbang': False
    },
    {
        'killer': 'FaZe TrickshoT',
        'victim': 'Mrots',
        'weapon': 'awp',
        'headshot': True,
        'wallbang': True
    },
    {
        'killer': 'HACKS ARE SWEET',
        'victim': 'legitPlayer',
        'weapon': 'usp',
        'headshot': True,
        'wallbang': True
    }
]

print("\nGenerating killfeed with HTML/CSS method...")
print("This should use:")
print("  ✓ Rajdhani font from Google Fonts")
print("  ✓ Weapon icons from imgur (not local awp.png)")
print("  ✓ Exact CSS styling from csgo.css")
print()

try:
    result = generate_killfeed_simple(kills, 'output/test_html_css.png')
    if result:
        print(f"\n✅ SUCCESS! Generated: {result}")
        print("\n📝 Check output/test_html_css.png")
        print("   It should have:")
        print("   - Rajdhani font")
        print("   - Weapon icons from imgur URLs")
        print("   - #ECCE51 (gold) killer names")
        print("   - #71A6FF (blue) victim names")
        print("   - Red borders")
    else:
        print("\n❌ Generator returned None")
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTrying to diagnose the issue...")
    
    # Check if dependencies are installed
    try:
        import selenium
        print("✓ Selenium is installed")
    except:
        print("✗ Selenium not installed - run: pip install selenium")
    
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        print("✓ webdriver-manager is installed")
    except:
        print("✗ webdriver-manager not installed - run: pip install webdriver-manager")
    
    # Check if CSS file exists
    if os.path.exists('csgo.css'):
        print("✓ csgo.css found")
    else:
        print("✗ csgo.css not found!")

