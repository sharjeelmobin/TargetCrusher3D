import math

from panda3d.core import (
    Vec3,
    Quat,
    LineSegs
)

from utils.math_utils import (
    clamp,
    normalized_vector,
    orientation_from_direction,
    interpolate_quaternion
)


class CombatAnimator:

    def __init__(self, robot):

        self.robot = robot

        self.fist_radius = 0.22

        self.render = robot.render

        self.duration = 0.30

        self.elapsed_time = 0.0

        self.punch_count = 0

        self.status = "COMBAT READY"

        self.arms = {
            "left": self.create_punch_state(),
            "right": self.create_punch_state()
        }

        self.shoulder_positions = {}

        for side in ("left", "right"):

            shoulder = robot.get_joint(
                f"{side}_shoulder"
            )

            self.shoulder_positions[side] = Vec3(
                shoulder.getPos()
            )

        self.pelvis = robot.get_joint("pelvis")

        self.pelvis_position = Vec3(
            self.pelvis.getPos()
        )

        self.pelvis_rotation = Quat(
            self.pelvis.getQuat()
        )

        self.effect_root = self.render.attachNewNode(
            "combat_effects"
        )

        self.trail_nodes = {
            "left": None,
            "right": None
        }

        self.trail_points = {
            "left": [],
            "right": []
        }

        # Save unenhanced poses to avoid cumulative
        # transformations between rendering frames.
        self.base_transforms = {}

        self.controlled_joints = [

            "pelvis",

            "upper_body",

            "head",

            "left_shoulder",
            "right_shoulder",

            "left_elbow",
            "right_elbow",

            "left_hip",
            "right_hip",

            "left_knee",
            "right_knee",

            "left_ankle",
            "right_ankle"

        ]

    # ==============================================
    # PUNCH STATE
    # ==============================================

    def create_punch_state(self):

        return {

            "active": False,

            "time": 0.0,

            "power": 0.0,

            "direction": Vec3(0, -1, 0),

            "plane": Vec3(1, 0, 0)

        }

    # ==============================================
    # CAPTURE AND RESTORE BASE MOTION
    # ==============================================

    def capture_base_pose(self):

        self.base_transforms = {}

        for name in self.controlled_joints:

            joint = self.robot.get_joint(name)

            self.base_transforms[name] = (
                joint.getTransform()
            )

    def restore_base_pose(self):

        for name, transform in (
            self.base_transforms.items()
        ):

            joint = self.robot.get_joint(name)

            joint.setTransform(transform)

        self.base_transforms.clear()

    # ==============================================
    # EASING FUNCTION
    # ==============================================

    @staticmethod
    def smoothstep(value):

        value = clamp(value, 0.0, 1.0)

        return (
            value * value * (3.0 - 2.0 * value)
        )

    # ==============================================
    # TRIGGER COMBAT ANIMATION
    # ==============================================

    def trigger(self, event):

        side = event["side"]

        state = self.arms[side]

        if state["active"]:

            return

        direction = normalized_vector(
            event["direction"]
        )

        if direction is None:

            return

        # Faster gestures receive stronger animation.
        power = clamp(

            event["velocity"] / 2.5,

            0.45,

            1.0

        )

        state["active"] = True

        state["time"] = 0.0

        state["power"] = power

        state["direction"] = direction

        # Retain the current elbow-plane orientation.
        shoulder = self.robot.get_joint(
            f"{side}_shoulder"
        )

        state["plane"] = shoulder.getQuat(
            self.robot.root
        ).xform(
            Vec3(1, 0, 0)
        )

        self.punch_count += 1

        self.trail_points[side] = []

        print(
            f"[COMBAT] {side.upper()} PUNCH"
            f" | Velocity: {event['velocity']:.2f}"
            f" | Power: {power:.2f}"
        )

    # ==============================================
    # PUNCH ANIMATION ENVELOPE
    # ==============================================

    def get_strength(self, state):

        if not state["active"]:

            return 0.0

        progress = clamp(

            state["time"] / self.duration,

            0.0,

            1.0

        )

        # Very fast extension.
        if progress < 0.28:

            return self.smoothstep(
                progress / 0.28
            )

        # Brief impact phase.
        if progress < 0.43:

            return 1.0

        # Smooth recovery.
        return 1.0 - self.smoothstep(
            (progress - 0.43) / 0.57
        )

    # ==============================================
    # AIM JOINT WITH ANIMATION BLENDING
    # ==============================================

    def blend_joint_direction(
        self,
        name,
        direction,
        plane,
        strength
    ):

        joint = self.robot.get_joint(name)

        parent = joint.getParent()

        local_direction = parent.getRelativeVector(
            self.robot.root,
            direction
        )

        local_plane = parent.getRelativeVector(
            self.robot.root,
            plane
        )

        target_rotation = orientation_from_direction(
            local_direction,
            local_plane
        )

        result = interpolate_quaternion(

            joint.getQuat(),

            target_rotation,

            strength

        )

        joint.setQuat(result)

    # ==============================================
    # ENHANCED SHOULDER AND ELBOW MOVEMENT
    # ==============================================

    def animate_arm(self, side, strength):

        state = self.arms[side]

        if strength <= 0.0:

            return

        direction = state["direction"]

        power = state["power"]

        plane = state["plane"]

        shoulder = self.robot.get_joint(
            f"{side}_shoulder"
        )

        base_position = self.shoulder_positions[side]

        # Small shoulder thrust during extension.
        shoulder.setPos(

            base_position

            + Vec3(
                0,
                -0.13 * strength * power,
                0.035 * strength
            )

        )

        # Blend towards the detected punch direction.
        blend = strength * (
            0.65 + 0.25 * power
        )

        self.blend_joint_direction(

            f"{side}_shoulder",

            direction,

            plane,

            blend

        )

        # Retain a slight bend rather than creating
        # a completely rigid, locked elbow.
        forearm_direction = normalized_vector(

            direction + Vec3(0, 0, 0.06)

        )

        if forearm_direction is not None:

            self.blend_joint_direction(

                f"{side}_elbow",

                forearm_direction,

                plane,

                blend

            )

    # ==============================================
    # UPPER BODY AND WEIGHT TRANSFER
    # ==============================================

    def animate_body(self, left, right):

        difference = left - right

        impact = max(left, right)

        torso = self.robot.get_joint("upper_body")

        head = self.robot.get_joint("head")

        torso_hpr = torso.getHpr()

        torso.setHpr(

            torso_hpr.x - difference * 19,

            torso_hpr.y - impact * 6,

            torso_hpr.z + difference * 3

        )

        # Head stays approximately forward.
        head_hpr = head.getHpr()

        head.setHpr(

            head_hpr.x + difference * 13,

            head_hpr.y + impact * 3,

            head_hpr.z

        )

        # Subtle hip rotation.
        pelvis_hpr = self.pelvis.getHpr()

        self.pelvis.setHpr(

            pelvis_hpr.x - difference * 5,

            pelvis_hpr.y,

            pelvis_hpr.z

        )

        # Small weight-transfer movement.
        self.pelvis.setPos(

            self.pelvis_position

            + Vec3(
                difference * 0.045,
                -impact * 0.045,
                -impact * 0.008
            )

        )

        # Lightweight lower-body articulation.
        for side in ("left", "right"):

            hip = self.robot.get_joint(
                f"{side}_hip"
            )

            knee = self.robot.get_joint(
                f"{side}_knee"
            )

            ankle = self.robot.get_joint(
                f"{side}_ankle"
            )

            hip.setP(
                hip.getP() - impact * 3
            )

            knee.setP(
                knee.getP() + impact * 6
            )

            ankle.setP(
                ankle.getP() - impact * 3
            )

    # ==============================================
    # LIGHTWEIGHT FIST ENERGY TRAILS
    # ==============================================

    def update_trail(self, side, strength):

        points = self.trail_points[side]

        state = self.arms[side]

        if state["active"] and strength > 0.25:

            position = self.robot.get_fist_position(
                side
            )

            points.append(
                (Vec3(position), self.elapsed_time)
            )

        # Remove older trail points.
        points[:] = [

            item for item in points

            if self.elapsed_time - item[1] < 0.13

        ][-5:]

        previous_node = self.trail_nodes[side]

        if previous_node is not None:

            previous_node.removeNode()

            self.trail_nodes[side] = None

        if len(points) < 2:

            return

        lines = LineSegs(
            f"{side}_punch_trail"
        )

        lines.setThickness(2.5)

        for index, item in enumerate(points):

            position = item[0]

            brightness = (
                (index + 1) / len(points)
            )

            if side == "left":

                lines.setColor(

                    0.02,

                    0.85 * brightness,

                    brightness,

                    1

                )

            else:

                lines.setColor(

                    brightness,

                    0.42 * brightness,

                    0.06,

                    1

                )

            if index == 0:

                lines.moveTo(position)

            else:

                lines.drawTo(position)

        trail = self.effect_root.attachNewNode(
            lines.create()
        )

        trail.setLightOff()

        self.trail_nodes[side] = trail

    # ==============================================
    # RESET COMBAT SYSTEM
    # ==============================================

    def reset(self):

        self.restore_base_pose()

        self.arms = {

            "left": self.create_punch_state(),

            "right": self.create_punch_state()

        }

        for side in ("left", "right"):

            self.trail_points[side] = []

            node = self.trail_nodes[side]

            if node is not None:

                node.removeNode()

                self.trail_nodes[side] = None

        self.status = "COMBAT READY"

    # ==============================================
    # MAIN COMBAT ANIMATION UPDATE
    # ==============================================

    def update(self, dt):

        self.elapsed_time += dt

        # Store the original motion-controlled pose.
        self.capture_base_pose()

        for state in self.arms.values():

            if state["active"]:

                state["time"] += dt

                if state["time"] >= self.duration:

                    state["active"] = False

        left = self.get_strength(
            self.arms["left"]
        )

        right = self.get_strength(
            self.arms["right"]
        )

        if left > 0 or right > 0:

            self.animate_body(
                left,
                right
            )

            self.animate_arm(
                "left",
                left
            )

            self.animate_arm(
                "right",
                right
            )

        # Update trails after the final joint transforms.
        self.update_trail("left", left)

        self.update_trail("right", right)

        if left > 0 and right > 0:

            self.status = "DOUBLE STRIKE"

        elif left > 0:

            self.status = "LEFT STRIKE"

        elif right > 0:

            self.status = "RIGHT STRIKE"

        else:

            self.status = "COMBAT READY"

    def is_punching(self):

        return any(

            state["active"]

            for state in self.arms.values()

        )

    def destroy(self):

        self.reset()

        self.effect_root.removeNode()
