import time

from panda3d.core import (
    Vec3,
    Quat
)

from utils.math_utils import (
    mediapipe_to_panda,
    normalized_vector,
    orientation_from_direction,
    interpolate_quaternion,
    interpolate_vector,
    smoothing_factor,
    joint_angle,
    create_body_basis,
    to_body_coordinates
)


# ==================================================
# LANDMARK CONFIGURATION
# ==================================================

ARM_INDICES = {

    "left": (11, 13, 15),

    "right": (12, 14, 16)

}


# ==================================================
# REAL-TIME ROBOT MOTION CONTROLLER
# ==================================================

class RobotMotionController:

    def __init__(self, robot):

        self.robot = robot
        self.render = robot.render

        self.enabled = False

        self.visibility_threshold = 0.45

        self.tracking_timeout = 0.5

        self.occlusion_grace = 0.25

        self.response_speed = 24.0

        self.direction_speed = 22.0

        self.return_speed = 6.0

        self.elapsed_time = 0.0

        self.last_sequence = -1

        self.body_basis = None

        self.guard_pose = {}

        self.status = "KEYBOARD MODE"

        self.arm_angles = {
            "left": None,
            "right": None
        }

        self.arm_tracking = {
            "left": False,
            "right": False
        }

        self.arm_data = {

            "left": self.create_arm_data(),

            "right": self.create_arm_data()

        }

        self.capture_guard_pose()

    # ==============================================
    # CREATE ARM TRACKING STATE
    # ==============================================

    def create_arm_data(self):

        return {

            "upper_target": None,

            "forearm_target": None,

            "upper_smoothed": None,

            "forearm_smoothed": None,

            "plane_normal": Vec3(1, 0, 0),

            "last_seen": 0.0

        }

    # ==============================================
    # STORE DEFAULT CHARACTER POSE
    # ==============================================

    def capture_guard_pose(self):

        self.robot.set_default_pose()

        names = [

            "upper_body",
            "head",

            "left_shoulder",
            "left_elbow",
            "left_wrist",

            "right_shoulder",
            "right_elbow",
            "right_wrist"

        ]

        for name in names:

            joint = self.robot.get_joint(name)

            self.guard_pose[name] = Quat(
                joint.getQuat()
            )

    # ==============================================
    # ENABLE / DISABLE MOTION CONTROL
    # ==============================================

    def set_enabled(self, enabled):

        self.enabled = enabled

        self.last_sequence = -1

        self.body_basis = None

        self.arm_data = {

            "left": self.create_arm_data(),

            "right": self.create_arm_data()

        }

        self.arm_tracking = {
            "left": False,
            "right": False
        }

        self.arm_angles = {
            "left": None,
            "right": None
        }

        self.status = (

            "WAITING FOR PLAYER"

            if enabled

            else "KEYBOARD MODE"

        )

    # ==============================================
    # LANDMARK VALIDATION
    # ==============================================

    def valid_landmarks(self, landmarks, indices):

        if len(landmarks) < 33:

            return False

        return all(

            landmarks[index][3]
            >= self.visibility_threshold

            for index in indices

        )

    # ==============================================
    # CALCULATE BODY COORDINATE SYSTEM
    # ==============================================

    def update_body_basis(self, landmarks):

        if not self.valid_landmarks(
            landmarks,
            (11, 12, 23, 24)
        ):

            return

        left_shoulder = mediapipe_to_panda(
            landmarks[11]
        )

        right_shoulder = mediapipe_to_panda(
            landmarks[12]
        )

        left_hip = mediapipe_to_panda(
            landmarks[23]
        )

        right_hip = mediapipe_to_panda(
            landmarks[24]
        )

        basis = create_body_basis(

            left_shoulder,

            right_shoulder,

            left_hip,

            right_hip

        )

        if basis is not None:

            self.body_basis = basis

    # ==============================================
    # PROCESS NEW HUMAN ARM LANDMARKS
    # ==============================================

    def update_arm_targets(
        self,
        landmarks,
        side,
        timestamp
    ):

        indices = ARM_INDICES[side]

        if not self.valid_landmarks(
            landmarks,
            indices
        ):

            return False

        shoulder = mediapipe_to_panda(
            landmarks[indices[0]]
        )

        elbow = mediapipe_to_panda(
            landmarks[indices[1]]
        )

        wrist = mediapipe_to_panda(
            landmarks[indices[2]]
        )

        upper_arm = normalized_vector(
            elbow - shoulder
        )

        forearm = normalized_vector(
            wrist - elbow
        )

        if upper_arm is None or forearm is None:

            return False

        # Calculate anatomical elbow angle.
        self.arm_angles[side] = joint_angle(
            shoulder,
            elbow,
            wrist
        )

        # Transfer body-relative movement.
        if self.body_basis is not None:

            upper_arm = to_body_coordinates(
                upper_arm,
                self.body_basis
            )

            forearm = to_body_coordinates(
                forearm,
                self.body_basis
            )

        upper_arm = normalized_vector(upper_arm)

        forearm = normalized_vector(forearm)

        if upper_arm is None or forearm is None:

            return False

        data = self.arm_data[side]

        data["upper_target"] = upper_arm

        data["forearm_target"] = forearm

        data["last_seen"] = timestamp

        # Calculate the elbow bending plane.
        plane = upper_arm.cross(forearm)

        # Straight arms have an almost undefined
        # bending plane. Retain previous orientation.
        if plane.lengthSquared() > 0.015:

            plane = normalized_vector(plane)

            if plane is not None:

                previous = data["plane_normal"]

                # Prevent sudden 180-degree flips.
                if previous.dot(plane) < 0:

                    plane = -plane

                blended = interpolate_vector(
                    previous,
                    plane,
                    0.35
                )

                normal = normalized_vector(blended)

                if normal is not None:

                    data["plane_normal"] = normal

        return True

    # ==============================================
    # PROCESS A NEW POSE SNAPSHOT
    # ==============================================

    def process_snapshot(self, snapshot):

        if snapshot.sequence == self.last_sequence:

            return

        self.last_sequence = snapshot.sequence

        landmarks = snapshot.world_landmarks

        if len(landmarks) < 33:

            return

        self.update_body_basis(landmarks)

        for side in ("left", "right"):

            self.update_arm_targets(
                landmarks,
                side,
                snapshot.timestamp
            )

    # ==============================================
    # LOCAL JOINT INTERPOLATION
    # ==============================================

    def rotate_joint(
        self,
        name,
        target_rotation,
        dt,
        speed=None
    ):

        if speed is None:

            speed = self.response_speed

        joint = self.robot.get_joint(name)

        factor = smoothing_factor(
            speed,
            dt
        )

        result = interpolate_quaternion(

            joint.getQuat(),

            target_rotation,

            factor

        )

        joint.setQuat(result)

    # ==============================================
    # AIM A JOINT USING A COMPLETE ORIENTATION
    # ==============================================

    def aim_joint(
        self,
        name,
        direction,
        plane,
        dt
    ):

        joint = self.robot.get_joint(name)

        parent = joint.getParent()

        # Convert directions from robot-root space
        # into the joint parent's local space.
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

        self.rotate_joint(

            name,

            target_rotation,

            dt

        )

    # ==============================================
    # SMOOTH THE ARM SEGMENT DIRECTIONS
    # ==============================================

    def smooth_direction(self, current, target, dt):

        if target is None:

            return current

        if current is None:

            return Vec3(target)

        factor = smoothing_factor(
            self.direction_speed,
            dt
        )

        result = interpolate_vector(
            current,
            target,
            factor
        )

        normalized = normalized_vector(result)

        if normalized is None:

            return Vec3(target)

        return normalized

    # ==============================================
    # ANIMATE ONE ARM
    # ==============================================

    def animate_arm(self, side, now, dt):

        data = self.arm_data[side]

        age = now - data["last_seen"]

        if (

            data["upper_target"] is None

            or data["forearm_target"] is None

            or age > self.occlusion_grace

        ):

            self.restore_arm(side, dt)

            return False

        data["upper_smoothed"] = self.smooth_direction(

            data["upper_smoothed"],

            data["upper_target"],

            dt

        )

        data["forearm_smoothed"] = self.smooth_direction(

            data["forearm_smoothed"],

            data["forearm_target"],

            dt

        )

        upper_arm = data["upper_smoothed"]

        forearm = data["forearm_smoothed"]

        plane = data["plane_normal"]

        # Shoulder controls the upper arm.
        self.aim_joint(

            f"{side}_shoulder",

            upper_arm,

            plane,

            dt

        )

        # Elbow controls the forearm.
        self.aim_joint(

            f"{side}_elbow",

            forearm,

            plane,

            dt

        )

        # Wrist follows the forearm orientation.
        self.rotate_joint(

            f"{side}_wrist",

            Quat(),

            dt

        )

        self.arm_tracking[side] = True

        return True

    # ==============================================
    # RETURN ONE ARM TO DEFAULT POSE
    # ==============================================

    def restore_arm(self, side, dt):

        names = [

            f"{side}_shoulder",

            f"{side}_elbow",

            f"{side}_wrist"

        ]

        for name in names:

            self.rotate_joint(

                name,

                self.guard_pose[name],

                dt,

                self.return_speed

            )

        self.arm_tracking[side] = False

        self.arm_angles[side] = None

        self.arm_data[side]["upper_smoothed"] = None

        self.arm_data[side]["forearm_smoothed"] = None

    # ==============================================
    # RESTORE CHARACTER GUARD
    # ==============================================

    def restore_guard(self, dt):

        self.restore_arm("left", dt)

        self.restore_arm("right", dt)

        for name in ("upper_body", "head"):

            self.rotate_joint(

                name,

                self.guard_pose[name],

                dt,

                self.return_speed

            )

    # ==============================================
    # MAIN CONTROLLER UPDATE
    # ==============================================

    def update(self, snapshot, dt):

        if not self.enabled:

            return

        self.elapsed_time += dt

        self.robot.update_energy(
            self.elapsed_time
        )

        now = time.perf_counter()

        age = now - snapshot.timestamp

        tracking_valid = (

            snapshot.tracking

            and age <= self.tracking_timeout

            and len(snapshot.world_landmarks) >= 33

        )

        if not tracking_valid:

            self.restore_guard(dt)

            self.status = (

                "TRACKING LOST"

                if snapshot.tracking

                else snapshot.status

            )

            return

        # Read landmarks only when a new frame arrives.
        self.process_snapshot(snapshot)

        # Keep torso stable during arm tracking.
        for name in ("upper_body", "head"):

            self.rotate_joint(

                name,

                self.guard_pose[name],

                dt

            )

        left_valid = self.animate_arm(

            "left",

            now,

            dt

        )

        right_valid = self.animate_arm(

            "right",

            now,

            dt

        )

        if left_valid and right_valid:

            self.status = "FULL ARM TRACKING"

        elif left_valid or right_valid:

            self.status = "PARTIAL ARM TRACKING"

        else:

            self.status = "ARMS NOT VISIBLE"

    # ==============================================
    # DISPLAY ELBOW ANGLES
    # ==============================================

    def get_angle_text(self):

        left = self.arm_angles["left"]

        right = self.arm_angles["right"]

        left_text = (

            f"{left:.0f}"

            if left is not None

            else "--"

        )

        right_text = (

            f"{right:.0f}"

            if right is not None

            else "--"

        )

        return (

            f"L: {left_text} deg"

            f" | R: {right_text} deg"

        )
