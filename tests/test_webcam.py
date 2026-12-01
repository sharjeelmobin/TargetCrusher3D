import cv2
import time


# Try Windows DirectShow first.
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Fallback to the default camera backend.
if not camera.isOpened():
    camera.release()
    camera = cv2.VideoCapture(0)

if not camera.isOpened():
    raise RuntimeError("Unable to access the webcam.")


# Webcam configuration.
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camera.set(cv2.CAP_PROP_FPS, 30)


previous_time = time.perf_counter()
fps = 0.0


print("=" * 50)
print("TARGET CRUSHER 3D - WEBCAM TEST")
print("=" * 50)

print("Webcam started successfully.")
print(f"Width: {camera.get(cv2.CAP_PROP_FRAME_WIDTH)}")
print(f"Height: {camera.get(cv2.CAP_PROP_FRAME_HEIGHT)}")
print("Press Q or ESC to close the window.")


try:
    while True:

        success, frame = camera.read()

        if not success:
            print("Unable to read webcam frame.")
            break

        # Mirror the webcam.
        frame = cv2.flip(frame, 1)

        height, width = frame.shape[:2]

        # Calculate FPS.
        current_time = time.perf_counter()
        delta_time = current_time - previous_time
        previous_time = current_time

        if delta_time > 0:
            fps = fps * 0.9 + (1 / delta_time) * 0.1

        # Header background.
        cv2.rectangle(
            frame,
            (0, 0),
            (width, 75),
            (15, 20, 30),
            -1
        )

        # Project title.
        cv2.putText(
            frame,
            "TARGET CRUSHER 3D",
            (15, 26),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 220, 0),
            2
        )

        # Webcam status.
        cv2.circle(
            frame,
            (20, 49),
            5,
            (0, 255, 100),
            -1
        )

        cv2.putText(
            frame,
            f"WEBCAM ACTIVE | FPS: {fps:.1f}",
            (34, 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 100),
            1
        )

        # Footer.
        cv2.rectangle(
            frame,
            (0, height - 35),
            (width, height),
            (15, 20, 30),
            -1
        )

        cv2.putText(
            frame,
            f"{width}x{height} | Press Q or ESC to exit",
            (15, height - 12),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (220, 220, 220),
            1
        )

        # Display the webcam.
        cv2.imshow(
            "Target Crusher 3D - Webcam Test",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key in (ord("q"), 27):
            break

finally:

    camera.release()
    cv2.destroyAllWindows()

    print("Webcam closed successfully.")
