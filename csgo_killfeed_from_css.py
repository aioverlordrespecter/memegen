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
    """Extract weapon icon URLs and dimensions from CSS"""
    weapons = {}

    # Find all weapon class definitions (include hyphens in weapon names)
    # Extract URL, width, and height
    weapon_pattern = r'\.weapon\.([\w-]+)\s*\{([^}]+)\}'
    matches = re.finditer(weapon_pattern, css_content)

    for match in matches:
        weapon_name = match.group(1)
        weapon_css = match.group(2)

        # Extract URL
        url_match = re.search(r'background(?:-image)?:\s*url\(["\']?([^"\')\s]+)["\']?\)', weapon_css)
        if not url_match:
            continue

        url = url_match.group(1)

        # Extract width and height
        width_match = re.search(r'width:\s*(\d+)px', weapon_css)
        height_match = re.search(r'height:\s*(\d+)px', weapon_css)

        width = int(width_match.group(1)) if width_match else 80
        height = int(height_match.group(1)) if height_match else 25

        weapons[weapon_name] = {
            'url': url,
            'width': width,
            'height': height
        }
        print(f"   Found weapon: {weapon_name} ({width}x{height}) -> {url}")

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

def download_weapon_icon(url, weapon_name, width, height):
    """Download weapon icon from URL or load from local file"""
    # First try local file
    local_path = f"weapon_icons/{weapon_name}.png"
    if os.path.exists(local_path):
        try:
            img = Image.open(local_path)
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            print(f"   [OK] {weapon_name} ({width}x{height}) (from local file)")
            return img
        except Exception as e:
            print(f"   [WARN] Local file failed: {e}")

    # Try downloading from URL
    try:
        # Handle imgur URLs (they might be http)
        if 'imgur' in url:
            url = url.replace('http://', 'https://')

        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            img = Image.open(BytesIO(response.content))
            # Resize to match CSS dimensions
            img = img.resize((width, height), Image.Resampling.LANCZOS)
            print(f"   [OK] {weapon_name} ({width}x{height}) (from {url})")
            return img
        else:
            print(f"   [ERROR] {weapon_name} - HTTP {response.status_code}")
    except Exception as e:
        print(f"   [ERROR] {weapon_name} - {type(e).__name__}: {str(e)[:50]}")
    return None

def generate_killfeed_from_css(kills, output_path, width=800, height=None, style='csgo', map_background=None):
    """
    Generate killfeed using styling and weapon icons from csgo.css
    No browser required - pure PIL rendering

    Args:
        kills: List of kill dictionaries with keys: killer, victim, weapon, killer_team, victim_team,
               assist (optional), assist_team (optional), headshot, wallbang, noscope, blinded,
               smoke, flashassist, suicide, burned
        output_path: Where to save the generated image
        width: Image width (default 800)
        height: Image height (auto-calculated if None)
        style: Killfeed style ('csgo', 'blast', or 'esl')
        map_background: Map name for background image (optional)
    """

    print("[*] Generating killfeed from CSS...")

    # Read and parse CSS
    if not os.path.exists('csgo.css'):
        print("[ERROR] csgo.css not found!")
        return None

    with open('csgo.css', 'r') as f:
        css_content = f.read()

    print("\n[*] Parsing CSS...")
    colors = parse_css_colors(css_content)
    weapon_urls = parse_weapon_urls(css_content)

    # Define team colors based on style (from CSS)
    if style == 'blast':
        ct_color = (65, 115, 255, 255)  # #4173ff (Blast CT color)
        tr_color = (255, 35, 80, 255)   # #ff2350 (Blast TR color)
        bg_color = (0, 0, 55, 153)      # rgba(0,0,55,0.6) (Blast background)
        border_color = None
    elif style == 'esl':
        ct_color = (113, 166, 255, 255)  # #71A6FF (ESL CT color)
        tr_color = (236, 206, 81, 255)   # #ECCE51 (ESL TR color)
        bg_color = (0, 0, 0, 102)        # rgba(0,0,0,0.4) (ESL background)
        border_color = None
    else:  # csgo (default)
        ct_color = (113, 166, 255, 255)  # #71A6FF (CSGO CT color)
        tr_color = (236, 206, 81, 255)   # #ECCE51 (CSGO TR color)
        bg_color = (0, 0, 0, 128)        # rgba(0,0,0,0.5) (CSGO background)
        border_color = (181, 0, 0, 255)  # #B50000 (CSGO border)

    print(f"\n[*] Style: {style.upper()}")
    print(f"   CT Color: {ct_color}")
    print(f"   TR Color: {tr_color}")
    print(f"   Background: {bg_color}")
    if border_color:
        print(f"   Border: {border_color}")

    # Download weapon icons
    print(f"\n[*] Loading weapon icons...")
    weapon_icons = {}
    weapon_dimensions = {}  # Store dimensions for layout
    for weapon_name, weapon_data in weapon_urls.items():
        icon = download_weapon_icon(weapon_data['url'], weapon_name, weapon_data['width'], weapon_data['height'])
        if icon:
            weapon_icons[weapon_name] = icon
            weapon_dimensions[weapon_name] = (weapon_data['width'], weapon_data['height'])
    
    # Load modifier icons
    print(f"\n[*] Loading modifier icons...")
    modifier_icons = {}

    # List of all modifier icons to load (name: (filename, size))
    # Standardized to 25x25 for consistency
    modifier_files = {
        'headshot': ('headshot.png', (25, 25)),
        'wallbang': ('wallbang.png', (25, 25)),
        'noscope': ('no-scope.png', (25, 25)),
        'blinded': ('blinded.png', (25, 25)),
        'smoke': ('smoke-killfeed.png', (25, 25)),
        'flashassist': ('flashbang-assist.png', (25, 25)),
        'suicide': ('suicide.png', (25, 25)),
        'burned': ('burned.png', (25, 25)),
    }

    for modifier_name, (filename, size) in modifier_files.items():
        modifier_path = f"weapon_icons/{filename}"
        if os.path.exists(modifier_path):
            try:
                icon = Image.open(modifier_path)
                icon = icon.resize(size, Image.Resampling.LANCZOS)
                if icon.mode != 'RGBA':
                    icon = icon.convert('RGBA')
                modifier_icons[modifier_name] = icon
                print(f"   [OK] {modifier_name} icon")
            except Exception as e:
                print(f"   [ERROR] {modifier_name} icon failed: {e}")
        else:
            print(f"   [WARN] {filename} not found (will skip)")
    
    # Load font based on style
    try:
        if style == 'blast':
            # Blast uses TT Norms Pro (fallback to Stratum Bold)
            try:
                font = ImageFont.truetype("stratumNo2/stratumno2_bold.otf", 18)
                print(f"[OK] Using Stratum Bold font (Blast style)")
            except:
                font = ImageFont.truetype("Rajdhani/Rajdhani-Bold.ttf", 18)
                print(f"[OK] Using Rajdhani Bold font (Blast fallback)")
        else:
            # CSGO and ESL use Rajdhani
            font = ImageFont.truetype("Rajdhani/Rajdhani-Bold.ttf", 18)
            print(f"[OK] Using Rajdhani Bold font")
    except:
        try:
            # Fallback to SemiBold
            font = ImageFont.truetype("Rajdhani/Rajdhani-SemiBold.ttf", 18)
            print(f"[OK] Using Rajdhani SemiBold font (fallback)")
        except:
            try:
                # Fallback to Stratum
                font = ImageFont.truetype("stratumNo2/stratumno2_regular.otf", 16)
                print(f"[WARN] Using Stratum font (fallback)")
            except:
                font = ImageFont.load_default()
                print(f"[WARN] Using default font (fallback)")
    
    # Calculate height if not provided
    if height is None:
        line_height = 55  # Similar to CSS (40px + 15px margin)
        height = len(kills) * line_height + 40

    # Create image with optional map background
    if map_background:
        # Try to load map background
        map_url = f"https://i.imgur.com/xOVeYVI.png"  # Default Mirage background from CSS
        # Map backgrounds would need to be downloaded/stored separately
        print(f"[WARN] Map backgrounds not yet implemented, using transparent background")
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    else:
        # Create transparent image for overlay
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))

    draw = ImageDraw.Draw(img)
    
    # Generate killfeeds
    print(f"\n[*] Rendering {len(kills)} kills...")
    
    line_height = 55
    start_y = 20
    
    for i, kill in enumerate(kills):
        y_pos = start_y + i * line_height

        # Extract kill information
        killer = kill.get('killer', 'Player1')
        victim = kill.get('victim', 'Player2')
        weapon = kill.get('weapon', 'ak47').lower()
        killer_team = kill.get('killer_team', 'CT').upper()
        victim_team = kill.get('victim_team', 'TR').upper()

        # Get team colors
        killer_color = ct_color if killer_team == 'CT' else tr_color
        victim_color = ct_color if victim_team == 'CT' else tr_color

        # Modifiers
        headshot = kill.get('headshot', False)
        wallbang = kill.get('wallbang', False)
        noscope = kill.get('noscope', False)
        blinded = kill.get('blinded', False)
        smoke = kill.get('smoke', False)
        suicide = kill.get('suicide', False)
        burned = kill.get('burned', False)

        # Assist information
        assist = kill.get('assist', None)
        assist_team = kill.get('assist_team', 'CT').upper() if assist else None
        flashassist = kill.get('flashassist', False)
        assist_color = ct_color if assist_team == 'CT' else tr_color if assist_team else None

        # Calculate component widths
        killer_bbox = draw.textbbox((0, 0), killer, font=font)
        killer_width = killer_bbox[2] - killer_bbox[0]

        victim_bbox = draw.textbbox((0, 0), victim, font=font)
        victim_width = victim_bbox[2] - victim_bbox[0]

        # Get actual weapon width from dimensions
        weapon_width = weapon_dimensions.get(weapon, (80, 25))[0] if weapon in weapon_dimensions else 80
        icon_spacing = 10  # Spacing between major components
        modifier_spacing = 3  # Spacing between modifier icons

        # Calculate total width including all components
        total_width = killer_width + weapon_width + victim_width + icon_spacing * 2

        # Add assist width if present
        if assist:
            assist_bbox = draw.textbbox((0, 0), f"+ {assist}", font=font)
            assist_width = assist_bbox[2] - assist_bbox[0]
            total_width += assist_width + icon_spacing
            if flashassist and 'flashassist' in modifier_icons:
                total_width += modifier_icons['flashassist'].width + modifier_spacing

        # Add width for all active modifiers
        active_modifiers = []
        if headshot and 'headshot' in modifier_icons:
            active_modifiers.append('headshot')
        if wallbang and 'wallbang' in modifier_icons:
            active_modifiers.append('wallbang')
        if noscope and 'noscope' in modifier_icons:
            active_modifiers.append('noscope')
        if blinded and 'blinded' in modifier_icons:
            active_modifiers.append('blinded')
        if smoke and 'smoke' in modifier_icons:
            active_modifiers.append('smoke')
        if suicide and 'suicide' in modifier_icons:
            active_modifiers.append('suicide')
        if burned and 'burned' in modifier_icons:
            active_modifiers.append('burned')

        for mod in active_modifiers:
            total_width += modifier_icons[mod].width + modifier_spacing

        if active_modifiers:
            total_width += 5  # Extra spacing before victim name

        start_x = (width - total_width) // 2
        
        # Draw background box with rounded corners (matching CSS style)
        padding = 10
        box_height = 40  # From CSS
        corner_radius = 6  # From CSS (border-radius: 6px)

        # Draw rounded rectangle
        x1 = start_x - padding
        y1 = y_pos
        x2 = start_x + total_width + padding
        y2 = y_pos + box_height

        # Draw filled rounded rectangle (style-specific)
        if border_color:
            draw.rounded_rectangle(
                [x1, y1, x2, y2],
                radius=corner_radius,
                fill=bg_color,
                outline=border_color,
                width=2
            )
        else:
            draw.rounded_rectangle(
                [x1, y1, x2, y2],
                radius=corner_radius,
                fill=bg_color
            )
        
        # Draw killer name
        text_y = y_pos + (box_height - 20) // 2  # Center text vertically (adjusted for font size)
        draw.text((start_x, text_y), killer, font=font, fill=killer_color)
        current_x = start_x + killer_width + icon_spacing

        # Draw assist if present
        if assist:
            assist_text = f"+ {assist}"
            draw.text((current_x, text_y), assist_text, font=font, fill=assist_color)
            current_x += assist_width + modifier_spacing

            # Draw flash assist icon if present
            if flashassist and 'flashassist' in modifier_icons:
                fa_icon = modifier_icons['flashassist']
                icon_y = y_pos + (box_height - fa_icon.height) // 2
                img.paste(fa_icon, (current_x, icon_y), fa_icon)
                current_x += fa_icon.width + modifier_spacing

            current_x += icon_spacing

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

        # Draw all active modifier icons
        for mod in active_modifiers:
            mod_icon = modifier_icons[mod]
            icon_y = y_pos + (box_height - mod_icon.height) // 2
            img.paste(mod_icon, (current_x, icon_y), mod_icon)
            current_x += mod_icon.width + modifier_spacing

        # Add spacing before victim name if we had modifiers
        if active_modifiers:
            current_x += 5

        # Draw victim name
        draw.text((current_x, text_y), victim, font=font, fill=victim_color)
    
    # Save
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"\n[SUCCESS] Generated: {output_path}")
    
    return output_path

# Example usage
if __name__ == "__main__":
    # Demonstrate all features
    kills = [
        {
            'killer': 's1mple',
            'killer_team': 'TR',
            'victim': 'NiKo',
            'victim_team': 'CT',
            'weapon': 'ak-47',
            'headshot': True,
            'wallbang': False,
            'noscope': False,
            'blinded': False,
            'smoke': False,
            'suicide': False,
            'burned': False,
            'assist': None,
            'flashassist': False
        },
        {
            'killer': 'ZywOo',
            'killer_team': 'CT',
            'assist': 'apEX',
            'assist_team': 'CT',
            'flashassist': True,
            'victim': 'device',
            'victim_team': 'TR',
            'weapon': 'awp',
            'headshot': True,
            'wallbang': True,
            'noscope': False,
            'blinded': False,
            'smoke': False,
            'suicide': False,
            'burned': False
        },
        {
            'killer': 'FalleN',
            'killer_team': 'TR',
            'victim': 'coldzera',
            'victim_team': 'CT',
            'weapon': 'awp',
            'headshot': False,
            'wallbang': False,
            'noscope': True,
            'blinded': False,
            'smoke': True,
            'suicide': False,
            'burned': False,
            'assist': None,
            'flashassist': False
        },
        {
            'killer': 'rain',
            'killer_team': 'CT',
            'victim': 'karrigan',
            'victim_team': 'TR',
            'weapon': 'deagle',
            'headshot': True,
            'wallbang': False,
            'noscope': False,
            'blinded': True,
            'smoke': False,
            'suicide': False,
            'burned': False,
            'assist': None,
            'flashassist': False
        }
    ]

    os.makedirs('output', exist_ok=True)

    # Generate killfeeds in different styles
    print("\n" + "="*60)
    print("Generating CSGO style killfeed...")
    print("="*60)
    generate_killfeed_from_css(kills, 'output/killfeed_csgo.png', style='csgo')

    print("\n" + "="*60)
    print("Generating BLAST style killfeed...")
    print("="*60)
    generate_killfeed_from_css(kills, 'output/killfeed_blast.png', style='blast')

    print("\n" + "="*60)
    print("Generating ESL style killfeed...")
    print("="*60)
    generate_killfeed_from_css(kills, 'output/killfeed_esl.png', style='esl')

