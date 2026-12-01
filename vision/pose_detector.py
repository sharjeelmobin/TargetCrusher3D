import time
import threading

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from core.settings import POSE_TARGET_FPS

from vision.webcam import WebcamController

from core.paths import resource_path


# ==================================================
# MODEL CONFIGURATION
# ==================================================

MODEL_PATH = resource_path(
    "assets",
    "models",
    "pose_landmarker_lite.task"
)

PREVIEW_WIDTH = 320
PREVIEW_HEIGHT = 240

VISIBILITY_THRESHOLD = 0.55


# ==================================================
# BODY CONNECTIONS
# ==================================================

POSE_CONNECTIONS = [

    (11, 12),

    (11, 13),
    (13, 15),

    (12, 14),
    (14, 16),

    (11, 23),
    (12, 24),

    (23, 24),

    (15, 17),
    (15, 19),
    (15, 21),

    (16, 18),
    (16, 20),
    (16, 22),

    (23, 25),
    (25, 27),

    (24, 26),
    (26, 28)

]

ARM_LANDMARKS = [
    11, 12, 13, 14, 15, 16
]


# ==================================================
# SHARED POSE DATA
# ==================================================

@dataclass(frozen=True)
class PoseSnapshot:

    sequence: int = 0

    timestamp: float = 0.0

    landmarks: tuple = ()

    world_landmarks: tuple = ()

    preview: bytes = b""

    tracking: bool = False

    fps: float = 0.0

    status: str = "CAMERA OFFLINE"


# ==================================================
# BACKGROUND POSE DETECTOR
# ==================================================

class PoseDetector:

    def __init__(self):

        self.webcam = WebcamController()

        self.target_fps = POSE_TARGET_FPS

        self.stop_event = threading.Event()

        self.lock = threading.Lock()

        self.thread = None

        self.snapshot = PoseSnapshot()

        self.sequence = 0

        self.running = False

    # ==============================================
    # START BACKGROUND PROCESSING
    # ==============================================

    def start(self):

        if (
            self.thread is not None
            and self.thread.is_alive()
        ):

            return False

        self.stop_event.clear()

        self.running = True

        self.publish(
            status="STARTING CAMERA"
        )

        self.thread = threading.Thread(

            target=self.worker,

            name="pose_detection_worker",

            daemon=True

        )

        self.thread.start()

        return True

    # ==============================================
    # STOP BACKGROUND PROCESSING
    # ==============================================

    def stop(self):

        self.stop_event.set()

        self.running = False

        if (
            self.thread is not None
            and self.thread.is_alive()
        ):

            self.thread.join(timeout=2.0)

    # ==============================================
    # ACCESS LATEST POSE DATA
    # ==============================================

    def get_snapshot(self):

        with self.lock:

            return self.snapshot

    # ==============================================
    # PUBLISH THREAD-SAFE DATA
    # ==============================================

    def publish(

        self,

        landmarks=(),

        world_landmarks=(),

        preview=b"",

        tracking=False,

        fps=0.0,

        status="CAMERA OFFLINE",

        timestamp=None

    ):

        self.sequence += 1

        if timestamp is None:

            timestamp = time.perf_counter()

        snapshot = PoseSnapshot(

            sequence=self.sequence,

            timestamp=timestamp,

            landmarks=landmarks,

            world_landmarks=world_landmarks,

            preview=preview,

            tracking=tracking,

            fps=fps,

            status=status

        )

        with self.lock:

            self.snapshot = snapshot

    # ==============================================
    # CREATE MEDIAPIPE DETECTOR
    # ==============================================

    def create_detector(self):

        if not MODEL_PATH.is_file():

            raise FileNotFoundError(
                f"Pose model missing: {MODEL_PATH}"
            )

        options = vision.PoseLandmarkerOptions(

            base_options=python.BaseOptions(

                model_asset_path=str(MODEL_PATH),

                delegate=(
                    python.BaseOptions.Delegate.CPU
                )

            ),

            running_mode=vision.RunningMode.VIDEO,

            num_poses=1,

            min_pose_detection_confidence=0.5,

            min_pose_presence_confidence=0.5,

            min_tracking_confidence=0.5

        )

        return vision.PoseLandmarker.create_from_options(
            options
        )

    # ==============================================
    # CONVERT LANDMARK OBJECTS
    # ==============================================

    @staticmethod
    def extract_landmarks(landmarks):

        return tuple(

            (

                float(point.x),

                float(point.y),

                float(point.z),

                float(point.visibility or 0.0)

            )

            for point in landmarks

        )

    # ==============================================
    # DRAW POSE SKELETON
    # ==============================================

    @staticmethod
    def draw_skeleton(frame, landmarks):

        height, width = frame.shape[:2]

        def get_point(index):

            point = landmarks[index]

            return (

                int(point[0] * width),

                int(point[1] * height)

            )

        for start, end in POSE_CONNECTIONS:

            if (

                landmarks[start][3]
                < VISIBILITY_THRESHOLD

                or

                landmarks[end][3]
                < VISIBILITY_THRESHOLD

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

        for index in ARM_LANDMARKS:

            if (

                landmarks[index][3]
                < VISIBILITY_THRESHOLD

            ):

                continue

            cv2.circle(

                frame,

                get_point(index),

                5,

                (255, 220, 0),

                -1,

                cv2.LINE_AA

            )

    # ==============================================
    # GENERATE SMALL WEBCAM PREVIEW
    # ==============================================

    def create_preview(
        self,
        frame,
        landmarks,
        tracking,
        fps
    ):

        preview = frame.copy()

        if tracking:

            self.draw_skeleton(
                preview,
                landmarks
            )

        # Mirror the preview for natural viewing.
        preview = cv2.flip(
            preview,
            1
        )

        preview = cv2.resize(

            preview,

            (
                PREVIEW_WIDTH,
                PREVIEW_HEIGHT
            ),

            interpolation=cv2.INTER_AREA

        )

        cv2.rectangle(

            preview,

            (0, 0),

            (PREVIEW_WIDTH, 25),

            (15, 20, 30),

            -1

        )

        status = (

            "TRACKING ACTIVE"

            if tracking

            else "PLAYER NOT FOUND"

        )

        color = (

            (0, 255, 150)

            if tracking

            else (0, 100, 255)

        )

        cv2.putText(

            preview,

            status,

            (8, 17),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.43,

            color,

            1,

            cv2.LINE_AA

        )

        cv2.rectangle(

            preview,

            (0, PREVIEW_HEIGHT - 22),

            (PREVIEW_WIDTH, PREVIEW_HEIGHT),

            (15, 20, 30),

            -1

        )

        cv2.putText(

            preview,

            f"POSE FPS: {fps:.1f} | CPU",

            (8, PREVIEW_HEIGHT - 7),

            cv2.FONT_HERSHEY_SIMPLEX,

            0.4,

            (220, 220, 220),

            1

        )

        # Convert BGR to RGB for Panda3D.
        preview = cv2.cvtColor(

            preview,

            cv2.COLOR_BGR2RGB

        )

        # Panda3D texture origin differs from OpenCV.
        preview = cv2.flip(
            preview,
            0
        )

        return np.ascontiguousarray(
            preview
        ).tobytes()

    # ==============================================
    # BACKGROUND PROCESSING LOOP
    # ==============================================

    def worker(self):

        last_timestamp_ms = -1

        previous_time = time.perf_counter()

        fps = 0.0

        frame_interval = (

            1.0 / max(
                self.target_fps,
                1
            )

        )

        failed_frames = 0

        error_message = None

        try:

            cv2.setNumThreads(1)

            self.webcam.open()

            self.publish(
                status="LOADING POSE MODEL"
            )

            with self.create_detector() as detector:

                print(
                    "[POSE] CPU detector initialized."
                )

                while not self.stop_event.is_set():

                    iteration_start = (
                        time.perf_counter()
                    )

                    frame = self.webcam.read()

                    if frame is None:

                        failed_frames += 1

                        self.publish(
                            status="CAMERA READ FAILED"
                        )

                        if failed_frames >= 30:

                            raise RuntimeError(
                                "Repeated webcam read failure."
                            )

                        self.stop_event.wait(0.03)

                        continue

                    failed_frames = 0

                    captured_at = (
                        time.perf_counter()
                    )

                    rgb_frame = cv2.cvtColor(

                        frame,

                        cv2.COLOR_BGR2RGB

                    )

                    mp_image = mp.Image(

                        image_format=mp.ImageFormat.SRGB,

                        data=rgb_frame

                    )

                    timestamp_ms = max(

                        last_timestamp_ms + 1,

                        int(captured_at * 1000)

                    )

                    last_timestamp_ms = timestamp_ms

                    result = detector.detect_for_video(

                        mp_image,

                        timestamp_ms

                    )

                    landmarks = ()

                    world_landmarks = ()

                    tracking = bool(

                        result.pose_landmarks

                        and result.pose_world_landmarks

                    )

                    if tracking:

                        landmarks = (
                            self.extract_landmarks(
                                result.pose_landmarks[0]
                            )
                        )

                        world_landmarks = (
                            self.extract_landmarks(
                                result.pose_world_landmarks[0]
                            )
                        )

                    now = time.perf_counter()

                    delta = now - previous_time

                    previous_time = now

                    if delta > 0:

                        instantaneous_fps = (
                            1.0 / delta
                        )

                        fps = (

                            instantaneous_fps

                            if fps == 0

                            else (
                                fps * 0.85
                                + instantaneous_fps * 0.15
                            )

                        )

                    preview = self.create_preview(

                        frame,

                        landmarks,

                        tracking,

                        fps

                    )

                    self.publish(

                        landmarks=landmarks,

                        world_landmarks=world_landmarks,

                        preview=preview,

                        tracking=tracking,

                        fps=fps,

                        status=(

                            "TRACKING ACTIVE"

                            if tracking

                            else "PLAYER NOT DETECTED"

                        ),

                        timestamp=captured_at

                    )

                    # Limit the processing workload.
                    duration = (

                        time.perf_counter()

                        - iteration_start

                    )

                    remaining = (

                        frame_interval

                        - duration

                    )

                    if remaining > 0:

                        self.stop_event.wait(
                            remaining
                        )

        except Exception as error:

            error_message = str(error)

            print(
                "[POSE ERROR]",
                error_message
            )

        finally:

            self.webcam.release()

            self.running = False

            self.publish(

                status=(

                    f"ERROR: {error_message}"

                    if error_message

                    else "CAMERA OFFLINE"

                )

            )

            print(
                "[POSE] Worker stopped."
            )
