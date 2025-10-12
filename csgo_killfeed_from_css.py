"""
CS:GO Killfeed Generator using PIL but reading styling/icons from CSS
No browser required - downloads weapon icons from imgur URLs in CSS
"""

from PIL import Image, ImageDraw, ImageFont
import os
import re
import requests
from io import BytesIO

def parse_css_colors(css_content):
    """Extract colors from CSS"""
    colors = {}
    
    # Find killer color
    killer_match = re.search(r'\.killer\s*\{[^}]*color:\s*([^;]+);', css_content)
    if killer_match:
        colors['killer'] = killer_match.group(1).strip()
    
    # Find victim/killed color
    killed_match = re.search(r'\.killed\s*\{[^}]*color:\s*([^;]+);', css_content)
    if killed_match:
        colors['killed'] = killed_match.group(1).strip()
    
    # Find background
    bg_match = re.search(r'\.killFeed\s*\{[^}]*background:\s*([^;]+);', css_content)
    if bg_match:
        colors['background'] = bg_match.group(1).strip()
    
    # Find border
    border_match = re.search(r'border:\s*[^;]*\s+([#\w]+)\s+solid', css_content)
    if border_match:
        colors['border'] = border_match.group(1).strip()
    
    return colors

def parse_weapon_urls(css_content):
    """Extract weapon icon URLs from CSS"""
    weapons = {}
    
    # Find all weapon class definitions
    weapon_pattern = r'\.weapon\.(\w+)\s*\{[^}]*background(?:-image)?:\s*url\(["\']?([^"\')\s]+)["\']?\)'
    matches = re.finditer(weapon_pattern, css_content)
    
    for match in matches:
        weapon_name = match.group(1)
        url = match.group(2)
        weapons[weapon_name] = url
        print(f"   Found weapon: {weapon_name} -> {url}")
    
    return weapons

def hex_to_rgba(hex_color):
    """Convert hex color to RGBA tuple"""
    hex_color = hex_color.strip('#')
    if len(hex_color) == 6:
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4)) + (255,)
    return (255, 255, 255, 255)

def rgba_to_tuple(rgba_str):
    """Convert rgba(r,g,b,a) string to tuple"""
    match = re.search(r'rgba?\(([^)]+)\)', rgba_str)
    if match:
        values = [float(x.strip()) for x in match.group(1).split(',')]
        if len(values) == 4:
            # Convert alpha from 0-1 to 0-255
            return (int(values[0]), int(values[1]), int(values[2]), int(values[3] * 255))
        elif len(values) == 3:
            return (int(values[0]), int(values[1]), int(values[2]), 255)
    return (0, 0, 0, 128)

def download_weapon_icon(url, weapon_name):
    """Download weapon icon from URL or load from local file"""
    # First try local file
    local_path = f"weapon_icons/{weapon_name}.png"
    if os.path.exists(local_path):
        try:
            img = Image.open(local_path)
            img = img.resize((80, 25), Image.Resampling.LANCZOS)
            print(f"   ✅ {weapon_name} (from local file)")
            return img
        except Exception as e:
            print(f"   ⚠️  Local file failed: {e}")
    
    # Try downloading from URL
    try:
        # Handle imgur URLs (they might be http)
        if 'imgur' in url:
            url = url.replace('http://', 'https://')
        
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content))
            # Resize to match CSS size (80x25)
            img = img.resize((80, 25), Image.Resampling.LANCZOS)
            print(f"   ✅ {weapon_name} (from {url})")
            return img
        else:
            print(f"   ❌ {weapon_name} - HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ {weapon_name} - {type(e).__name__}: {str(e)[:50]}")
    return None

def generate_killfeed_from_css(kills, output_path, width=800, height=None):
    """
    Generate killfeed using styling and weapon icons from csgo.css
    No browser required - pure PIL rendering
    """
    
    print("🎮 Generating killfeed from CSS...")
    
    # Read and parse CSS
    if not os.path.exists('csgo.css'):
        print("❌ csgo.css not found!")
        return None
    
    with open('csgo.css', 'r') as f:
        css_content = f.read()
    
    print("\n📋 Parsing CSS...")
    colors = parse_css_colors(css_content)
    weapon_urls = parse_weapon_urls(css_content)
    
    # Convert colors to RGBA
    killer_color = hex_to_rgba(colors.get('killer', '#ECCE51'))
    victim_color = hex_to_rgba(colors.get('killed', '#71A6FF'))
    bg_color = rgba_to_tuple(colors.get('background', 'rgba(0,0,0,0.5)'))
    # Force background to be 50% transparent (alpha = 128)
    bg_color = (bg_color[0], bg_color[1], bg_color[2], 128)
    border_color = hex_to_rgba(colors.get('border', '#B50000'))
    
    print(f"\n🎨 Colors:")
    print(f"   Killer: {colors.get('killer', '#ECCE51')} -> {killer_color}")
    print(f"   Victim: {colors.get('killed', '#71A6FF')} -> {victim_color}")
    print(f"   Border: {colors.get('border', '#B50000')} -> {border_color}")
    
    # Download weapon icons
    print(f"\n🔫 Loading weapon icons...")
    weapon_icons = {}
    for weapon_name, url in weapon_urls.items():
        icon = download_weapon_icon(url, weapon_name)
        if icon:
            weapon_icons[weapon_name] = icon
    
    # Load modifier icons (headshot and wallbang)
    print(f"\n🎯 Loading modifier icons...")
    modifier_icons = {}
    
    # Headshot icon (22x22 from CSS)
    headshot_path = "weapon_icons/headshot.png"
    if os.path.exists(headshot_path):
        try:
            hs_icon = Image.open(headshot_path)
            hs_icon = hs_icon.resize((22, 22), Image.Resampling.LANCZOS)
            if hs_icon.mode != 'RGBA':
                hs_icon = hs_icon.convert('RGBA')
            modifier_icons['headshot'] = hs_icon
            print(f"   ✅ headshot icon (from local file)")
        except Exception as e:
            print(f"   ❌ headshot icon failed: {e}")
    else:
        print(f"   ⚠️  headshot.png not found (will use text)")
    
    # Wallbang icon (22x22 from CSS)
    wallbang_path = "weapon_icons/wallbang.png"
    if os.path.exists(wallbang_path):
        try:
            wb_icon = Image.open(wallbang_path)
            wb_icon = wb_icon.resize((22, 22), Image.Resampling.LANCZOS)
            if wb_icon.mode != 'RGBA':
                wb_icon = wb_icon.convert('RGBA')
            modifier_icons['wallbang'] = wb_icon
            print(f"   ✅ wallbang icon (from local file)")
        except Exception as e:
            print(f"   ❌ wallbang icon failed: {e}")
    else:
        print(f"   ⚠️  wallbang.png not found (will use text)")
    
    # Load font (Rajdhani Bold)
    try:
        # Use Rajdhani Bold for stronger appearance
        font = ImageFont.truetype("Rajdhani/Rajdhani-Bold.ttf", 18)
        print(f"✅ Using Rajdhani Bold font")
    except:
        try:
            # Fallback to SemiBold
            font = ImageFont.truetype("Rajdhani/Rajdhani-SemiBold.ttf", 18)
            print(f"✅ Using Rajdhani SemiBold font (fallback)")
        except:
            try:
                # Fallback to Stratum
                font = ImageFont.truetype("stratumNo2/stratumno2_regular.otf", 16)
                print(f"⚠️  Using Stratum font (fallback)")
            except:
                font = ImageFont.load_default()
                print(f"⚠️  Using default font (fallback)")
    
    # Calculate height if not provided
    if height is None:
        line_height = 55  # Similar to CSS (40px + 15px margin)
        height = len(kills) * line_height + 40
    
    # Create transparent image
    img = Image.new('RGBA', (width, height), (1, 10, 19, 255))  # Dark blue background like CSS body
    draw = ImageDraw.Draw(img)
    
    # Generate killfeeds
    print(f"\n📸 Rendering {len(kills)} kills...")
    
    line_height = 55
    start_y = 20
    
    for i, kill in enumerate(kills):
        y_pos = start_y + i * line_height
        
        killer = kill.get('killer', 'Player1')
        victim = kill.get('victim', 'Player2')
        weapon = kill.get('weapon', 'ak47').lower()
        headshot = kill.get('headshot', False)
        wallbang = kill.get('wallbang', False)
        
        # Calculate component widths
        killer_bbox = draw.textbbox((0, 0), killer, font=font)
        killer_width = killer_bbox[2] - killer_bbox[0]

        victim_bbox = draw.textbbox((0, 0), victim, font=font)
        victim_width = victim_bbox[2] - victim_bbox[0]

        weapon_width = 80  # From CSS
        icon_spacing = 10  # Reduced from 20 to bring icons closer
        modifier_spacing = 3  # Spacing between modifier icons

        # Calculate total width including modifiers
        total_width = killer_width + weapon_width + victim_width + icon_spacing * 2

        # Add width for headshot/wallbang icons if present
        if headshot:
            total_width += 22 + modifier_spacing  # Icon width + spacing
        if wallbang:
            total_width += 22 + modifier_spacing  # Icon width + spacing
        if headshot or wallbang:
            total_width += 5  # Extra spacing before victim name

        start_x = (width - total_width) // 2
        
        # Draw background box with rounded corners (matching CSS .killFeed)
        padding = 10
        box_height = 40  # From CSS
        corner_radius = 10  # Increased for smoother, more rounded corners
        
        # Draw rounded rectangle
        x1 = start_x - padding
        y1 = y_pos
        x2 = start_x + total_width + padding
        y2 = y_pos + box_height
        
        # Draw filled rounded rectangle (border-radius: 6px from CSS)
        draw.rounded_rectangle(
            [x1, y1, x2, y2],
            radius=corner_radius,
            fill=bg_color,
            outline=border_color,
            width=2
        )
        
        # Draw killer name
        text_y = y_pos + (box_height - 20) // 2  # Center text vertically (adjusted for font size)
        draw.text((start_x, text_y), killer, font=font, fill=killer_color)
        current_x = start_x + killer_width + icon_spacing
        
        # Draw weapon icon
        if weapon in weapon_icons:
            icon = weapon_icons[weapon]
            icon_y = y_pos + (box_height - icon.height) // 2
            # Make sure icon has transparency
            if icon.mode != 'RGBA':
                icon = icon.convert('RGBA')
            img.paste(icon, (current_x, icon_y), icon)
        else:
            # Fallback to text if icon not available
            weapon_text = f"[{weapon.upper()}]"
            draw.text((current_x, text_y), weapon_text, font=font, fill=(255, 255, 255, 255))
        
        current_x += weapon_width + icon_spacing

        # Draw headshot/wallbang modifier icons
        if headshot and 'headshot' in modifier_icons:
            hs_icon = modifier_icons['headshot']
            icon_y = y_pos + (box_height - hs_icon.height) // 2
            img.paste(hs_icon, (current_x, icon_y), hs_icon)
            current_x += hs_icon.width + modifier_spacing
        elif headshot:
            # Fallback to text if icon not available
            draw.text((current_x, text_y), "●", font=font, fill=(255, 100, 100, 255))
            current_x += 15
        
        if wallbang and 'wallbang' in modifier_icons:
            wb_icon = modifier_icons['wallbang']
            icon_y = y_pos + (box_height - wb_icon.height) // 2
            img.paste(wb_icon, (current_x, icon_y), wb_icon)
            current_x += wb_icon.width + modifier_spacing
        elif wallbang:
            # Fallback to text if icon not available
            draw.text((current_x, text_y), "▣", font=font, fill=(255, 200, 100, 255))
            current_x += 15
        
        # Add spacing before victim name if we had modifiers
        if headshot or wallbang:
            current_x += 5
        
        # Draw victim name
        draw.text((current_x, text_y), victim, font=font, fill=victim_color)
    
    # Save
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"\n✅ Generated: {output_path}")
    
    return output_path

# Example usage
if __name__ == "__main__":
    kills = [
        {'killer': 'banned', 'victim': 'storM', 'weapon': 'ak47', 'headshot': False, 'wallbang': False},
        {'killer': 'pro player', 'victim': 'noob', 'weapon': 'ak47', 'headshot': True, 'wallbang': False},
        {'killer': 'AWP_GOD', 'victim': 'rusher', 'weapon': 'awp', 'headshot': True, 'wallbang': True},
        {'killer': 'FaZe TrickshoT', 'victim': 'Mrots', 'weapon': 'usp', 'headshot': False, 'wallbang': True}
    ]
    
    os.makedirs('output', exist_ok=True)
    generate_killfeed_from_css(kills, 'output/killfeed_from_css.png')

