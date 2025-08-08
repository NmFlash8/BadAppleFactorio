import math
from moviepy.editor import VideoFileClip

def resize_to_max_pixels(width, height, max_pixels):
    original_pixels = width * height
    if original_pixels <= max_pixels:
        return width, height  # No resizing needed

    aspect_ratio = width / height

    # New height from max_pixels constraint
    new_height = math.sqrt(max_pixels / aspect_ratio)
    new_width = new_height * aspect_ratio

    new_width = int(new_width)
    new_height = int(new_height)

    # Final check
    if new_width * new_height > max_pixels:
        new_width -= 1
        new_height = int(new_width / aspect_ratio)

    return new_width, new_height

def resize_mp4_to_pixel_limit(input_path, output_path, max_pixels):
    # Load the video
    clip = VideoFileClip(input_path)
    original_width, original_height = clip.size
    print(f"Original resolution: {original_width}x{original_height}")

    # Calculate new resolution
    new_width, new_height = resize_to_max_pixels(original_width, original_height, max_pixels)
    print(f"Resized resolution: {new_width}x{new_height}")

    # Resize and export
    resized_clip = clip.resize(newsize=(new_width, new_height))
    resized_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')

    # Cleanup
    clip.close()
    resized_clip.close()

# === Example Usage ===
resize_mp4_to_pixel_limit("bad_apple\Bad Apple.mp4", "output_resized.mp4", max_pixels=3295)
