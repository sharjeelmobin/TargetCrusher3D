import cv2
import time
import math
import numpy as np
import mediapipe as mp

from pathlib import Path
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "models"
    / "pose_landmarker_lite.task"
)

if not MODEL_PATH.is_file():
    raise FileNotFoundError(
        f"Pose model not found: {MODEL_PATH}"
    )


# --------------------------------------------------
# BODY LANDMARK CONNECTIONS
# --------------------------------------------------

POSE_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 7),
    (0, 4), (4, 5), (5, 6), (6, 8),
    (9, 10),

    (11, 12),

    (11, 13), (13, 15),
    (12, 14), (14, 16),

    (15, 17), (15, 19),
    (15, 21), (17, 19),

    (16, 18), (16, 20),
    (16, 22), (18, 20),

    (11, 23), (12, 24),
    (23, 24),

    (23, 25), (25, 27),
    (24, 26), (26, 28),

    (27, 29), (29, 31),
    (28, 30), (30, 32),

    (27, 31), (28, 32)
]

ARM_LANDMARKS = [11, 12, 13, 14, 15, 16]


# --------------------------------------------------
# MATHEMATICAL ANGLE CALCULATION
# --------------------------------------------------

def calculate_angle(a, b, c):

    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float)
    c = np.array(c, dtype=float)

    vector_ba = a - b
    vector_bc = c - b

    magnitude = (
        np.linalg.norm(vector_ba)
        * np.linalg.norm(vector_bc)
    )

    if magnitude < 1e-8:
        return None

    cosine_angle = (
        np.dot(vector_ba, vector_bc) / magnitude
    )

    cosine_angle = np.clip(
        cosine_angle,
        -1.0,
        1.0
    )

    angle = math.degrees(
        math.acos(cosine_angle)
    )

    return angle


def landmark_position(landmark):

    return [
        landmark.x,
        landmark.y,
        landmark.z
    ]


def get_elbow_angle(landmarks, indices):

    if not all(
        landmarks[i].visibility >= 0.5
        for i in indices
    ):
        return None

    return calculate_angle(
        landmark_position(landmarks[indices[0]]),
        landmark_position(landmarks[indices[1]]),
        landmark_position(landmarks[indices[2]])
    )


# --------------------------------------------------
# DRAW HUMAN SKELETON
# --------------------------------------------------

def draw_skeleton(frame, landmarks):

    height, width = frame.shape[:2]

    def get_point(index):

        landmark = landmarks[index]

        return (
            int(landmark.x * width),
            int(landmark.y * height)
        )

    # Draw connections.
    for start, end in POSE_CONNECTIONS:

        if (
            landmarks[start].visibility < 0.5
            or landmarks[end].visibility < 0.5
        ):
            continue

        cv2.line(
            frame,
            get_point(start),
            get_point(end),
            (0, 255, 150),
            2,
            cv2.LINE_AA
        )

    # Draw individual landmarks.
    for index, landmark in enumerate(landmarks):

        if landmark.visibility < 0.5:
            continue

        point = get_point(index)

        if index in ARM_LANDMARKS:

            color = (255, 255, 0)
            radius = 6

        else:

            color = (255, 255, 255)
            radius = 3

        cv2.circle(
            frame,
            point,
            radius,
            color,
            -1,
            cv2.LINE_AA
        )


def draw_arm_labels(frame, landmarks):

    height, width = frame.shape[:2]

    for index in ARM_LANDMARKS:

        landmark = landmarks[index]

        if landmark.visibility < 0.5:
            continue

        # Convert original coordinates to mirrored view.
        x = width - 1 - int(landmark.x * width)
        y = int(landmark.y * height)

        cv2.putText(
            frame,
            str(index),
            (x + 8, y - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 0),
            1,
            cv2.LINE_AA
        )


# --------------------------------------------------
# MEDIAPIPE CONFIGURATION
# --------------------------------------------------

options = vision.PoseLandmarkerOptions(

    base_options=python.BaseOptions(
        model_asset_path=str(MODEL_PATH),
        delegate=python.BaseOptions.Delegate.CPU
    ),

    running_mode=vision.RunningMode.VIDEO,

    num_poses=1,

    min_pose_detection_confidence=0.5,
    min_pose_presence_confidence=0.5,
    min_tracking_confidence=0.5

)


# --------------------------------------------------
# WEBCAM CONFIGURATION
# --------------------------------------------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():

    camera.release()
    camera = cv2.VideoCapture(0)

if not camera.isOpened():

    raise RuntimeError("Unable to open webcam.")


camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camera.set(cv2.CAP_PROP_FPS, 30)


# --------------------------------------------------
# PERFORMANCE VARIABLES
# --------------------------------------------------

start_time = time.perf_counter()
previous_time = start_time

last_timestamp = -1
fps = 0.0


print("=" * 55)
print("TARGET CRUSHER 3D - HUMAN POSE DETECTION")
print("=" * 55)
print("Processing Mode: CPU")
print("Model: Pose Landmarker Lite")
print("Press Q or ESC to exit.")


# --------------------------------------------------
# MAIN PROCESSING LOOP
# --------------------------------------------------

try:

    with vision.PoseLandmarker.create_from_options(
        options
    ) as detector:

        while True:

            success, frame = camera.read()

            if not success:
                print("Unable to read camera frame.")
                break

            height, width = frame.shape[:2]

            # Convert OpenCV BGR image to RGB.
            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            # Create MediaPipe image.
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            # Generate increasing timestamp.
            timestamp = max(
                last_timestamp + 1,
                int(
                    (time.perf_counter() - start_time)
                    * 1000
                )
            )

            last_timestamp = timestamp

            # Perform pose detection.
            result = detector.detect_for_video(
                mp_image,
                timestamp
            )

            tracking_active = bool(
                result.pose_landmarks
            )

            left_angle = None
            right_angle = None

            # Draw the detected skeleton.
            if tracking_active:

                landmarks = result.pose_landmarks[0]

                draw_skeleton(frame, landmarks)

                if result.pose_world_landmarks:

                    world_landmarks = (
                        result.pose_world_landmarks[0]
                    )

                    left_angle = get_elbow_angle(
                        world_landmarks,
                        (11, 13, 15)
                    )

                    right_angle = get_elbow_angle(
                        world_landmarks,
                        (12, 14, 16)
                    )

            # Mirror video for natural interaction.
            frame = cv2.flip(frame, 1)

            if tracking_active:
                draw_arm_labels(frame, landmarks)

            # Calculate processing FPS.
            current_time = time.perf_counter()

            delta_time = current_time - previous_time

            previous_time = current_time

            if delta_time > 0:

                fps = (
                    fps * 0.9
                    + (1 / delta_time) * 0.1
                )

            # Tracking status.
            status = (
                "TRACKING ACTIVE"
                if tracking_active
                else "PLAYER NOT DETECTED"
            )

            status_color = (
                (0, 255, 100)
                if tracking_active
                else (0, 100, 255)
            )

            # Header.
            cv2.rectangle(
                frame,
                (0, 0),
                (width, 85),
                (15, 20, 30),
                -1
            )

            cv2.putText(
                frame,
                "TARGET CRUSHER 3D - POSE TEST",
                (12, 24),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 220, 0),
                2
            )

            cv2.putText(
                frame,
                status,
                (12, 49),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                status_color,
                1
            )

            cv2.putText(
                frame,
                f"FPS: {fps:.1f} | CPU MODE | LITE MODEL",
                (12, 72),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (220, 220, 220),
                1
            )

            # Prepare angle labels.
            left_text = (
                f"{left_angle:.1f} deg"
                if left_angle is not None
                else "N/A"
            )

            right_text = (
                f"{right_angle:.1f} deg"
                if right_angle is not None
                else "N/A"
            )

            # Bottom information panel.
            cv2.rectangle(
                frame,
                (0, height - 65),
                (width, height),
                (15, 20, 30),
                -1
            )

            cv2.putText(
                frame,
                f"Left Elbow: {left_text}",
                (15, height - 39),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 0),
                1
            )

            cv2.putText(
                frame,
                f"Right Elbow: {right_text}",
                (width // 2, height - 39),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 165, 255),
                1
            )

            cv2.putText(
                frame,
                "Press Q or ESC to exit",
                (15, height - 13),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (220, 220, 220),
                1
            )

            # Display final result.
            cv2.imshow(
                "Target Crusher 3D - Pose Detection",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key in (ord("q"), 27):
                break

finally:

    camera.release()

    cv2.destroyAllWindows()

    print("Pose detection stopped successfully.")
