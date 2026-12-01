import math

from core.settings import (

    ARENA_RADIUS,
    ARENA_SEGMENTS,
    ARENA_HEIGHT,

    FLOOR_SIZE,
    GRID_SPACING,

    COLOR_FLOOR,
    COLOR_PLATFORM,
    COLOR_PLATFORM_TOP,
    COLOR_DARK_METAL,
    COLOR_LIGHT_METAL,
    COLOR_CYAN,
    COLOR_ORANGE,
    COLOR_PURPLE,
    COLOR_GRID

)

from graphics.geometry import (

    create_box,
    create_cylinder,
    create_ring,
    create_grid,
    create_octahedron,
    create_line

)


class Arena:

    def __init__(self, render):

        self.render = render

        self.root = render.attachNewNode(
            "arena_root"
        )

        self.animated_rings = []

        self.floating_objects = []

        self.pulsing_objects = []

        self.elapsed_time = 0.0

        self.animation_enabled = True

        self.create_floor()

        self.create_platform()

        self.create_platform_rings()

        self.create_radial_markings()

        self.create_center_pad()

        self.create_pillars()

        self.create_background()

        self.create_floating_objects()

        self.create_outer_boundary()


    # ==============================================
    # ADD OBJECT TO ARENA
    # ==============================================

    def attach(
        self,
        node,
        position=(0, 0, 0),
        parent=None
    ):

        if parent is None:

            parent = self.root

        node.reparentTo(parent)

        node.setPos(*position)

        return node


    # ==============================================
    # FLOOR
    # ==============================================

    def create_floor(self):

        floor = create_box(

            "main_floor",

            width=FLOOR_SIZE,

            depth=FLOOR_SIZE,

            height=0.15,

            color=COLOR_FLOOR

        )

        self.attach(
            floor,
            (0, 0, -0.12)
        )

        grid = create_grid(

            "floor_grid",

            size=FLOOR_SIZE,

            spacing=GRID_SPACING,

            color=COLOR_GRID

        )

        self.attach(
            grid,
            (0, 0, -0.035)
        )


    # ==============================================
    # MAIN CIRCULAR PLATFORM
    # ==============================================

    def create_platform(self):

        base = create_cylinder(

            "platform_base",

            radius=ARENA_RADIUS + 0.18,

            height=0.18,

            segments=ARENA_SEGMENTS,

            color=COLOR_DARK_METAL

        )

        self.attach(
            base,
            (0, 0, 0.08)
        )

        platform = create_cylinder(

            "main_platform",

            radius=ARENA_RADIUS,

            height=ARENA_HEIGHT,

            segments=ARENA_SEGMENTS,

            color=COLOR_PLATFORM,

            top_color=COLOR_PLATFORM_TOP

        )

        self.attach(
            platform,
            (0, 0, 0.30)
        )

        top_plate = create_cylinder(

            "platform_top_plate",

            radius=ARENA_RADIUS - 0.15,

            height=0.05,

            segments=ARENA_SEGMENTS,

            color=COLOR_DARK_METAL,

            top_color=COLOR_PLATFORM

        )

        self.attach(
            top_plate,
            (0, 0, 0.525)
        )


    # ==============================================
    # PLATFORM RINGS
    # ==============================================

    def create_platform_rings(self):

        outer_ring = create_ring(

            "outer_cyan_ring",

            inner_radius=4.77,

            outer_radius=4.90,

            segments=64,

            color=COLOR_CYAN

        )

        self.attach(
            outer_ring,
            (0, 0, 0.505)
        )

        inner_ring = create_ring(

            "inner_ring",

            inner_radius=4.30,

            outer_radius=4.34,

            segments=64,

            color=COLOR_GRID

        )

        self.attach(
            inner_ring,
            (0, 0, 0.56)
        )

        # Animated ring composed of separate arcs.
        rotating_ring = self.root.attachNewNode(
            "rotating_ring"
        )

        rotating_ring.setZ(0.57)

        for i in range(8):

            start_angle = i * 45 + 4

            end_angle = start_angle + 28

            arc = create_ring(

                f"cyan_arc_{i}",

                inner_radius=4.47,

                outer_radius=4.57,

                segments=10,

                color=COLOR_CYAN,

                start_angle=start_angle,

                end_angle=end_angle

            )

            self.attach(
                arc,
                parent=rotating_ring
            )

        rotating_ring.flattenStrong()

        self.animated_rings.append(
            (rotating_ring, 12.0)
        )

        # Counter-rotating inner ring.
        orange_ring = self.root.attachNewNode(
            "orange_rotating_ring"
        )

        orange_ring.setZ(0.565)

        for i in range(6):

            start_angle = i * 60 + 5

            arc = create_ring(

                f"orange_arc_{i}",

                inner_radius=3.82,

                outer_radius=3.91,

                segments=10,

                color=COLOR_ORANGE,

                start_angle=start_angle,

                end_angle=start_angle + 20

            )

            self.attach(
                arc,
                parent=orange_ring
            )

        orange_ring.flattenStrong()

        self.animated_rings.append(
            (orange_ring, -9.0)
        )


    # ==============================================
    # RADIAL FLOOR MARKINGS
    # ==============================================

    def create_radial_markings(self):

        markings = self.root.attachNewNode(
            "radial_markings"
        )

        for i in range(32):

            angle = (
                2 * math.pi * i / 32
            )

            radius = 4.12

            x = radius * math.cos(angle)

            y = radius * math.sin(angle)

            marking = create_box(

                f"radial_marking_{i}",

                width=0.08,

                depth=0.22,

                height=0.015,

                color=COLOR_CYAN

                if i % 4 == 0

                else COLOR_GRID

            )

            self.attach(
                marking,
                (x, y, 0.565),
                markings
            )

            marking.setH(
                math.degrees(angle) - 90
            )

            marking.setLightOff()

        markings.flattenStrong()


    # ==============================================
    # CHARACTER CENTER PAD
    # ==============================================

    def create_center_pad(self):

        pad = create_cylinder(

            "player_pad",

            radius=1.75,

            height=0.10,

            segments=48,

            color=COLOR_LIGHT_METAL,

            top_color=COLOR_DARK_METAL

        )

        self.attach(
            pad,
            (0, 0, 0.60)
        )

        ring = create_ring(

            "player_pad_ring",

            inner_radius=1.53,

            outer_radius=1.64,

            segments=48,

            color=COLOR_CYAN

        )

        self.attach(
            ring,
            (0, 0, 0.655)
        )

        self.pulsing_objects.append(
            ring
        )

        # Crosshair floor pattern.
        for i in range(4):

            angle = i * 90

            radians = math.radians(angle)

            start = (

                0.55 * math.cos(radians),

                0.55 * math.sin(radians),

                0.657

            )

            end = (

                1.25 * math.cos(radians),

                1.25 * math.sin(radians),

                0.657

            )

            line = create_line(

                f"center_line_{i}",

                start,

                end,

                COLOR_GRID,

                2.0

            )

            self.attach(line)

        center = create_ring(

            "center_circle",

            inner_radius=0.36,

            outer_radius=0.40,

            segments=32,

            color=COLOR_CYAN

        )

        self.attach(
            center,
            (0, 0, 0.657)
        )


    # ==============================================
    # SURROUNDING PILLARS
    # ==============================================

    def create_pillars(self):

        pillars = self.root.attachNewNode(
            "arena_pillars"
        )

        angles = [
            15,
            45,
            75,
            105,
            135,
            165
        ]

        for i, angle in enumerate(angles):

            radians = math.radians(angle)

            radius = 7.2

            x = radius * math.cos(radians)

            y = radius * math.sin(radians)

            pillar_root = pillars.attachNewNode(
                f"pillar_{i}"
            )

            pillar_root.setPos(
                x,
                y,
                0
            )

            pillar_root.setH(
                angle - 90
            )

            base = create_cylinder(

                f"pillar_base_{i}",

                radius=0.48,

                height=0.20,

                segments=16,

                color=COLOR_LIGHT_METAL

            )

            self.attach(
                base,
                (0, 0, 0.1),
                pillar_root
            )

            body = create_box(

                f"pillar_body_{i}",

                width=0.48,

                depth=0.48,

                height=3.1,

                color=COLOR_DARK_METAL

            )

            self.attach(
                body,
                (0, 0, 1.72),
                pillar_root
            )

            cap = create_box(

                f"pillar_cap_{i}",

                width=0.65,

                depth=0.65,

                height=0.18,

                color=COLOR_LIGHT_METAL

            )

            self.attach(
                cap,
                (0, 0, 3.35),
                pillar_root
            )

            # Cyan decorative lighting strip.
            strip = create_box(

                f"pillar_light_{i}",

                width=0.09,

                depth=0.025,

                height=2.65,

                color=COLOR_CYAN

            )

            self.attach(
                strip,
                (0, -0.255, 1.72),
                pillar_root
            )

            strip.setLightOff()

            top_light = create_cylinder(

                f"pillar_top_light_{i}",

                radius=0.18,

                height=0.08,

                segments=12,

                color=COLOR_ORANGE

            )

            self.attach(
                top_light,
                (0, 0, 3.49),
                pillar_root
            )

            top_light.setLightOff()

        pillars.flattenStrong()


    # ==============================================
    # FUTURISTIC BACKGROUND
    # ==============================================

    def create_background(self):

        structures = self.root.attachNewNode(
            "background_structures"
        )

        for i in range(9):

            x = -10 + i * 2.5

            height = 2.5 + (
                (i * 7) % 5
            ) * 0.65

            building = create_box(

                f"background_tower_{i}",

                width=1.3,

                depth=1.7,

                height=height,

                color=COLOR_DARK_METAL

            )

            self.attach(
                building,
                (x, 10.0, height / 2),
                structures
            )

            for j in range(3):

                strip = create_box(

                    f"background_strip_{i}_{j}",

                    width=0.04,

                    depth=0.02,

                    height=height * 0.7,

                    color=COLOR_GRID

                )

                self.attach(
                    strip,
                    (
                        x - 0.35 + j * 0.35,
                        9.14,
                        height / 2
                    ),
                    structures
                )

                strip.setLightOff()

        structures.flattenStrong()


    # ==============================================
    # FLOATING DECORATIVE OBJECTS
    # ==============================================

    def create_floating_objects(self):

        for i in range(4):

            angle = (
                2 * math.pi * i / 4
                + math.pi / 4
            )

            radius = 6.0

            x = radius * math.cos(angle)

            y = radius * math.sin(angle)

            height = 1.4

            color = (

                COLOR_CYAN

                if i % 2 == 0

                else COLOR_PURPLE

            )

            crystal = create_octahedron(

                f"floating_crystal_{i}",

                radius=0.28,

                color=color

            )

            self.attach(
                crystal,
                (x, y, height)
            )

            crystal.setLightOff()

            self.floating_objects.append({

                "node": crystal,

                "height": height,

                "phase": i * 1.5,

                "speed": 25 + i * 8

            })

            base = create_ring(

                f"crystal_base_ring_{i}",

                inner_radius=0.36,

                outer_radius=0.42,

                segments=24,

                color=color

            )

            self.attach(
                base,
                (x, y, 0.015)
            )


    # ==============================================
    # OUTER BOUNDARY
    # ==============================================

    def create_outer_boundary(self):

        ring = create_ring(

            "outer_boundary",

            inner_radius=6.65,

            outer_radius=6.70,

            segments=64,

            color=COLOR_GRID

        )

        self.attach(
            ring,
            (0, 0, 0.02)
        )

        boundary = self.root.attachNewNode(
            "boundary_markings"
        )

        for i in range(24):

            angle = i * 15

            radians = math.radians(angle)

            radius = 6.85

            x = radius * math.cos(radians)

            y = radius * math.sin(radians)

            marker = create_box(

                f"boundary_marker_{i}",

                width=0.16,

                depth=0.06,

                height=0.025,

                color=COLOR_ORANGE

                if i % 3 == 0

                else COLOR_GRID

            )

            self.attach(
                marker,
                (x, y, 0.025),
                boundary
            )

            marker.setH(angle)

            marker.setLightOff()

        boundary.flattenStrong()


    # ==============================================
    # ANIMATION CONTROL
    # ==============================================

    def toggle_animation(self):

        self.animation_enabled = (
            not self.animation_enabled
        )

        return self.animation_enabled


    # ==============================================
    # UPDATE ARENA ANIMATIONS
    # ==============================================

    def update(self, dt):

        if not self.animation_enabled:

            return

        self.elapsed_time += dt

        # Circular rotations.
        for ring, speed in self.animated_rings:

            ring.setH(

                ring.getH()

                + speed * dt

            )

        # Floating crystal animations.
        for item in self.floating_objects:

            node = item["node"]

            height = (

                item["height"]

                + math.sin(

                    self.elapsed_time * 1.8

                    + item["phase"]

                ) * 0.25

            )

            node.setZ(height)

            node.setH(

                node.getH()

                + item["speed"] * dt

            )

            node.setP(

                math.sin(

                    self.elapsed_time

                    + item["phase"]

                ) * 15

            )

        # Pulsing center platform.
        pulse = (

            0.75

            + 0.25

            * math.sin(
                self.elapsed_time * 2.0
            )

        )

        for node in self.pulsing_objects:

            node.setColorScale(

                pulse,

                pulse,

                pulse,

                1

            )


    def destroy(self):

        self.root.removeNode()
