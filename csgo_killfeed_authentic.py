from PIL import Image, ImageDraw, ImageFont
import os

def generate_authentic_csgo_killfeed(kills, output_path, width=400, height=200):
    """Generate pixel-perfect CS:GO killfeed matching the CodePen styling"""
    
    # Load CS:GO font
    try:
        font = ImageFont.truetype("stratumNo2/stratumno2_regular.otf", 11)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 11)
        except:
            font = ImageFont.load_default()
    
    # Create transparent image
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Exact CS:GO killfeed colors (from the CodePen)
    colors = {
        'ct_blue': (75, 150, 255, 255),      # CT player names
        't_orange': (255, 180, 90, 255),     # T player names  
        'background': (0, 0, 0, 180),        # Semi-transparent black background
        'weapon_white': (255, 255, 255, 255), # Weapon icons/text
        'headshot_red': (255, 100, 100, 255)  # Headshot indicator
    }
    
    # CS:GO killfeed positioning (top-right, like the CodePen)
    line_height = 18
    start_y = 10
    right_margin = 10
    padding = 8
    
    # Draw each kill entry
    for i, kill in enumerate(kills):
        y_pos = start_y + i * line_height
        
        # Extract kill data
        killer = kill.get('killer', 'Player1')
        victim = kill.get('victim', 'Player2')
        weapon = kill.get('weapon', 'AWP')
        headshot = kill.get('headshot', False)
        wallbang = kill.get('wallbang', False)
        noscope = kill.get('noscope', False)
        killer_team = kill.get('killer_team', 'ct')
        victim_team = kill.get('victim_team', 't')
        
        # Get team colors
        killer_color = colors['ct_blue'] if killer_team == 'ct' else colors['t_orange']
        victim_color = colors['ct_blue'] if victim_team == 'ct' else colors['t_orange']
        
        # Build the kill line components
        components = []
        
        # Killer name
        killer_width = draw.textbbox((0, 0), killer, font=font)[2]
        components.append({
            'type': 'text',
            'content': killer,
            'color': killer_color,
            'width': killer_width
        })
        
        # Weapon icon/text with modifiers
        weapon_text = f" {weapon} "
        
        # Add kill modifiers (matching CS:GO style)
        modifiers = []
        if headshot: modifiers.append("HS")  # Headshot indicator
        if wallbang: modifiers.append("WB")  # Wallbang
        if noscope: modifiers.append("NS")   # No scope
        
        if modifiers:
            weapon_text += f"({'+'.join(modifiers)}) "
        
        weapon_width = draw.textbbox((0, 0), weapon_text, font=font)[2]
        components.append({
            'type': 'weapon',
            'content': weapon_text,
            'color': colors['weapon_white'],
            'width': weapon_width,
            'headshot': headshot
        })
        
        # Victim name
        victim_width = draw.textbbox((0, 0), victim, font=font)[2]
        components.append({
            'type': 'text',
            'content': victim,
            'color': victim_color,
            'width': victim_width
        })
        
        # Calculate total width and positioning
        total_width = sum(comp['width'] for comp in components)
        start_x = width - total_width - right_margin
        
        # Draw background (like CS:GO killfeed)
        bg_rect = [
            start_x - padding,
            y_pos - 2,
            width - right_margin + padding//2,
            y_pos + line_height - 4
        ]
        draw.rectangle(bg_rect, fill=colors['background'])
        
        # Draw a subtle border (CS:GO style)
        draw.rectangle(bg_rect, outline=(255, 255, 255, 30), width=1)
        
        # Draw components
        current_x = start_x
        for comp in components:
            if comp['type'] == 'weapon' and comp['headshot']:
                # Draw weapon text with red background for headshots
                hs_bg = [
                    current_x - 2,
                    y_pos - 1,
                    current_x + comp['width'] + 2,
                    y_pos + 12
                ]
                draw.rectangle(hs_bg, fill=colors['headshot_red'])
                draw.text((current_x, y_pos), comp['content'], font=font, fill=(255, 255, 255, 255))
            else:
                draw.text((current_x, y_pos), comp['content'], font=font, fill=comp['color'])
            
            current_x += comp['width']
    
    # Save the image
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"Generated authentic CS:GO killfeed: {output_path} ({width}x{height}px)")

def create_csgo_killfeed_with_icons(kills, output_path, width=400, height=200):
    """Enhanced version with actual weapon icons"""
    
    # Load font
    try:
        font = ImageFont.truetype("stratumNo2/stratumno2_regular.otf", 11)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 11)
        except:
            font = ImageFont.load_default()
    
    # Create image
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # CS:GO colors (exact match to the CodePen)
    colors = {
        'ct': (75, 150, 255, 255),
        't': (255, 180, 90, 255),
        'bg': (0, 0, 0, 180),
        'weapon': (255, 255, 255, 255),
        'headshot_bg': (255, 50, 50, 200)
    }
    
    line_height = 20
    start_y = 8
    right_margin = 8
    
    for i, kill in enumerate(kills):
        y_pos = start_y + i * line_height
        
        killer = kill.get('killer', 'Player1')
        victim = kill.get('victim', 'Player2')
        weapon = kill.get('weapon', 'AWP')
        headshot = kill.get('headshot', False)
        killer_team = kill.get('killer_team', 'ct')
        victim_team = kill.get('victim_team', 't')
        
        # Colors
        killer_color = colors['ct'] if killer_team == 'ct' else colors['t']
        victim_color = colors['ct'] if victim_team == 'ct' else colors['t']
        
        # Measure components
        killer_width = draw.textbbox((0, 0), killer, font=font)[2]
        victim_width = draw.textbbox((0, 0), victim, font=font)[2]
        
        # Try to load weapon icon
        weapon_icon = None
        weapon_width = 30  # Default width for icon space
        
        try:
            icon_path = f"weapon_icons/{weapon.lower()}.png"
            if os.path.exists(icon_path):
                weapon_icon = Image.open(icon_path)
                # Resize to fit killfeed
                icon_height = 14
                icon_width = int(weapon_icon.width * icon_height / weapon_icon.height)
                weapon_icon = weapon_icon.resize((icon_width, icon_height), Image.Resampling.LANCZOS)
                weapon_width = icon_width + 8
        except:
            pass
        
        # If no icon, use text
        if weapon_icon is None:
            weapon_text = f" {weapon} "
            weapon_width = draw.textbbox((0, 0), weapon_text, font=font)[2]
        
        # Calculate positioning
        total_width = killer_width + weapon_width + victim_width + 16
        start_x = width - total_width - right_margin
        
        # Draw background
        bg_height = 16
        draw.rectangle([
            start_x - 6, y_pos - 1,
            width - right_margin + 3, y_pos + bg_height - 1
        ], fill=colors['bg'])
        
        # Draw killer
        draw.text((start_x, y_pos + 1), killer, font=font, fill=killer_color)
        current_x = start_x + killer_width + 8
        
        # Draw weapon
        if weapon_icon:
            # Center icon vertically
            icon_y = y_pos + (bg_height - weapon_icon.height) // 2
            
            # Headshot background
            if headshot:
                draw.rectangle([
                    current_x - 2, y_pos,
                    current_x + weapon_width, y_pos + bg_height - 2
                ], fill=colors['headshot_bg'])
            
            img.paste(weapon_icon, (current_x, icon_y), weapon_icon if weapon_icon.mode == 'RGBA' else None)
        else:
            # Text fallback
            if headshot:
                draw.rectangle([
                    current_x - 2, y_pos,
                    current_x + weapon_width, y_pos + bg_height - 2
                ], fill=colors['headshot_bg'])
            draw.text((current_x, y_pos + 1), weapon_text, font=font, fill=colors['weapon'])
        
        current_x += weapon_width + 8
        
        # Draw victim
        draw.text((current_x, y_pos + 1), victim, font=font, fill=victim_color)
    
    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"Generated enhanced CS:GO killfeed: {output_path}")

# Example usage
if __name__ == "__main__":
    sample_kills = [
        {
            'killer': 'AWP_God',
            'victim': 'Enemy1', 
            'weapon': 'AWP',
            'headshot': True,
            'killer_team': 'ct',
            'victim_team': 't'
        },
        {
            'killer': 'Pro_Player',
            'victim': 'Noob',
            'weapon': 'AWP', 
            'headshot': False,
            'wallbang': True,
            'killer_team': 't',
            'victim_team': 'ct'
        },
        {
            'killer': 'Sniper_King',
            'victim': 'Rusher',
            'weapon': 'AWP',
            'noscope': True,
            'killer_team': 'ct',
            'victim_team': 't'
        }
    ]
    
    os.makedirs('traits/killfeed_authentic', exist_ok=True)
    
    # Generate both versions
    generate_authentic_csgo_killfeed(sample_kills, 'traits/killfeed_authentic/authentic_text.png')
    create_csgo_killfeed_with_icons(sample_kills, 'traits/killfeed_authentic/authentic_icons.png')
    
    print("\n✅ Generated authentic CS:GO killfeeds!")
    print("📁 Check traits/killfeed_authentic/ folder")
