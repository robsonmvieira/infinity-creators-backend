def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    hex_str = hex_str.lstrip("#")
    return int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)


def darken(rgb: tuple[int, int, int], factor: float) -> str:
    r = int(rgb[0] * (1 - factor))
    g = int(rgb[1] * (1 - factor))
    b = int(rgb[2] * (1 - factor))
    return f"#{r:02x}{g:02x}{b:02x}"


def generate_gradient_sets(colors: dict) -> list[dict]:
    brand = colors.get("brand", "#000000")
    brand_rgb = hex_to_rgb(brand)
    brand_dark = darken(brand_rgb, 0.7)
    brand_darker = darken(brand_rgb, 0.85)

    return [
        {
            "bgSetId": "warm-brand",
            "name": "Warm / Marca",
            "grainOverlay": True,
            "backgrounds": [
                {
                    "slideNumber": i + 1,
                    "css": (
                        f"radial-gradient(ellipse 80% 50% at 65% 35%, "
                        f"rgba({brand_rgb[0]},{brand_rgb[1]},{brand_rgb[2]},0.45) 0%, "
                        f"transparent 70%), "
                        f"linear-gradient(160deg, {brand_dark} 0%, {brand_darker} 100%)"
                    ),
                }
                for i in range(7)
            ],
        },
        {
            "bgSetId": "cool-neutral",
            "name": "Neutro / Frio",
            "grainOverlay": True,
            "backgrounds": [
                {
                    "slideNumber": i + 1,
                    "css": "linear-gradient(155deg, #2a2825 0%, #201e1c 50%, #141312 100%)",
                }
                for i in range(7)
            ],
        },
    ]
