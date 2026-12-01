import math

from panda3d.core import Vec3


class ArenaCamera:

    def __init__(self, app):

        self.app = app
        self.camera = app.camera

        self.app.disableMouse()

        self.target = Vec3(0, 0, 1.1)

        self.angle = 0.0
        self.target_angle = 0.0

        self.distance = 17.0
        self.target_distance = 17.0

        self.elevation = 27.0
        self.target_elevation = 27.0

        self.minimum_distance = 5.5
        self.maximum_distance = 24.0

        self.app.camLens.setFov(55)
        self.app.camLens.setNearFar(0.1, 100)

        self.keys = {
            "left": False,
            "right": False,
            "up": False,
            "down": False
        }

        self.setup_controls()
        self.apply_position()

    # ==============================================
    # INPUT CONTROLS
    # ==============================================

    def setup_controls(self):

        controls = {
            "arrow_left": "left",
            "arrow_right": "right",
            "arrow_up": "up",
            "arrow_down": "down"
        }

        for event, key in controls.items():

            self.app.accept(
                event,
                self.set_key,
                [key, True]
            )

            self.app.accept(
                event + "-up",
                self.set_key,
                [key, False]
            )

        self.app.accept(
            "wheel_up",
            self.zoom,
            [-1.0]
        )

        self.app.accept(
            "wheel_down",
            self.zoom,
            [1.0]
        )

        self.app.accept(
            "r",
            self.reset
        )

    def set_key(self, key, value):

        self.keys[key] = value

    # ==============================================
    # CAMERA ZOOM
    # ==============================================

    def zoom(self, amount):

        self.target_distance += amount

        self.target_distance = max(
            self.minimum_distance,
            min(
                self.maximum_distance,
                self.target_distance
            )
        )

    # ==============================================
    # CAMERA RESET
    # ==============================================

    def reset(self):

        self.target_angle = 0.0
        self.target_distance = 17.0
        self.target_elevation = 27.0

        self.target.setZ(1.1)

        if hasattr(self.app, "character_view"):

            self.app.character_view = False

    # ==============================================
    # CAMERA POSITION CALCULATION
    # ==============================================

    def apply_position(self):

        angle = math.radians(self.angle)

        elevation = math.radians(self.elevation)

        horizontal_distance = (
            self.distance * math.cos(elevation)
        )

        x = horizontal_distance * math.sin(angle)

        y = -horizontal_distance * math.cos(angle)

        z = self.distance * math.sin(elevation)

        self.camera.setPos(
            self.target.x + x,
            self.target.y + y,
            self.target.z + z
        )

        self.camera.lookAt(self.target)

    # ==============================================
    # CAMERA ANIMATION
    # ==============================================

    def update(self, dt):

        rotation_speed = 65.0
        elevation_speed = 30.0

        if self.keys["left"]:

            self.target_angle -= rotation_speed * dt

        if self.keys["right"]:

            self.target_angle += rotation_speed * dt

        if self.keys["up"]:

            self.target_elevation += elevation_speed * dt

        if self.keys["down"]:

            self.target_elevation -= elevation_speed * dt

        self.target_elevation = max(
            12.0,
            min(
                65.0,
                self.target_elevation
            )
        )

        # Exponential smoothing.
        smoothing = 1.0 - math.exp(-8.0 * dt)

        self.angle += (
            self.target_angle - self.angle
        ) * smoothing

        self.distance += (
            self.target_distance - self.distance
        ) * smoothing

        self.elevation += (
            self.target_elevation - self.elevation
        ) * smoothing

        self.apply_position()
