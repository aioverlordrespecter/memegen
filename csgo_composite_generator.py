"""
CS:GO Composite Screenshot Generator
Combines killfeed, chat, background, and foreground images to create realistic gameplay screenshots
Supports both images and video files (extracts frame from video)
"""

from PIL import Image, ImageDraw
import os
import io
from rembg import remove
import cv2

def extract_frame_from_video(video_path, frame_position='middle'):
    """
    Extract a single frame from a video file

    Args:
        video_path: Path to video file (mp4, mov, avi, etc.)
        frame_position: Which frame to extract ('first', 'middle', 'last', or frame number)

    Returns:
        PIL Image object
    """
    try:
        print(f"[*] Extracting frame from video: {video_path}")

        # Open video file
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise Exception("Failed to open video file")

        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        print(f"[*] Video info: {total_frames} frames @ {fps:.2f} FPS")

        # Determine which frame to extract
        if frame_position == 'first':
            frame_number = 0
        elif frame_position == 'last':
            frame_number = total_frames - 1
        elif frame_position == 'middle':
            frame_number = total_frames // 2
        elif isinstance(frame_position, int):
            frame_number = min(frame_position, total_frames - 1)
        else:
            frame_number = total_frames // 2  # Default to middle

        # Set frame position
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)

        # Read frame
        ret, frame = cap.read()
        cap.release()

        if not ret:
            raise Exception("Failed to read frame from video")

        print(f"[*] Extracted frame {frame_number}/{total_frames}")

        # Convert BGR to RGB (OpenCV uses BGR)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Convert to PIL Image
        pil_image = Image.fromarray(frame_rgb)

        return pil_image

    except Exception as e:
        print(f"[ERROR] Failed to extract frame from video: {e}")
        raise

def remove_background(image):
    """
    Remove background from an image using rembg

    Args:
        image: PIL Image object

    Returns:
        PIL Image with transparent background
    """
    try:
        # Convert image to bytes
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_byte_arr = img_byte_arr.getvalue()

        # Remove background
        output = remove(img_byte_arr)

        # Convert back to PIL Image
        result = Image.open(io.BytesIO(output))
        return result.convert('RGBA')
    except Exception as e:
        print(f"[ERROR] Background removal failed: {e}")
        # Return original image with warning
        return image.convert('RGBA')

def generate_composite_screenshot(
    background_path=None,
    foreground_paths=None,
    killfeed_path=None,
    chat_path=None,
    output_path='output/composite_screenshot.png',
    canvas_width=1920,
    canvas_height=1080,
    remove_fg_background=True,
    custom_positions=None
):
    """
    Generate a composite CS:GO screenshot by combining multiple elements

    Args:
        background_path: Path to background image (gameplay screenshot)
        foreground_paths: List of paths to foreground images (characters/objects to overlay)
        killfeed_path: Path to killfeed PNG (transparent background)
        chat_path: Path to chat PNG (transparent background)
        output_path: Where to save the final composite
        canvas_width: Final image width (default 1920 for 1080p)
        canvas_height: Final image height (default 1080 for 1080p)
        remove_fg_background: Whether to auto-remove background from foreground images
        custom_positions: Dict with custom positions/sizes for elements

    Returns:
        Dict with element metadata (positions, sizes, paths)
    """

    print(f"[*] Generating composite screenshot...")
    print(f"    Canvas size: {canvas_width}x{canvas_height}")

    # Track element metadata for returning to client
    element_metadata = {}

    # Create base canvas with black background (or use provided background)
    if background_path and os.path.exists(background_path):
        print(f"[*] Loading background image: {background_path}")
        background = Image.open(background_path).convert('RGBA')
        # Resize to canvas size
        background = background.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        canvas = background
    else:
        print(f"[*] Using black background")
        canvas = Image.new('RGBA', (canvas_width, canvas_height), (0, 0, 0, 255))

    # Process and paste foreground images (bottom-center with auto background removal)
    # Support multiple foreground layers for complex compositions
    if foreground_paths:
        # Ensure it's a list
        if not isinstance(foreground_paths, list):
            foreground_paths = [foreground_paths]

        for idx, foreground_path in enumerate(foreground_paths):
            if not foreground_path or not os.path.exists(foreground_path):
                continue

            print(f"[*] Loading foreground {idx + 1}: {foreground_path}")

            # Check if foreground is a video file
            file_ext = os.path.splitext(foreground_path)[1].lower()
            is_video = file_ext in ['.mp4', '.mov', '.avi', '.gif']

            if is_video:
                # Extract frame from video
                foreground = extract_frame_from_video(foreground_path, frame_position='middle')
            else:
                # Load as image
                foreground = Image.open(foreground_path)

            foreground = foreground.convert('RGBA')

            if remove_fg_background:
                print(f"[*] Removing background from foreground {idx + 1}...")
                foreground = remove_background(foreground)

            # Check for custom position for this specific foreground layer
            fg_key = f'foreground{idx + 1}' if idx > 0 else 'foreground'

            # Use custom position if provided, otherwise use default
            if custom_positions and fg_key in custom_positions:
                fg_x = custom_positions[fg_key]['x']
                fg_y = custom_positions[fg_key]['y']
                fg_width = custom_positions[fg_key]['width']
                fg_height = custom_positions[fg_key]['height']
                foreground = foreground.resize((fg_width, fg_height), Image.Resampling.LANCZOS)
                print(f"[*] Using custom foreground position: ({fg_x}, {fg_y}), size: {fg_width}x{fg_height}")
            else:
                # Scale foreground to be proportional to canvas (typically 30-50% of height)
                fg_scale = 0.4  # Foreground takes up 40% of canvas height
                fg_height = int(canvas_height * fg_scale)
                fg_aspect = foreground.width / foreground.height
                fg_width = int(fg_height * fg_aspect)
                foreground = foreground.resize((fg_width, fg_height), Image.Resampling.LANCZOS)

                # Position at bottom-center with horizontal offset for multiple foregrounds
                # Spread them out if there are multiple
                num_foregrounds = len([p for p in foreground_paths if p and os.path.exists(p)])
                if num_foregrounds > 1:
                    # Distribute foregrounds across the bottom
                    section_width = canvas_width // num_foregrounds
                    fg_x = (section_width * idx) + (section_width - fg_width) // 2
                else:
                    fg_x = (canvas_width - fg_width) // 2

                fg_y = canvas_height - fg_height - int(canvas_height * 0.05)  # 5% from bottom

            print(f"[*] Pasting foreground {idx + 1} at ({fg_x}, {fg_y}), size: {fg_width}x{fg_height}")
            canvas.paste(foreground, (fg_x, fg_y), foreground)

            # Store metadata with unique key for each foreground
            element_metadata[fg_key] = {
                'x': fg_x,
                'y': fg_y,
                'width': fg_width,
                'height': fg_height,
                'visible': True,
                'path': foreground_path
            }

    # Paste killfeed (top-right corner)
    if killfeed_path and os.path.exists(killfeed_path):
        print(f"[*] Loading killfeed: {killfeed_path}")
        killfeed = Image.open(killfeed_path).convert('RGBA')

        # Auto-crop killfeed to remove transparent padding
        bbox = killfeed.getbbox()
        if bbox:
            print(f"[*] Cropping killfeed from {killfeed.width}x{killfeed.height} to actual content")
            killfeed = killfeed.crop(bbox)
            print(f"[*] Killfeed cropped to {killfeed.width}x{killfeed.height}")

        # Use custom position if provided, otherwise use default
        if custom_positions and 'killfeed' in custom_positions:
            kf_x = custom_positions['killfeed']['x']
            kf_y = custom_positions['killfeed']['y']
            kf_width = custom_positions['killfeed']['width']
            kf_height = custom_positions['killfeed']['height']
            killfeed = killfeed.resize((kf_width, kf_height), Image.Resampling.LANCZOS)
            print(f"[*] Using custom killfeed position: ({kf_x}, {kf_y}), size: {kf_width}x{kf_height}")
        else:
            # Position in top-right corner - ALL THE WAY TO THE RIGHT EDGE
            kf_padding_x = 10  # Just 10 pixels from right edge
            kf_padding_y = int(canvas_height * 0.02)  # 2% from top
            kf_x = canvas_width - killfeed.width - kf_padding_x
            kf_y = kf_padding_y
            kf_width = killfeed.width
            kf_height = killfeed.height

        print(f"[*] Pasting killfeed at ({kf_x}, {kf_y}), size: {kf_width}x{kf_height}")
        canvas.paste(killfeed, (kf_x, kf_y), killfeed)

        # Store metadata
        element_metadata['killfeed'] = {
            'x': kf_x,
            'y': kf_y,
            'width': kf_width,
            'height': kf_height,
            'visible': True,
            'path': killfeed_path
        }

    # Paste chat (bottom-left corner)
    if chat_path and os.path.exists(chat_path):
        print(f"[*] Loading chat: {chat_path}")
        chat = Image.open(chat_path).convert('RGBA')

        # Use custom position if provided, otherwise use default
        if custom_positions and 'chat' in custom_positions:
            chat_x = custom_positions['chat']['x']
            chat_y = custom_positions['chat']['y']
            chat_width = custom_positions['chat']['width']
            chat_height = custom_positions['chat']['height']
            chat = chat.resize((chat_width, chat_height), Image.Resampling.LANCZOS)
            print(f"[*] Using custom chat position: ({chat_x}, {chat_y}), size: {chat_width}x{chat_height}")
        else:
            # Position in bottom-left corner with some padding
            chat_padding_x = int(canvas_width * 0.02)  # 2% from left edge
            chat_padding_y = int(canvas_height * 0.15)  # 15% from bottom (above HUD area)
            chat_x = chat_padding_x
            chat_y = canvas_height - chat.height - chat_padding_y
            chat_width = chat.width
            chat_height = chat.height

        print(f"[*] Pasting chat at ({chat_x}, {chat_y}), size: {chat_width}x{chat_height}")
        canvas.paste(chat, (chat_x, chat_y), chat)

        # Store metadata
        element_metadata['chat'] = {
            'x': chat_x,
            'y': chat_y,
            'width': chat_width,
            'height': chat_height,
            'visible': True,
            'path': chat_path
        }

    # Save the composite
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    canvas = canvas.convert('RGB')  # Convert to RGB for final output
    canvas.save(output_path, 'PNG', quality=95)

    print(f"\n[SUCCESS] Composite screenshot generated: {output_path}")
    return element_metadata

def generate_composite_video(
    background_path=None,
    foreground_paths=None,
    killfeed_path=None,
    chat_path=None,
    output_path='output/composite_video.mp4',
    canvas_width=1920,
    canvas_height=1080,
    remove_fg_background=True,
    custom_positions=None,
    fps=30,
    duration=5
):
    """
    Generate a composite CS:GO video by combining elements with video foregrounds

    Args:
        background_path: Path to background image or video
        foreground_paths: List of paths to foreground images/videos
        killfeed_path: Path to killfeed PNG
        chat_path: Path to chat PNG
        output_path: Where to save the final video
        canvas_width: Video width (default 1920)
        canvas_height: Video height (default 1080)
        remove_fg_background: Whether to auto-remove background from foregrounds
        custom_positions: Dict with custom positions/sizes for elements
        fps: Frames per second for output video (default 30)
        duration: Video duration in seconds if using images (default 5)

    Returns:
        Dict with element metadata
    """
    print(f"[*] Generating composite video...")
    print(f"    Canvas size: {canvas_width}x{canvas_height}")
    print(f"    FPS: {fps}, Duration: {duration}s")

    # Check which foreground paths are videos
    video_foregrounds = []
    if foreground_paths:
        if not isinstance(foreground_paths, list):
            foreground_paths = [foreground_paths]

        for path in foreground_paths:
            if path and os.path.exists(path):
                file_ext = os.path.splitext(path)[1].lower()
                if file_ext in ['.mp4', '.mov', '.avi', '.gif']:
                    video_foregrounds.append(path)

    if not video_foregrounds:
        print("[WARN] No video foregrounds found, creating static video from images")
        # Generate a single frame and duplicate it
        static_frame_path = output_path.replace('.mp4', '_frame.png')
        generate_composite_screenshot(
            background_path=background_path,
            foreground_paths=foreground_paths,
            killfeed_path=killfeed_path,
            chat_path=chat_path,
            output_path=static_frame_path,
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            remove_fg_background=remove_fg_background,
            custom_positions=custom_positions
        )

        # Create video from static frame
        frame = cv2.imread(static_frame_path)
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (canvas_width, canvas_height))

        for _ in range(fps * duration):  # duration seconds
            out.write(frame)

        out.release()
        print(f"[*] Created {duration}s video from static frame")
        return {}

    # Process video foregrounds
    print(f"[*] Found {len(video_foregrounds)} video foreground(s)")

    # Open all video captures and get frame counts
    video_caps = []
    max_frames = 0
    for video_path in video_foregrounds:
        cap = cv2.VideoCapture(video_path)
        if cap.isOpened():
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            max_frames = max(max_frames, frame_count)
            video_caps.append((video_path, cap, frame_count))
            print(f"[*] Video {video_path}: {frame_count} frames")

    print(f"[*] Generating {max_frames} composite frames...")

    # Prepare output video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (canvas_width, canvas_height))

    # Create temporary directory for frames
    temp_dir = 'temp_composite/video_frames'
    os.makedirs(temp_dir, exist_ok=True)

    # Generate each frame
    for frame_idx in range(max_frames):
        if frame_idx % 10 == 0:
            print(f"[*] Processing frame {frame_idx + 1}/{max_frames}")

        # Extract current frame from each video foreground
        current_foreground_paths = []
        for idx, fg_path in enumerate(foreground_paths):
            if not fg_path or not os.path.exists(fg_path):
                current_foreground_paths.append(None)
                continue

            file_ext = os.path.splitext(fg_path)[1].lower()
            if file_ext in ['.mp4', '.mov', '.avi', '.gif']:
                # Extract frame from video
                frame_path = os.path.join(temp_dir, f'fg{idx}_frame{frame_idx}.png')

                # Find the corresponding video capture
                for vid_path, cap, frame_count in video_caps:
                    if vid_path == fg_path:
                        # Loop video if we've exceeded its frame count
                        actual_frame = frame_idx % frame_count
                        cap.set(cv2.CAP_PROP_POS_FRAMES, actual_frame)
                        ret, frame = cap.read()

                        if ret:
                            # Save frame as temporary image
                            cv2.imwrite(frame_path, frame)
                            current_foreground_paths.append(frame_path)
                        else:
                            current_foreground_paths.append(None)
                        break
            else:
                # Use static image
                current_foreground_paths.append(fg_path)

        # Generate composite for this frame
        # IMPORTANT: Skip background removal for videos (too slow for per-frame processing)
        frame_output_path = os.path.join(temp_dir, f'composite_frame{frame_idx}.png')
        generate_composite_screenshot(
            background_path=background_path,
            foreground_paths=current_foreground_paths,
            killfeed_path=killfeed_path,
            chat_path=chat_path,
            output_path=frame_output_path,
            canvas_width=canvas_width,
            canvas_height=canvas_height,
            remove_fg_background=False,  # Disabled for video - use pre-cropped videos
            custom_positions=custom_positions
        )

        # Read composite frame and add to video
        composite_frame = cv2.imread(frame_output_path)
        out.write(composite_frame)

    # Release all video captures and writer
    for _, cap, _ in video_caps:
        cap.release()
    out.release()

    print(f"\n[SUCCESS] Composite video generated: {output_path}")
    print(f"[*] Total frames: {max_frames}")

    return {}

# Example usage
if __name__ == "__main__":
    # Test with placeholder values
    print("="*60)
    print("CS:GO Composite Screenshot Generator")
    print("="*60)

    # Example: Create a composite with just killfeed and chat
    generate_composite_screenshot(
        killfeed_path='output/killfeed_csgo.png',
        chat_path='traits/chat_compact/toxic_chat.png',
        output_path='output/composite_test.png'
    )
