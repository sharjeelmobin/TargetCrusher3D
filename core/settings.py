from panda3d.core import loadPrcFileData


# ==================================================
# APPLICATION SETTINGS
# ==================================================

GAME_TITLE = "TARGET CRUSHER 3D"
GAME_VERSION = "1.0.0"

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

TARGET_FPS = 30

SHOW_FPS = True
FULLSCREEN = False


# ==================================================
# WEBCAM SETTINGS
# ==================================================

CAMERA_INDEX = 0

WEBCAM_WIDTH = 640
WEBCAM_HEIGHT = 480

WEBCAM_FPS = 30
POSE_TARGET_FPS = 15


# ==================================================
# ARENA SETTINGS
# ==================================================

ARENA_RADIUS = 5.0

ARENA_SEGMENTS = 64

ARENA_HEIGHT = 0.4

FLOOR_SIZE = 22

GRID_SPACING = 1.0


# ==================================================
# COLOR PALETTE
# ==================================================

COLOR_BACKGROUND = (0.012, 0.020, 0.045, 1)

COLOR_FLOOR = (0.025, 0.040, 0.075, 1)

COLOR_PLATFORM = (0.065, 0.100, 0.160, 1)

COLOR_PLATFORM_TOP = (0.090, 0.140, 0.210, 1)

COLOR_DARK_METAL = (0.040, 0.065, 0.100, 1)

COLOR_LIGHT_METAL = (0.180, 0.240, 0.320, 1)

COLOR_CYAN = (0.020, 0.850, 1.000, 1)

COLOR_ORANGE = (1.000, 0.420, 0.060, 1)

COLOR_PURPLE = (0.480, 0.200, 1.000, 1)

COLOR_GRID = (0.065, 0.150, 0.220, 1)

COLOR_WHITE = (0.850, 0.920, 1.000, 1)


# ==================================================
# ENGINE CONFIGURATION
# ==================================================

def configure_engine():

    configuration = f"""
        window-title {GAME_TITLE}
        win-size {WINDOW_WIDTH} {WINDOW_HEIGHT}

        fullscreen {str(FULLSCREEN).lower()}

        sync-video true

        show-frame-rate-meter {str(SHOW_FPS).lower()}

        framebuffer-multisample false
        multisamples 0

        framebuffer-srgb false

        texture-anisotropic-degree 1

        clock-mode limited
        clock-frame-rate {TARGET_FPS}

        notify-level warning
    """

    loadPrcFileData("", configuration)
