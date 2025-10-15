from flask import Flask, render_template, request, jsonify, send_file
import os
import io
import base64
from PIL import Image, ImageDraw, ImageFont
from werkzeug.utils import secure_filename

# Import the generate functions
import sys
sys.path.append('.')
from csgo_chat_generator import generate_csgo_chat

# Try to import CSS-based generator (works without Chrome!)
try:
    from csgo_killfeed_from_css import generate_killfeed_from_css
    CSS_GENERATOR_AVAILABLE = True
    print("[OK] CSS-based killfeed generator loaded (uses your weapon icons)")
except ImportError:
    CSS_GENERATOR_AVAILABLE = False
    print("[WARN] CSS generator not available")

# Fallback generators
try:
    from csgo_killfeed_authentic import create_csgo_killfeed_with_icons
    FALLBACK_AVAILABLE = True
except ImportError:
    FALLBACK_AVAILABLE = False

# Import composite generator
try:
    from csgo_composite_generator import generate_composite_screenshot, generate_composite_video
    COMPOSITE_AVAILABLE = True
    print("[OK] Composite generator loaded (screenshot + video)")
except ImportError:
    COMPOSITE_AVAILABLE = False
    print("[WARN] Composite generator not available")

app = Flask(__name__)

# Configure file upload settings
app.config['UPLOAD_FOLDER'] = 'temp_uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size (increased for videos)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'mp4', 'mov', 'avi', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Ensure upload directory exists
os.makedirs('temp_uploads', exist_ok=True)

@app.route('/')
def chat_builder():
    return render_template('chat_builder.html')

@app.route('/api/generate_chat', methods=['POST'])
def generate_custom_chat():
    """Generate a custom CS:GO chat based on user input"""
    try:
        data = request.json
        messages = data.get('messages', [])
        chat_name = data.get('name', 'custom_chat')
        mode = data.get('mode', 'chat')
        style = data.get('style', 'csgo')  # Get style parameter

        if not messages:
            return jsonify({'error': 'No messages provided'}), 400

        # Generate the appropriate overlay
        output_path = f"temp_chats/{chat_name}.png"
        os.makedirs('temp_chats', exist_ok=True)

        if mode == 'killfeed':
            # Convert killfeed data and generate killfeed image
            kills = []
            for msg in messages:
                if msg.get('type') == 'killfeed':
                    kill_data = {
                        'killer': msg.get('killer', 'Player1'),
                        'victim': msg.get('victim', 'Player2'),
                        'weapon': msg.get('weapon', 'awp').lower(),
                        'headshot': msg.get('headshot', False),
                        'wallbang': msg.get('wallbang', False),
                        'noscope': msg.get('noscope', False),
                        'blinded': msg.get('blinded', False),
                        'smoke': msg.get('smoke', False),
                        'flashassist': msg.get('flashassist', False),
                        'killer_team': msg.get('killer_team', 'CT'),
                        'victim_team': msg.get('victim_team', 'TR')
                    }

                    # Add assist if present
                    if msg.get('assist'):
                        kill_data['assist'] = msg.get('assist')
                        kill_data['assist_team'] = msg.get('assist_team', 'CT')

                    kills.append(kill_data)

            # Use CSS-based generator (uses your weapon icons from weapon_icons/)
            if CSS_GENERATOR_AVAILABLE:
                # Use CSS-based generator with style parameter
                generate_killfeed_from_css(kills, output_path, style=style)
            elif FALLBACK_AVAILABLE:
                # Fallback to old generator
                create_csgo_killfeed_with_icons(kills, output_path)
            else:
                raise Exception("No killfeed generator available")
        else:
            generate_csgo_chat(messages, output_path)

        # Convert to base64 for preview
        with open(output_path, 'rb') as f:
            img_data = base64.b64encode(f.read()).decode()

        return jsonify({
            'success': True,
            'image_data': f"data:image/png;base64,{img_data}",
            'download_path': output_path
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download_chat/<filename>')
def download_chat(filename):
    """Download the generated chat image"""
    try:
        file_path = f"temp_chats/{filename}"
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate_composite', methods=['POST'])
def generate_composite():
    """Generate a composite CS:GO screenshot with killfeed, chat, background, and foreground"""
    try:
        if not COMPOSITE_AVAILABLE:
            return jsonify({'error': 'Composite generator not available'}), 500

        # Get form data
        data = request.form
        killfeed_messages = data.get('killfeed_messages')
        chat_messages = data.get('chat_messages')
        canvas_width = int(data.get('canvas_width', 1920))
        canvas_height = int(data.get('canvas_height', 1080))
        composite_name = data.get('name', 'composite')
        style = data.get('style', 'csgo')

        # Get custom positions if provided
        custom_positions = None
        if 'custom_positions' in data:
            import json
            custom_positions = json.loads(data.get('custom_positions'))

        # Paths for temporary files
        os.makedirs('temp_composite', exist_ok=True)
        killfeed_path = None
        chat_path = None
        background_path = None
        foreground_paths = []

        # Check if video generation is requested
        generate_video = data.get('generate_video', 'false').lower() == 'true'

        # Get background removal preference (default to True for backward compatibility)
        remove_fg_background = data.get('remove_fg_background', 'true').lower() == 'true'

        # Generate killfeed if messages provided
        if killfeed_messages and killfeed_messages != 'null':
            import json
            kills = json.loads(killfeed_messages)
            if kills and len(kills) > 0:
                killfeed_path = f"temp_composite/killfeed_{composite_name}.png"
                if CSS_GENERATOR_AVAILABLE:
                    generate_killfeed_from_css(kills, killfeed_path, style=style)
                elif FALLBACK_AVAILABLE:
                    create_csgo_killfeed_with_icons(kills, killfeed_path)
                else:
                    return jsonify({'error': 'No killfeed generator available'}), 500

        # Generate chat if messages provided
        if chat_messages and chat_messages != 'null':
            import json
            messages = json.loads(chat_messages)
            if messages and len(messages) > 0:
                chat_path = f"temp_composite/chat_{composite_name}.png"
                generate_csgo_chat(messages, chat_path)

        # Handle uploaded files
        if 'background' in request.files:
            background_file = request.files['background']
            if background_file and background_file.filename != '' and allowed_file(background_file.filename):
                filename = secure_filename(f"bg_{composite_name}_{background_file.filename}")
                background_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                background_file.save(background_path)

        # Handle multiple foreground uploads (up to 3)
        has_video_foreground = False
        for i in range(1, 4):
            fg_key = f'foreground{i}'
            if fg_key in request.files:
                foreground_file = request.files[fg_key]
                if foreground_file and foreground_file.filename != '' and allowed_file(foreground_file.filename):
                    filename = secure_filename(f"fg{i}_{composite_name}_{foreground_file.filename}")
                    foreground_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    foreground_file.save(foreground_path)
                    foreground_paths.append(foreground_path)

                    # Check if this is a video file
                    file_ext = os.path.splitext(foreground_path)[1].lower()
                    if file_ext in ['.mp4', '.mov', '.avi', '.gif']:
                        has_video_foreground = True
                else:
                    foreground_paths.append(None)
            else:
                foreground_paths.append(None)

        # Filter out None values
        foreground_paths = [fp for fp in foreground_paths if fp is not None]

        # Decide whether to generate video or image
        if generate_video or has_video_foreground:
            # Generate composite video
            output_path = f"temp_composite/{composite_name}_composite.mp4"
            element_metadata = generate_composite_video(
                background_path=background_path,
                foreground_paths=foreground_paths,
                killfeed_path=killfeed_path,
                chat_path=chat_path,
                output_path=output_path,
                canvas_width=canvas_width,
                canvas_height=canvas_height,
                remove_fg_background=remove_fg_background,
                custom_positions=custom_positions
            )
        else:
            # Generate composite image
            output_path = f"temp_composite/{composite_name}_composite.png"
            element_metadata = generate_composite_screenshot(
                background_path=background_path,
                foreground_paths=foreground_paths,
                killfeed_path=killfeed_path,
                chat_path=chat_path,
                output_path=output_path,
                canvas_width=canvas_width,
                canvas_height=canvas_height,
                remove_fg_background=remove_fg_background,
                custom_positions=custom_positions
            )

        # Determine if output is video or image
        is_video = output_path.endswith('.mp4')

        # Prepare response
        response_data = {
            'success': True,
            'is_video': is_video
        }

        if is_video:
            # For video, return the download path
            response_data['video_path'] = f"{composite_name}_composite.mp4"
            response_data['download_path'] = f"{composite_name}_composite.mp4"
        else:
            # For image, convert to base64 for preview
            with open(output_path, 'rb') as f:
                img_data = base64.b64encode(f.read()).decode()

            response_data['image_data'] = f"data:image/png;base64,{img_data}"
            response_data['download_path'] = f"{composite_name}_composite.png"

            # Prepare element metadata with base64 images for editor (only for images)
            elements_data = {}
            if element_metadata:
                for elem_type, elem_info in element_metadata.items():
                    if elem_info.get('visible') and elem_info.get('path'):
                        try:
                            with open(elem_info['path'], 'rb') as f:
                                elem_img_data = base64.b64encode(f.read()).decode()
                                elements_data[elem_type] = {
                                    'x': elem_info['x'],
                                    'y': elem_info['y'],
                                    'width': elem_info['width'],
                                    'height': elem_info['height'],
                                    'visible': True,
                                    'image': f"data:image/png;base64,{elem_img_data}"
                                }
                        except:
                            pass

            response_data['elements'] = elements_data

        return jsonify(response_data)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/download_composite/<filename>')
def download_composite(filename):
    """Download the generated composite image"""
    try:
        file_path = f"temp_composite/{filename}"
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Different port from web_designer
