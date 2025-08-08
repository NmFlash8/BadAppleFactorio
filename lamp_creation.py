import json
from all_signal_names import signal_names

# === Constants ===
QUALITIES = ["normal", "uncommon", "rare", "epic", "legendary"]
WIDTH = 66
HEIGHT = 49
MAX_LAMPS = WIDTH * HEIGHT

def create_lamp(index, x, y, signal_name, quality, typ=None):
    """Creates a lamp entity with the given parameters."""
    rgb_signal = {
        "name": signal_name,
        "quality": quality
    }
    if typ:
        rgb_signal["type"] = typ

    return {
        "entity_number": index,
        "name": "small-lamp",
        "position": {"x": x, "y": y},
        "control_behavior": {
            "use_colors": True,
            "rgb_signal": rgb_signal,
            "color_mode": 2
        },
        "always_on": True
    }

def generate_lamps():
    """Generates a list of lamp entities within the specified width and height."""
    entities = []
    index = 1

    for quality in QUALITIES:
        for name, typ in signal_names:
            if index > MAX_LAMPS:
                print("⚠️ Reached maximum grid capacity. Stopping lamp generation.")
                return entities  # Stop once we fill the allowed grid

            x = (index - 1) % WIDTH
            y = (index - 1) // WIDTH

            if y >= HEIGHT:
                print("⚠️ Y-coordinate exceeds height. Stopping lamp generation.")
                return entities

            entities.append(create_lamp(index, x, y, name, quality, typ))
            index += 1

    return entities

def save_blueprint(entities, filename="blueprint.json"):
    """Saves the list of entities to a Factorio blueprint JSON file."""
    blueprint = {
        "blueprint": {
            "icons": [
                {
                    "signal": {"name": "small-lamp"},
                    "index": 1
                }
            ],
            "entities": entities,
            "item": "blueprint",
            "version": 562949957353472
        }
    }

    with open(filename, "w") as f:
        json.dump(blueprint, f, indent=2)

    print(f"✅ Blueprint saved to {filename}")

# === Run the blueprint creation ===
if __name__ == "__main__":
    lamps = generate_lamps()
    save_blueprint(lamps)
