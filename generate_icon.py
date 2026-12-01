from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent

ICON_DIR = ROOT / "assets" / "icons"

ICON_DIR.mkdir(
    parents=True,
    exist_ok=True
)

SIZE = 1024

image = Image.new(
    "RGBA",
    (SIZE, SIZE),
    (0, 0, 0, 0)
)

draw = ImageDraw.Draw(image)


def coords(points):

    return [
        (
            int(x * SIZE / 100),
            int(y * SIZE / 100)
        )
        for x, y in points
    ]


def polygon(points, fill, outline=None, width=1):

    draw.polygon(
        coords(points),
        fill=fill,
        outline=outline,
        width=max(1, int(width * SIZE / 100))
    )


def line(points, fill, width=2):

    draw.line(
        coords(points),
        fill=fill,
        width=max(1, int(width * SIZE / 100)),
        joint="curve"
    )


# ==================================================
# COLOR PALETTE
# ==================================================

DARK = "#081320"
NAVY = "#152B40"
METAL = "#91A7BD"
METAL_LIGHT = "#D2DFEB"
METAL_DARK = "#405970"
CYAN = "#12DCF4"
ORANGE = "#FF792C"


# ==================================================
# SHIELD BACKGROUND
# ==================================================

polygon(
    [
        (50, 3),
        (92, 26),
        (92, 70),
        (50, 97),
        (8, 70),
        (8, 26)
    ],
    CYAN
)

polygon(
    [
        (50, 7),
        (88, 29),
        (88, 68),
        (50, 92),
        (12, 68),
        (12, 29)
    ],
    DARK
)

polygon(
    [
        (50, 12),
        (83, 31),
        (83, 65),
        (50, 86),
        (17, 65),
        (17, 31)
    ],
    NAVY
)


# ==================================================
# IMPACT SPEED LINES
# ==================================================

line(
    [(15, 43), (29, 43)],
    ORANGE,
    3.5
)

line(
    [(12, 53), (25, 53)],
    ORANGE,
    3.5
)

line(
    [(18, 63), (30, 63)],
    ORANGE,
    3.5
)


# ==================================================
# ROBOTIC FIGHTING FIST
# ==================================================

polygon(
    [
        (32, 66),
        (27, 51),
        (30, 40),
        (38, 35),
        (44, 39),
        (44, 28),
        (53, 26),
        (58, 36),
        (61, 25),
        (70, 27),
        (72, 38),
        (77, 32),
        (85, 37),
        (83, 55),
        (73, 68),
        (64, 77),
        (44, 77)
    ],
    METAL,
    DARK,
    2.7
)


# Knuckle highlights.

polygon(
    [
        (32, 42),
        (38, 38),
        (44, 42),
        (44, 50),
        (33, 47)
    ],
    METAL_LIGHT
)

polygon(
    [
        (47, 30),
        (53, 29),
        (57, 40),
        (47, 43)
    ],
    METAL_LIGHT
)

polygon(
    [
        (63, 29),
        (68, 30),
        (70, 42),
        (61, 43)
    ],
    METAL_LIGHT
)

polygon(
    [
        (77, 36),
        (82, 39),
        (80, 47),
        (73, 46)
    ],
    METAL_LIGHT
)


# Mechanical fist armor.

polygon(
    [
        (32, 51),
        (47, 56),
        (63, 49),
        (77, 53),
        (68, 66),
        (57, 72),
        (43, 70)
    ],
    METAL_DARK,
    DARK,
    2
)

line(
    [(44, 41), (48, 50)],
    DARK,
    2.5
)

line(
    [(58, 36), (60, 46)],
    DARK,
    2.5
)

line(
    [(71, 40), (71, 48)],
    DARK,
    2.5
)


# ==================================================
# WRIST ENERGY CUFF
# ==================================================

polygon(
    [
        (43, 72),
        (64, 72),
        (64, 82),
        (43, 82)
    ],
    DARK
)

polygon(
    [
        (46, 74),
        (61, 74),
        (61, 79),
        (46, 79)
    ],
    CYAN
)


# ==================================================
# EXPORT ICON FILES
# ==================================================

png_path = ICON_DIR / "game_icon.png"

ico_path = ICON_DIR / "game_icon.ico"

image.save(png_path)

image.resize(
    (256, 256),
    Image.Resampling.LANCZOS
).save(
    ico_path,
    format="ICO",
    sizes=[
        (16, 16),
        (24, 24),
        (32, 32),
        (48, 48),
        (64, 64),
        (128, 128),
        (256, 256)
    ]
)

print("=" * 50)
print("TARGET CRUSHER 3D ICON CREATED")
print("=" * 50)

print("PNG:", png_path)
print("ICO:", ico_path)
