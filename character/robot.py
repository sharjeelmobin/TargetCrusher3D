import math

from panda3d.core import Vec3

from graphics.geometry import (
    create_box,
    create_cylinder,
    create_ring,
    create_octahedron
)


# ==================================================
# ROBOT COLOR PALETTE
# ==================================================

ARMOR = (0.28, 0.36, 0.46, 1)

ARMOR_LIGHT = (0.55, 0.65, 0.76, 1)

ARMOR_DARK = (0.09, 0.13, 0.20, 1)

JOINT_COLOR = (0.035, 0.055, 0.085, 1)

BLACK = (0.018, 0.028, 0.045, 1)

CYAN = (0.02, 0.85, 1.00, 1)

ORANGE = (1.00, 0.42, 0.06, 1)

WHITE = (0.80, 0.90, 1.00, 1)


# ==================================================
# PROCEDURAL HUMANOID ROBOT
# ==================================================

class Robot:

    def __init__(self, render):

        self.render = render

        self.root = render.attachNewNode(
            "humanoid_robot"
        )

        # Top surface of the center platform.
        self.root.setPos(0, 0, 0.655)

        self.joints = {}

        self.energy_objects = []

        self.create_lower_body()

        self.create_upper_body()

        self.create_head()

        self.create_arm("left", 1)

        self.create_arm("right", -1)

        self.set_default_pose()


    # ==============================================
    # GEOMETRY HELPERS
    # ==============================================

    def attach(
        self,
        node,
        parent,
        position=(0, 0, 0),
        rotation=(0, 0, 0),
        emissive=False
    ):

        node.reparentTo(parent)

        node.setPos(*position)

        node.setHpr(*rotation)

        if emissive:

            node.setLightOff()

        return node


    def box(
        self,
        parent,
        name,
        size,
        position,
        color=ARMOR,
        rotation=(0, 0, 0),
        emissive=False
    ):

        node = create_box(
            name,
            width=size[0],
            depth=size[1],
            height=size[2],
            color=color
        )

        return self.attach(
            node,
            parent,
            position,
            rotation,
            emissive
        )


    def cylinder(
        self,
        parent,
        name,
        radius,
        height,
        position,
        color=ARMOR,
        rotation=(0, 0, 0),
        segments=16,
        emissive=False
    ):

        node = create_cylinder(
            name,
            radius=radius,
            height=height,
            segments=segments,
            color=color
        )

        return self.attach(
            node,
            parent,
            position,
            rotation,
            emissive
        )


    def create_joint(
        self,
        name,
        parent,
        position
    ):

        joint = parent.attachNewNode(name)

        joint.setPos(*position)

        self.joints[name] = joint

        return joint


    # ==============================================
    # LOWER BODY
    # ==============================================

    def create_lower_body(self):

        self.pelvis = self.create_joint(
            "pelvis",
            self.root,
            (0, 0, 1.48)
        )

        self.box(
            self.pelvis,
            "pelvis_frame",
            (0.78, 0.48, 0.30),
            (0, 0, 0),
            ARMOR_DARK
        )

        self.box(
            self.pelvis,
            "pelvis_front_armor",
            (0.65, 0.12, 0.24),
            (0, -0.27, 0),
            ARMOR
        )

        self.box(
            self.pelvis,
            "belt_energy_strip",
            (0.35, 0.025, 0.055),
            (0, -0.34, 0.07),
            CYAN,
            emissive=True
        )

        self.create_leg(
            "left",
            1
        )

        self.create_leg(
            "right",
            -1
        )


    # ==============================================
    # LEGS AND FEET
    # ==============================================

    def create_leg(self, side, direction):

        hip = self.create_joint(
            f"{side}_hip",
            self.pelvis,
            (direction * 0.29, 0, -0.10)
        )

        self.cylinder(
            hip,
            f"{side}_hip_joint",
            0.16,
            0.27,
            (0, 0, 0),
            JOINT_COLOR,
            (0, 90, 0)
        )

        self.box(
            hip,
            f"{side}_thigh",
            (0.29, 0.34, 0.55),
            (0, 0, -0.31),
            ARMOR
        )

        self.box(
            hip,
            f"{side}_thigh_armor",
            (0.24, 0.08, 0.40),
            (0, -0.19, -0.29),
            ARMOR_LIGHT
        )

        self.box(
            hip,
            f"{side}_thigh_strip",
            (0.045, 0.025, 0.26),
            (direction * 0.07, -0.24, -0.29),
            CYAN,
            emissive=True
        )

        knee = self.create_joint(
            f"{side}_knee",
            hip,
            (0, 0, -0.62)
        )

        self.cylinder(
            knee,
            f"{side}_knee_joint",
            0.15,
            0.31,
            (0, 0, 0),
            JOINT_COLOR,
            (0, 90, 0)
        )

        self.box(
            knee,
            f"{side}_knee_armor",
            (0.27, 0.12, 0.22),
            (0, -0.14, 0),
            ARMOR_DARK
        )

        self.box(
            knee,
            f"{side}_shin",
            (0.28, 0.33, 0.49),
            (0, 0, -0.29),
            ARMOR
        )

        self.box(
            knee,
            f"{side}_shin_armor",
            (0.23, 0.09, 0.40),
            (0, -0.20, -0.29),
            ARMOR_LIGHT
        )

        self.box(
            knee,
            f"{side}_shin_strip",
            (0.045, 0.025, 0.26),
            (0, -0.255, -0.28),
            ORANGE,
            emissive=True
        )

        ankle = self.create_joint(
            f"{side}_ankle",
            knee,
            (0, 0, -0.56)
        )

        self.box(
            ankle,
            f"{side}_foot",
            (0.37, 0.56, 0.20),
            (0, -0.10, -0.10),
            ARMOR_DARK
        )

        self.box(
            ankle,
            f"{side}_foot_armor",
            (0.32, 0.35, 0.09),
            (0, -0.18, 0.035),
            ARMOR_LIGHT
        )

        self.box(
            ankle,
            f"{side}_foot_light",
            (0.23, 0.025, 0.045),
            (0, -0.39, -0.06),
            CYAN,
            emissive=True
        )

        ankle.flattenStrong()


    # ==============================================
    # UPPER BODY
    # ==============================================

    def create_upper_body(self):

        self.upper_body = self.create_joint(
            "upper_body",
            self.pelvis,
            (0, 0, 0.20)
        )

        self.torso = self.upper_body.attachNewNode(
            "torso_geometry"
        )

        # Mechanical abdomen.
        self.cylinder(
            self.torso,
            "abdomen_connector",
            0.19,
            0.30,
            (0, 0, 0.12),
            JOINT_COLOR
        )

        self.box(
            self.torso,
            "abdomen",
            (0.53, 0.38, 0.27),
            (0, 0, 0.20),
            ARMOR_DARK
        )

        # Main torso.
        self.box(
            self.torso,
            "main_torso",
            (0.88, 0.48, 0.64),
            (0, 0, 0.61),
            ARMOR
        )

        self.box(
            self.torso,
            "chest_center",
            (0.50, 0.13, 0.44),
            (0, -0.27, 0.65),
            ARMOR_DARK
        )

        # Chest armor plates.
        for direction in (-1, 1):

            self.box(
                self.torso,
                f"chest_plate_{direction}",
                (0.31, 0.16, 0.27),
                (
                    direction * 0.27,
                    -0.25,
                    0.79
                ),
                ARMOR_LIGHT,
                (
                    0,
                    0,
                    direction * -12
                )
            )

            self.box(
                self.torso,
                f"side_armor_{direction}",
                (0.18, 0.43, 0.42),
                (
                    direction * 0.44,
                    0.015,
                    0.48
                ),
                ARMOR_DARK
            )

            self.box(
                self.torso,
                f"chest_strip_{direction}",
                (0.055, 0.025, 0.21),
                (
                    direction * 0.36,
                    -0.345,
                    0.70
                ),
                ORANGE,
                emissive=True
            )

        # Mechanical spine.
        self.box(
            self.torso,
            "backpack",
            (0.52, 0.22, 0.48),
            (0, 0.34, 0.60),
            ARMOR_DARK
        )

        for direction in (-1, 1):

            self.box(
                self.torso,
                f"back_light_{direction}",
                (0.065, 0.025, 0.30),
                (
                    direction * 0.16,
                    0.46,
                    0.60
                ),
                CYAN,
                emissive=True
            )

        self.torso.flattenStrong()

        self.create_energy_core()


    # ==============================================
    # CHEST ENERGY CORE
    # ==============================================

    def create_energy_core(self):

        core_root = self.upper_body.attachNewNode(
            "energy_core_root"
        )

        core_root.setPos(
            0,
            -0.36,
            0.64
        )

        self.cylinder(
            core_root,
            "core_housing",
            0.17,
            0.08,
            (0, 0, 0),
            ARMOR_LIGHT,
            (0, 90, 0),
            segments=24
        )

        self.cylinder(
            core_root,
            "core_dark_inner",
            0.135,
            0.04,
            (0, -0.05, 0),
            BLACK,
            (0, 90, 0),
            segments=24
        )

        ring = create_ring(
            "core_ring",
            inner_radius=0.105,
            outer_radius=0.135,
            segments=24,
            color=CYAN
        )

        ring = self.attach(
            ring,
            core_root,
            (0, -0.075, 0),
            (0, 90, 0),
            True
        )

        crystal = create_octahedron(
            "core_crystal",
            radius=0.075,
            color=CYAN
        )

        crystal = self.attach(
            crystal,
            core_root,
            (0, -0.095, 0),
            emissive=True
        )

        self.energy_objects.append(ring)

        self.energy_objects.append(crystal)


    # ==============================================
    # HEAD AND HELMET
    # ==============================================

    def create_head(self):

        self.head = self.create_joint(
            "head",
            self.upper_body,
            (0, 0, 1.00)
        )

        self.cylinder(
            self.head,
            "neck_joint",
            0.12,
            0.15,
            (0, 0, 0),
            JOINT_COLOR
        )

        helmet = self.head.attachNewNode(
            "helmet_geometry"
        )

        self.box(
            helmet,
            "helmet",
            (0.53, 0.43, 0.43),
            (0, 0, 0.30),
            ARMOR
        )

        self.box(
            helmet,
            "helmet_top",
            (0.43, 0.37, 0.09),
            (0, 0.015, 0.555),
            ARMOR_LIGHT
        )

        self.box(
            helmet,
            "face_panel",
            (0.46, 0.08, 0.28),
            (0, -0.24, 0.32),
            BLACK
        )

        self.box(
            helmet,
            "visor",
            (0.39, 0.035, 0.085),
            (0, -0.30, 0.37),
            CYAN,
            emissive=True
        )

        self.box(
            helmet,
            "chin_armor",
            (0.32, 0.13, 0.12),
            (0, -0.20, 0.16),
            ARMOR_LIGHT
        )

        # Helmet side panels.
        for direction in (-1, 1):

            self.box(
                helmet,
                f"helmet_side_{direction}",
                (0.09, 0.30, 0.29),
                (
                    direction * 0.29,
                    0.015,
                    0.30
                ),
                ARMOR_DARK
            )

            self.box(
                helmet,
                f"helmet_side_light_{direction}",
                (0.025, 0.16, 0.065),
                (
                    direction * 0.345,
                    0.015,
                    0.34
                ),
                ORANGE,
                emissive=True
            )

        # Small communication antenna.
        self.box(
            helmet,
            "antenna",
            (0.045, 0.045, 0.21),
            (0.16, 0.10, 0.68),
            ARMOR_DARK
        )

        self.box(
            helmet,
            "antenna_light",
            (0.065, 0.065, 0.055),
            (0.16, 0.10, 0.80),
            CYAN,
            emissive=True
        )

        helmet.flattenStrong()


    # ==============================================
    # ARMS
    # ==============================================

    def create_arm(self, side, direction):

        shoulder = self.create_joint(
            f"{side}_shoulder",
            self.upper_body,
            (
                direction * 0.64,
                0,
                0.80
            )
        )

        shoulder_geometry = shoulder.attachNewNode(
            f"{side}_shoulder_geometry"
        )

        self.cylinder(
            shoulder_geometry,
            f"{side}_shoulder_joint",
            0.20,
            0.30,
            (0, 0, 0),
            JOINT_COLOR,
            (0, 90, 0)
        )

        # Shoulder armor.
        self.box(
            shoulder_geometry,
            f"{side}_shoulder_armor",
            (0.43, 0.42, 0.29),
            (direction * 0.04, 0, 0.04),
            ARMOR_LIGHT
        )

        self.box(
            shoulder_geometry,
            f"{side}_shoulder_light",
            (0.28, 0.025, 0.07),
            (
                direction * 0.04,
                -0.225,
                0.075
            ),
            CYAN,
            emissive=True
        )

        # Upper arm.
        self.box(
            shoulder_geometry,
            f"{side}_upper_arm_frame",
            (0.25, 0.27, 0.48),
            (0, 0, -0.30),
            ARMOR_DARK
        )

        self.box(
            shoulder_geometry,
            f"{side}_upper_arm_armor",
            (0.32, 0.34, 0.40),
            (0, 0, -0.30),
            ARMOR
        )

        self.box(
            shoulder_geometry,
            f"{side}_upper_arm_front",
            (0.23, 0.06, 0.28),
            (0, -0.18, -0.30),
            ARMOR_LIGHT
        )

        shoulder_geometry.flattenStrong()

        # Elbow joint.
        elbow = self.create_joint(
            f"{side}_elbow",
            shoulder,
            (0, 0, -0.60)
        )

        forearm = elbow.attachNewNode(
            f"{side}_forearm_geometry"
        )

        self.cylinder(
            forearm,
            f"{side}_elbow_joint",
            0.14,
            0.30,
            (0, 0, 0),
            JOINT_COLOR,
            (0, 90, 0)
        )

        self.cylinder(
            forearm,
            f"{side}_elbow_indicator",
            0.075,
            0.025,
            (0, -0.16, 0),
            CYAN,
            (0, 90, 0),
            emissive=True
        )

        # Mechanical forearm.
        self.box(
            forearm,
            f"{side}_forearm_frame",
            (0.27, 0.29, 0.45),
            (0, 0, -0.26),
            ARMOR_DARK
        )

        self.box(
            forearm,
            f"{side}_forearm_armor",
            (0.37, 0.37, 0.39),
            (0, 0, -0.28),
            ARMOR
        )

        self.box(
            forearm,
            f"{side}_forearm_front",
            (0.29, 0.07, 0.32),
            (0, -0.19, -0.28),
            ARMOR_LIGHT
        )

        self.box(
            forearm,
            f"{side}_forearm_light",
            (0.055, 0.025, 0.22),
            (0, -0.235, -0.28),
            ORANGE,
            emissive=True
        )

        forearm.flattenStrong()

        wrist = self.create_joint(
            f"{side}_wrist",
            elbow,
            (0, 0, -0.53)
        )

        self.create_fist(
            wrist,
            side,
            direction
        )


    # ==============================================
    # MECHANICAL FISTS
    # ==============================================

    def create_fist(
        self,
        wrist,
        side,
        direction
    ):

        fist = wrist.attachNewNode(
            f"{side}_fist_geometry"
        )

        self.cylinder(
            fist,
            f"{side}_wrist_connector",
            0.115,
            0.13,
            (0, 0, 0),
            JOINT_COLOR
        )

        self.box(
            fist,
            f"{side}_fist_base",
            (0.32, 0.32, 0.29),
            (0, 0, -0.16),
            ARMOR_DARK
        )

        self.box(
            fist,
            f"{side}_fist_armor",
            (0.34, 0.12, 0.24),
            (0, -0.17, -0.16),
            ARMOR_LIGHT
        )

        # Four mechanical fingers.
        for i in range(4):

            x = -0.12 + i * 0.08

            self.box(
                fist,
                f"{side}_finger_{i}",
                (0.065, 0.19, 0.11),
                (x, -0.05, -0.30),
                ARMOR
            )

        # Thumb.
        self.box(
            fist,
            f"{side}_thumb",
            (0.10, 0.17, 0.16),
            (
                -direction * 0.18,
                -0.045,
                -0.14
            ),
            ARMOR_LIGHT
        )

        self.box(
            fist,
            f"{side}_fist_light",
            (0.20, 0.025, 0.045),
            (0, -0.245, -0.13),
            CYAN,
            emissive=True
        )

        fist.flattenStrong()

        # Future collision detection point.
        hit_point = wrist.attachNewNode(
            f"{side}_hit_point"
        )

        hit_point.setPos(
            0,
            0,
            -0.30
        )

        self.joints[
            f"{side}_hit_point"
        ] = hit_point


    # ==============================================
    # DEFAULT CHARACTER POSE
    # ==============================================

    def set_default_pose(self):

        self.joints["left_shoulder"].setHpr(
            0, -28, -12
        )

        self.joints["right_shoulder"].setHpr(
            0, -28, 12
        )

        self.joints["left_elbow"].setP(-92)

        self.joints["right_elbow"].setP(-92)

        self.joints["left_wrist"].setHpr(
            0, 0, 0
        )

        self.joints["right_wrist"].setHpr(
            0, 0, 0
        )


    # ==============================================
    # JOINT ACCESS
    # ==============================================

    def get_joint(self, name):

        return self.joints.get(name)


    def get_fist_position(self, side):

        point = self.joints[
            f"{side}_hit_point"
        ]

        return point.getPos(
            self.render
        )


    # ==============================================
    # ENERGY CORE ANIMATION
    # ==============================================

    def update_energy(self, elapsed_time):

        pulse = (
            0.78
            + 0.22 * math.sin(
                elapsed_time * 3.0
            )
        )

        for node in self.energy_objects:

            node.setColorScale(
                pulse,
                pulse,
                pulse,
                1
            )


    def destroy(self):

        self.root.removeNode()
