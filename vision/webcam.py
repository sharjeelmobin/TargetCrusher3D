import cv2

from core.settings import (
    CAMERA_INDEX,
    WEBCAM_WIDTH,
    WEBCAM_HEIGHT,
    WEBCAM_FPS
)


class WebcamController:

    def __init__(self, camera_index=CAMERA_INDEX):

        self.camera_index = camera_index
        self.capture = None

        self.width = WEBCAM_WIDTH
        self.height = WEBCAM_HEIGHT
        self.fps = WEBCAM_FPS

    # ==============================================
    # OPEN WEBCAM
    # ==============================================

    def open(self):

        if self.is_open():
            return True

        self.capture = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not self.capture.isOpened():

            self.capture.release()

            self.capture = cv2.VideoCapture(
                self.camera_index
            )

        if not self.capture.isOpened():

            self.release()

            raise RuntimeError(
                "Unable to access the webcam."
            )

        self.capture.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            self.width
        )

        self.capture.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            self.height
        )

        self.capture.set(
            cv2.CAP_PROP_FPS,
            self.fps
        )

        self.capture.set(
            cv2.CAP_PROP_BUFFERSIZE,
            1
        )

        print("[WEBCAM] Camera opened successfully.")

        return True

    # ==============================================
    # CAMERA STATUS
    # ==============================================

    def is_open(self):

        return (
            self.capture is not None
            and self.capture.isOpened()
        )

    # ==============================================
    # CAPTURE FRAME
    # ==============================================

    def read(self):

        if not self.is_open():

            return None

        success, frame = self.capture.read()

        if not success:

            return None

        return frame

    # ==============================================
    # RELEASE CAMERA
    # ==============================================

    def release(self):

        if self.capture is not None:

            self.capture.release()

            self.capture = None

            print("[WEBCAM] Camera released.")
