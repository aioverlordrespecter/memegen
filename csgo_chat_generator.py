from PIL import Image, ImageDraw, ImageFont
import os

def generate_csgo_chat(messages, output_path, width=1024, height=1024):
    """Generate authentic CS:GO style chat overlay with minimal size"""
    
    # Try to load the actual CS:GO font (Stratum 2 Bold)
    try:
        font = ImageFont.truetype("stratumNo2/stratumno2_bold.otf", 16)  # Bold version (primary)
    except:
        try:
            font = ImageFont.truetype("Stratum2_bold.ttf", 16)  # Copied bold font
        except:
            try:
                font = ImageFont.truetype("stratumNo2/stratumno2_regular.otf", 16)  # Fallback to regular
            except:
                try:
                    font = ImageFont.truetype("Stratum2.ttf", 16)  # Fallback to regular
                except:
                    try:
                        font = ImageFont.truetype("tahoma.ttf", 16)  # Fallback to close match
                    except:
                        try:
                            font = ImageFont.truetype("arial.ttf", 16)  # Final fallback
                        except:
                            font = ImageFont.load_default()  # System default
    
    # Calculate the actual size needed for the chat
    line_height = 19  # CS:GO line spacing
    padding = 0  # No padding - tight crop to text only
    
    # First pass: calculate dimensions
    max_width = 0
    chat_height = len(messages) * line_height + padding * 2
    
    # Create temporary image to measure text
    temp_img = Image.new('RGBA', (1000, 100), (0, 0, 0, 0))
    temp_draw = ImageDraw.Draw(temp_img)
    
    for message in messages:
        # Calculate text for each message type to find max width
        msg_type = message.get('type', 'all')
        
        if msg_type == 'kill' or msg_type == 'killfeed':
            killer = message.get('killer', 'Player')
            victim = message.get('victim', 'Enemy')
            weapon = message.get('weapon', 'AK-47')
            headshot = message.get('headshot', False)
            wallbang = message.get('wallbang', False)
            noscope = message.get('noscope', False)
            
            modifiers = []
            if headshot: modifiers.append("💀")
            if wallbang: modifiers.append("🧱")
            if noscope: modifiers.append("👁️")
            
            modifier_text = " ".join(modifiers)
            full_text = f"{killer} {weapon} {modifier_text} {victim}" if modifier_text else f"{killer} {weapon} {victim}"
        elif msg_type == 'team':
            player = message.get('player', 'Player')
            text = message.get('text', 'message')
            full_text = f"(Team) {player}: {text}"
        elif msg_type == 'system':
            full_text = message.get('text', 'System message')
        elif msg_type == 'money':
            amount = message.get('amount', message.get('text', '+$300'))
            description = message.get('description', '')
            full_text = f"{amount} {description}" if description else amount
        else:
            player = message.get('player', 'Player')
            text = message.get('text', 'message')
            is_dead = message.get('dead', False)
            prefix = "*DEAD* " if is_dead else ""
            full_text = f"{prefix}{player}: {text}"
        
        # Measure this text
        text_bbox = temp_draw.textbbox((0, 0), full_text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        max_width = max(max_width, text_width)
    
    # Create the actual image with calculated dimensions
    chat_width = max_width + padding * 2
    img = Image.new('RGBA', (chat_width, chat_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Chat positioning for minimal image
    chat_x = padding
    chat_y = padding
    
    # Exact CS:GO colors (extracted from game files)
    colors = {
        'kill': (255, 64, 64, 255),        # Kill feed red
        'team': (99, 255, 99, 255),        # Team chat green  
        'all': (255, 255, 255, 255),       # All chat white
        'system': (255, 255, 99, 255),     # System yellow
        'dead': (255, 64, 64, 255),        # Dead player red
        'spec': (128, 128, 128, 255),      # Spectator gray
        'ct': (99, 184, 255, 255),         # CT blue
        't': (255, 178, 99, 255),          # Terrorist orange
        'money': (0, 255, 0, 255),         # Bright green for money
    }
    
    # Draw each message
    for i, message in enumerate(messages):
        y_pos = chat_y + i * line_height
        
        # Message format: {'type': 'kill', 'killer': 'Player1', 'victim': 'Player2', 'weapon': 'AK-47', 'headshot': True}
        msg_type = message.get('type', 'all')
        
        if msg_type == 'kill' or msg_type == 'killfeed':
            # Authentic CS:GO kill feed format
            killer = message.get('killer', 'Player')
            victim = message.get('victim', 'Enemy')
            weapon = message.get('weapon', 'AK-47')
            headshot = message.get('headshot', False)
            wallbang = message.get('wallbang', False)
            noscope = message.get('noscope', False)
            
            # Draw killer name in white
            draw.text((chat_x, y_pos), killer, font=font, fill=colors['all'])
            killer_width = draw.textbbox((0, 0), killer, font=font)[2]
            
            # Build weapon text with modifiers
            modifiers = []
            if headshot: modifiers.append("💀")
            if wallbang: modifiers.append("🧱")
            if noscope: modifiers.append("👁️")
            
            modifier_text = " ".join(modifiers)
            weapon_text = f" {weapon} {modifier_text} " if modifier_text else f" {weapon} "
            
            draw.text((chat_x + killer_width, y_pos), weapon_text, font=font, fill=colors['kill'])
            weapon_width = draw.textbbox((0, 0), weapon_text, font=font)[2]
            
            # Draw victim name
            draw.text((chat_x + killer_width + weapon_width, y_pos), victim, font=font, fill=colors['all'])
            
        elif msg_type == 'team':
            # Team chat format: (Team) PlayerName: message
            player = message.get('player', 'Player')
            text = message.get('text', 'message')
            
            # Draw "(Team)" prefix
            team_prefix = "(Team) "
            draw.text((chat_x, y_pos), team_prefix, font=font, fill=colors['team'])
            prefix_width = draw.textbbox((0, 0), team_prefix, font=font)[2]
            
            # Draw player name
            draw.text((chat_x + prefix_width, y_pos), f"{player}: ", font=font, fill=colors['team'])
            name_width = draw.textbbox((0, 0), f"{player}: ", font=font)[2]
            
            # Draw message
            draw.text((chat_x + prefix_width + name_width, y_pos), text, font=font, fill=colors['team'])
            
        elif msg_type == 'system':
            # System messages (round start, etc.)
            text = message.get('text', 'System message')
            draw.text((chat_x, y_pos), text, font=font, fill=colors['system'])
            
        elif msg_type == 'money':
            # Money reward messages - green amount + optional white description
            amount = message.get('amount', message.get('text', '+$300'))
            description = message.get('description', '')

            # Draw green amount
            draw.text((chat_x, y_pos), amount, font=font, fill=colors['money'])

            # Draw white description if provided
            if description:
                amount_width = draw.textbbox((0, 0), amount, font=font)[2]
                draw.text((chat_x + amount_width + 5, y_pos), description, font=font, fill=colors['all'])
            
        else:
            # Regular all chat
            player = message.get('player', 'Player')
            text = message.get('text', 'message')
            is_dead = message.get('dead', False)
            
            color = colors['dead'] if is_dead else colors['all']
            prefix = "*DEAD* " if is_dead else ""
            full_text = f"{prefix}{player}: {text}"
            
            draw.text((chat_x, y_pos), full_text, font=font, fill=color)
    
    # Save the image
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, 'PNG')
    print(f"Generated compact chat overlay: {output_path} ({chat_width}x{chat_height}px)")

# Example usage
if __name__ == "__main__":
    # Authentic CS:GO chat variations
    chat_variations = [
        {
            'name': 'toxic_chat',
            'messages': [
                {'type': 'all', 'player': 'xX_ProGamer_Xx', 'text': 'ez noobs', 'dead': False},
                {'type': 'team', 'player': 'SaltyKid', 'text': 'this team is trash'},
                {'type': 'kill', 'killer': 'Clutch_Master', 'victim': 'SaltyKid', 'weapon': 'knife', 'headshot': False},
                {'type': 'all', 'player': 'SaltyKid', 'text': 'HACKER!!!', 'dead': True},
                {'type': 'all', 'player': 'Clutch_Master', 'text': 'cry more'},
            ]
        },
        {
            'name': 'wholesome_chat',
            'messages': [
                {'type': 'team', 'player': 'NiceGuy', 'text': 'good try team!'},
                {'type': 'all', 'player': 'Enemy_Player', 'text': 'nice shot!'},
                {'type': 'kill', 'killer': 'Teammate', 'victim': 'Enemy_Player', 'weapon': 'AK-47', 'headshot': True},
                {'type': 'all', 'player': 'Enemy_Player', 'text': 'gg wp', 'dead': True},
                {'type': 'system', 'text': 'Counter-Terrorists win!'},
            ]
        },
        {
            'name': 'tryhard_chat',
            'messages': [
                {'type': 'team', 'player': 'IGL_Leader', 'text': 'rush B no stop'},
                {'type': 'team', 'player': 'AWPer', 'text': 'drop AWP pls'},
                {'type': 'kill', 'killer': 'Entry_Fragger', 'victim': 'CT_Player', 'weapon': 'AK-47', 'headshot': True},
                {'type': 'team', 'player': 'Support', 'text': 'nice entry'},
                {'type': 'system', 'text': 'Bomb has been planted'},
            ]
        },
        {
            'name': 'russian_chat',
            'messages': [
                {'type': 'team', 'player': 'Boris_RU', 'text': 'rush B cyka'},
                {'type': 'all', 'player': 'Dimitri', 'text': 'blyat'},
                {'type': 'kill', 'killer': 'Sergei_Pro', 'victim': 'NA_Player', 'weapon': 'AK-47', 'headshot': False},
                {'type': 'team', 'player': 'Boris_RU', 'text': 'drop avp'},
                {'type': 'all', 'player': 'NA_Player', 'text': 'why always russians', 'dead': True},
            ]
        },
        {
            'name': 'clutch_chat',
            'messages': [
                {'type': 'system', 'text': '1v4 clutch situation'},
                {'type': 'team', 'player': 'Teammate1', 'text': 'you got this!', 'dead': True},
                {'type': 'kill', 'killer': 'Clutch_King', 'victim': 'Enemy1', 'weapon': 'Deagle', 'headshot': True},
                {'type': 'kill', 'killer': 'Clutch_King', 'victim': 'Enemy2', 'weapon': 'Deagle', 'headshot': True},
                {'type': 'all', 'player': 'Enemy3', 'text': 'wtf hax'},
            ]
        }
    ]
    
    # Generate all variations (compact size)
    os.makedirs('traits/chat_compact', exist_ok=True)
    
    for variation in chat_variations:
        output_path = f"traits/chat_compact/{variation['name']}.png"
        generate_csgo_chat(variation['messages'], output_path)
        
    print("\n✅ Generated compact chat overlays!")
    print("📁 Location: traits/chat_compact/")
    print("💡 These are minimal-sized for manual positioning over backgrounds")
