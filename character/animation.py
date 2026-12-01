import math


# ==================================================
# MATHEMATICAL ANIMATION HELPERS
# ==================================================

def clamp(value, minimum, maximum):

    return max(
        minimum,
        min(maximum, value)
    )


def lerp(start, end, factor):

    return start + (
        end - start
    ) * factor


def smoothstep(value):

    value = clamp(value, 0.0, 1.0)

    return (
        value
        * value
        * (3.0 - 2.0 * value)
    )


def blend_pose(start, end, factor):

    return tuple(

        lerp(a, b, factor)

        for a, b in zip(start, end)

    )


# ==================================================
# CHARACTER ANIMATION CONTROLLER
# ==================================================

class RobotAnimator:

    def __init__(self, robot):

        self.robot = robot

        self.state = "idle"

        self.elapsed_time = 0.0

        self.state_time = 0.0

        self.animation_speed = 1.0

        self.enabled = True

        self.punch_duration = 0.48

        self.hit_duration = 0.35

        self.victory_duration = 2.5

        self.hands_raised = False

        self.current_pose = {}

        self.initialize_pose()


    # ==============================================
    # INITIAL POSE
    # ==============================================

    def initialize_pose(self):

        names = [

            "upper_body",

            "head",

            "left_shoulder",

            "right_shoulder",

            "left_elbow",

            "right_elbow",

            "left_wrist",

            "right_wrist"

        ]

        for name in names:

            joint = self.robot.get_joint(name)

            hpr = joint.getHpr()

            self.current_pose[name] = (

                hpr.x,

                hpr.y,

                hpr.z

            )


    # ==============================================
    # IDLE FIGHTING POSE
    # ==============================================

    def idle_pose(self):

        breathing = math.sin(

            self.elapsed_time * 2.2

        )

        sway = math.sin(

            self.elapsed_time * 1.3

        )

        return {

            "upper_body": (

                sway * 1.5,

                breathing * 1.2,

                0

            ),

            "head": (

                -sway * 1.0,

                breathing * -0.5,

                0

            ),

            "left_shoulder": (

                0,

                -28 + breathing * 1.5,

                -12

            ),

            "right_shoulder": (

                0,

                -28 - breathing * 1.5,

                12

            ),

            "left_elbow": (

                0,

                -92,

                0

            ),

            "right_elbow": (

                0,

                -92,

                0

            ),

            "left_wrist": (0, 0, 0),

            "right_wrist": (0, 0, 0)

        }


    # ==============================================
    # PUNCH ANIMATION TRIGGERS
    # ==============================================

    def punch_left(self):

        return self.start_punch(
            "left_punch"
        )


    def punch_right(self):

        return self.start_punch(
            "right_punch"
        )


    def punch_double(self):

        return self.start_punch(
            "double_punch"
        )


    def start_punch(self, state):

        if not self.enabled:

            return False

        if self.state != "idle":

            return False

        self.state = state

        self.state_time = 0.0

        self.hands_raised = False

        return True


    # ==============================================
    # ADDITIONAL ANIMATIONS
    # ==============================================

    def toggle_hands_raised(self):

        if self.state not in (
            "idle",
            "hands_raised"
        ):

            return

        self.hands_raised = (
            not self.hands_raised
        )

        self.state = (

            "hands_raised"

            if self.hands_raised

            else "idle"

        )

        self.state_time = 0.0


    def play_hit_reaction(self):

        self.state = "hit_reaction"

        self.state_time = 0.0

        self.hands_raised = False


    def play_victory(self):

        self.state = "victory"

        self.state_time = 0.0

        self.hands_raised = False


    def reset(self):

        self.state = "idle"

        self.state_time = 0.0

        self.hands_raised = False

        self.robot.root.setHpr(
            0, 0, 0
        )


    def toggle_animation(self):

        self.enabled = (
            not self.enabled
        )

        return self.enabled


    # ==============================================
    # PUNCH TIMING
    # ==============================================

    def punch_strength(self):

        progress = clamp(

            self.state_time
            / self.punch_duration,

            0.0,

            1.0

        )

        # Fast forward strike.
        if progress <= 0.38:

            return smoothstep(

                progress / 0.38

            )

        # Small hold at full extension.
        if progress <= 0.48:

            return 1.0

        # Return to guarding position.
        return 1.0 - smoothstep(

            (progress - 0.48) / 0.52

        )


    # ==============================================
    # PUNCH POSE CALCULATION
    # ==============================================

    def apply_punch_pose(self, pose):

        strength = self.punch_strength()

        left_active = self.state in (

            "left_punch",

            "double_punch"

        )

        right_active = self.state in (

            "right_punch",

            "double_punch"

        )

        if left_active:

            pose["left_shoulder"] = blend_pose(

                pose["left_shoulder"],

                (0, -85, -3),

                strength

            )

            pose["left_elbow"] = blend_pose(

                pose["left_elbow"],

                (0, -8, 0),

                strength

            )

        if right_active:

            pose["right_shoulder"] = blend_pose(

                pose["right_shoulder"],

                (0, -85, 3),

                strength

            )

            pose["right_elbow"] = blend_pose(

                pose["right_elbow"],

                (0, -8, 0),

                strength

            )

        # Torso rotates with the active arm.
        torso_rotation = 0.0

        if self.state == "left_punch":

            torso_rotation = -16 * strength

        elif self.state == "right_punch":

            torso_rotation = 16 * strength

        pose["upper_body"] = (

            torso_rotation,

            -3 * strength,

            0

        )

        pose["head"] = (

            -torso_rotation * 0.45,

            0,

            0

        )

        return pose


    # ==============================================
    # HANDS RAISED POSE
    # ==============================================

    def raised_pose(self, pose):

        pose["left_shoulder"] = (

            0,

            -155,

            -18

        )

        pose["right_shoulder"] = (

            0,

            -155,

            18

        )

        pose["left_elbow"] = (

            0,

            -15,

            0

        )

        pose["right_elbow"] = (

            0,

            -15,

            0

        )

        return pose


    # ==============================================
    # VICTORY ANIMATION
    # ==============================================

    def victory_pose(self, pose):

        pose = self.raised_pose(pose)

        wave = math.sin(

            self.state_time * 8.0

        )

        pose["left_shoulder"] = (

            0,

            -150 + wave * 10,

            -25

        )

        pose["right_shoulder"] = (

            0,

            -150 - wave * 10,

            25

        )

        pose["upper_body"] = (

            wave * 7,

            0,

            0

        )

        pose["head"] = (

            0,

            -8,

            0

        )

        return pose


    # ==============================================
    # HIT REACTION ANIMATION
    # ==============================================

    def hit_pose(self, pose):

        progress = clamp(

            self.state_time
            / self.hit_duration,

            0,

            1

        )

        strength = math.sin(

            progress * math.pi

        )

        pose["upper_body"] = (

            0,

            18 * strength,

            7 * strength

        )

        pose["head"] = (

            8 * strength,

            12 * strength,

            0

        )

        return pose


    # ==============================================
    # STATE MANAGEMENT
    # ==============================================

    def update_state(self):

        if self.state in (

            "left_punch",

            "right_punch",

            "double_punch"

        ):

            if self.state_time >= self.punch_duration:

                self.state = "idle"

                self.state_time = 0.0

        elif self.state == "hit_reaction":

            if self.state_time >= self.hit_duration:

                self.state = "idle"

                self.state_time = 0.0

        elif self.state == "victory":

            if self.state_time >= self.victory_duration:

                self.state = "idle"

                self.state_time = 0.0


    # ==============================================
    # SMOOTH JOINT INTERPOLATION
    # ==============================================

    def apply_pose(self, pose, dt):

        response_speed = 14.0

        if self.state in (

            "left_punch",

            "right_punch",

            "double_punch"

        ):

            response_speed = 32.0

        factor = (

            1.0

            - math.exp(
                -response_speed * dt
            )

        )

        for name, target in pose.items():

            current = self.current_pose[name]

            result = blend_pose(

                current,

                target,

                factor

            )

            self.current_pose[name] = result

            joint = self.robot.get_joint(name)

            joint.setHpr(*result)


    # ==============================================
    # CURRENT ANIMATION STATUS
    # ==============================================

    def get_status(self):

        names = {

            "idle": "IDLE / GUARD",

            "left_punch": "LEFT PUNCH",

            "right_punch": "RIGHT PUNCH",

            "double_punch": "DOUBLE PUNCH",

            "hands_raised": "HANDS RAISED",

            "hit_reaction": "HIT REACTION",

            "victory": "VICTORY"

        }

        if not self.enabled:

            return "ANIMATION PAUSED"

        return names.get(
            self.state,
            self.state.upper()
        )


    # ==============================================
    # MAIN ANIMATION UPDATE
    # ==============================================

    def update(self, dt):

        if not self.enabled:

            return

        dt *= self.animation_speed

        self.elapsed_time += dt

        self.state_time += dt

        self.update_state()

        pose = self.idle_pose()

        if self.state in (

            "left_punch",

            "right_punch",

            "double_punch"

        ):

            pose = self.apply_punch_pose(pose)

        elif self.state == "hands_raised":

            pose = self.raised_pose(pose)

        elif self.state == "victory":

            pose = self.victory_pose(pose)

        elif self.state == "hit_reaction":

            pose = self.hit_pose(pose)

        self.apply_pose(pose, dt)

        self.robot.update_energy(
            self.elapsed_time
        )
