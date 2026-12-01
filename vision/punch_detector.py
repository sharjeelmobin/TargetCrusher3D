import time

from panda3d.core import Vec3

from utils.math_utils import (
    mediapipe_to_panda,
    normalized_vector,
    create_body_basis,
    to_body_coordinates,
    joint_angle
)


class PunchDetector:

    def __init__(self):

        self.visibility_threshold = 0.40

        self.minimum_velocity = 0.45

        self.minimum_forward_velocity = 0.18

        self.minimum_extension = 0.70

        self.minimum_angle = 105.0

        self.cooldown = 0.32

        self.last_sequence = -1

        self.arms = {
            "left": self.create_arm_state(),
            "right": self.create_arm_state()
        }

        self.indices = {
            "left": (11, 13, 15),
            "right": (12, 14, 16)
        }

    # ==============================================
    # INDIVIDUAL ARM STATE
    # ==============================================

    def create_arm_state(self):

        return {
            "previous_position": None,
            "previous_time": None,
            "velocity": 0.0,
            "forward_velocity": 0.0,
            "angle": 0.0,
            "extension": 0.0,
            "armed": False,
            "last_punch": -100.0
        }

    def reset(self):

        self.last_sequence = -1

        self.arms = {
            "left": self.create_arm_state(),
            "right": self.create_arm_state()
        }

    # ==============================================
    # LANDMARK VALIDATION
    # ==============================================

    def valid_landmarks(self, landmarks, indices):

        if len(landmarks) < 33:
            return False

        return all(
            landmarks[i][3]
            >= self.visibility_threshold
            for i in indices
        )

    # ==============================================
    # CREATE BODY-RELATIVE AXES
    # ==============================================

    def get_body_basis(self, landmarks):

        if not self.valid_landmarks(
            landmarks,
            (11, 12, 23, 24)
        ):
            return None

        return create_body_basis(
            mediapipe_to_panda(landmarks[11]),
            mediapipe_to_panda(landmarks[12]),
            mediapipe_to_panda(landmarks[23]),
            mediapipe_to_panda(landmarks[24])
        )

    # ==============================================
    # PROCESS ONE ARM
    # ==============================================

    def process_arm(
        self,
        side,
        landmarks,
        basis,
        timestamp
    ):

        state = self.arms[side]

        indices = self.indices[side]

        if not self.valid_landmarks(
            landmarks,
            indices
        ):

            self.arms[side] = self.create_arm_state()

            return None

        shoulder = mediapipe_to_panda(
            landmarks[indices[0]]
        )

        elbow = mediapipe_to_panda(
            landmarks[indices[1]]
        )

        wrist = mediapipe_to_panda(
            landmarks[indices[2]]
        )

        upper_length = (
            elbow - shoulder
        ).length()

        forearm_length = (
            wrist - elbow
        ).length()

        arm_length = upper_length + forearm_length

        if arm_length < 0.001:
            return None

        # Shoulder-relative wrist position.
        relative_position = to_body_coordinates(
            wrist - shoulder,
            basis
        )

        angle = joint_angle(
            shoulder,
            elbow,
            wrist
        )

        if angle is None:
            return None

        extension = (
            relative_position.length()
            / arm_length
        )

        state["angle"] = angle
        state["extension"] = extension

        previous = state["previous_position"]
        previous_time = state["previous_time"]

        state["previous_position"] = Vec3(
            relative_position
        )

        state["previous_time"] = timestamp

        # The player must first bend their arm.
        # This prevents repeated punches while
        # holding the arm fully extended.
        if angle < 115 and extension < 0.82:

            state["armed"] = True

        if previous is None or previous_time is None:
            return None

        dt = timestamp - previous_time

        if dt <= 0 or dt > 0.30:

            state["velocity"] = 0.0
            state["forward_velocity"] = 0.0

            return None

        movement = (
            relative_position - previous
        ) / dt

        velocity = movement.length()

        # The robot's forward direction is -Y.
        forward_velocity = -movement.y

        state["velocity"] = velocity

        state["forward_velocity"] = forward_velocity

        cooldown_finished = (
            timestamp - state["last_punch"]
            >= self.cooldown
        )

        valid_punch = (

            state["armed"]

            and cooldown_finished

            and angle >= self.minimum_angle

            and extension >= self.minimum_extension

            and velocity >= self.minimum_velocity

            and forward_velocity
                >= self.minimum_forward_velocity

            and relative_position.y < -0.05

        )

        if not valid_punch:

            return None

        direction = normalized_vector(
            relative_position
        )

        if direction is None:

            return None

        state["last_punch"] = timestamp

        state["armed"] = False

        return {

            "side": side,

            "direction": Vec3(direction),

            "velocity": velocity,

            "angle": angle,

            "extension": extension,

            "timestamp": timestamp

        }

    # ==============================================
    # PROCESS LATEST POSE FRAME
    # ==============================================

    def update(self, snapshot):

        if snapshot.sequence == self.last_sequence:

            return []

        self.last_sequence = snapshot.sequence

        if (
            not snapshot.tracking
            or time.perf_counter() - snapshot.timestamp > 0.5
        ):

            self.reset()

            self.last_sequence = snapshot.sequence

            return []

        landmarks = snapshot.world_landmarks

        basis = self.get_body_basis(landmarks)

        if basis is None:

            self.reset()

            self.last_sequence = snapshot.sequence

            return []

        events = []

        for side in ("left", "right"):

            punch = self.process_arm(
                side,
                landmarks,
                basis,
                snapshot.timestamp
            )

            if punch is not None:

                events.append(punch)

        return events

    # ==============================================
    # DEBUGGING INFORMATION
    # ==============================================

    def get_debug_text(self):

        left = self.arms["left"]

        right = self.arms["right"]

        return (
            f"L: {left['velocity']:.1f} m/s"
            f" | R: {right['velocity']:.1f} m/s"
        )
