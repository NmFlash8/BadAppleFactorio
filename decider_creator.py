import cv2
import json
import base64
import zlib
import os
from PIL import Image
from all_signal_names import signal_names

QUALITIES = ["normal", "uncommon", "rare", "epic", "legendary"]

def create_signal_entry(name, typ, quality, counter):
    signal_data = {
        "name": name,
        "quality": quality
    }
    if typ:
        signal_data["type"] = typ
    return {
        "signal": signal_data,
        "copy_count_from_input": False,
        "constant": counter
    }

def frame_to_decimal_list(frame, width, height):
    img = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    pixels = img.reshape(-1, 3)
    return [int((r << 16) + (g << 8) + b) for r, g, b in pixels]

def generate_outputs_from_pixels(pixels):
    outputs = []
    max_length = len(pixels)
    pixel_index = 0
    for quality in QUALITIES:
        for name, typ in signal_names:
            if pixel_index >= max_length:
                return outputs
            entry = create_signal_entry(name, typ, quality, pixels[pixel_index])
            outputs.append(entry)
            pixel_index += 1
    return outputs

def create_decider_combinator(outputs, entity_number, x=0, y=0, frame=1):
    return {
        "entity_number": entity_number,
        "name": "decider-combinator",
        "position": {"x": x, "y": y},
        "direction": 12,
        "control_behavior": {
            "decider_conditions": {
                "conditions": [{
                    "first_signal": {
                        "type": "virtual",
                        "name": "signal-F"
                    },
                    "constant": frame,
                    "comparator": "="
                }],
                "outputs": outputs
            }
        }
    }

def create_blueprint(entities, segment_number):
    segment_str = f"{segment_number:02d}"
    icon1, icon2 = segment_str[0], segment_str[1]

    return {
        "blueprint": {
            "description": "Bad Apple Memory Cell\nCreated by NmFlash8",
            "icons": [
                {
                    "signal": {"type": "virtual", "name": f"signal-{icon1}"},
                    "index": 1
                },
                {
                    "signal": {"type": "virtual", "name": f"signal-{icon2}"},
                    "index": 2
                }
            ],
            "entities": entities,
            "item": "blueprint",
            "label": f"Bad Apple Segment #{segment_str}",
            "version": 562949957353472
        }
    }

def encode_factorio_blueprint(blueprint_json):
    blueprint_string = json.dumps(blueprint_json, separators=(',', ':'))  # Compact
    compressed_data = zlib.compress(blueprint_string.encode())
    encoded_data = base64.b64encode(compressed_data)
    return '0' + encoded_data.decode()

def save_blueprint_to_file(blueprint, json_path, txt_path):
    # Save JSON
    with open(json_path, "w") as f:
        json.dump(blueprint, f, indent=2)
    # Save encoded string
    encoded_str = encode_factorio_blueprint(blueprint)
    with open(txt_path, "w") as f:
        f.write(encoded_str)


import sys

def process_video_to_decider_chunks(video_path, width, height, chunk_width=5, max_frames=None):
    # Extract video base name without extension
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    
    # Create folder structure
    json_dir = os.path.join("Json", video_name)
    blueprint_dir = os.path.join("Blueprint", video_name)
    os.makedirs(json_dir, exist_ok=True)
    os.makedirs(blueprint_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)
    frame_num = 0
    entity_number = 1
    x = 0
    y = 0
    chunk_index = 1  # Start at 1 for segment numbering
    current_chunk = []

    if not cap.isOpened():
        print("❌ Error: Could not open video file.")
        return
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_num += 1
        if max_frames and frame_num > max_frames:
            break

        pixels = frame_to_decimal_list(frame, width, height)
        outputs = generate_outputs_from_pixels(pixels)
        decider = create_decider_combinator(outputs, entity_number=entity_number, x=x, y=y, frame=frame_num)
        current_chunk.append(decider)

        entity_number += 1
        y += 1

        if y >= height:
            y = 0
            x += 2

            if (x // 2) % chunk_width == 0:
                blueprint = create_blueprint(current_chunk, chunk_index)
                json_path = os.path.join(json_dir, f"{video_name}_{chunk_index:02d}.json")
                txt_path = os.path.join(blueprint_dir, f"{video_name}_{chunk_index:02d}.txt")
                save_blueprint_to_file(blueprint, json_path, txt_path)
                chunk_index += 1
                current_chunk = []

        # Cleaner, single-line progress update
        sys.stdout.write(
            f"\r📦 Frame {frame_num} | Pos: (x={x}, y={y}) | Chunks saved: {chunk_index - 1}"
        )
        sys.stdout.flush()

    # Save last chunk if any remains
    if current_chunk:
        blueprint = create_blueprint(current_chunk, chunk_index)
        json_path = os.path.join(json_dir, f"{video_name}_{chunk_index:02d}.json")
        txt_path = os.path.join(blueprint_dir, f"{video_name}_{chunk_index:02d}.txt")
        save_blueprint_to_file(blueprint, json_path, txt_path)

    cap.release()
    print(f"\n✅ Processing complete. Total frames: {frame_num}, total chunks: {chunk_index}")


def main():
    video_path    = "bad_apple/Bad Apple.mp4"
    width, height = 66, 49
    chunk_width   = 5

    process_video_to_decider_chunks(video_path, width, height, chunk_width=chunk_width)

if __name__ == "__main__":
    main()
