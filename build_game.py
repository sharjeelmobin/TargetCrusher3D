import argparse
import os
import subprocess
import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parent

GAME_NAME = "TargetCrusher3D"

ICON_PATH = ROOT / "assets" / "icons" / "game_icon.ico"

MODEL_PATH = (
    ROOT
    / "assets"
    / "models"
    / "pose_landmarker_lite.task"
)


def build():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--onefile",
        action="store_true",
        help="Build a single executable"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Keep the console window for debugging"
    )

    args = parser.parse_args()

    os.chdir(ROOT)

    # Verify platform.
    if sys.platform != "win32":

        raise RuntimeError(
            "The Windows build must run on Windows."
        )

    # Verify required AI model.
    if not MODEL_PATH.is_file():

        raise FileNotFoundError(
            f"MediaPipe model missing: {MODEL_PATH}"
        )

    # Automatically generate icon if needed.
    if not ICON_PATH.is_file():

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "generate_icon.py")
            ],
            check=True
        )

    mode = (
        "--onefile"
        if args.onefile
        else "--onedir"
    )

    console = (
        "--console"
        if args.debug
        else "--windowed"
    )

    command = [

        sys.executable,

        "-m",

        "PyInstaller",

        "--name",
        GAME_NAME,

        mode,

        console,

        "--clean",

        "--noconfirm",

        "--noupx",

        "--icon",
        str(ICON_PATH),

        "--add-data",
        f"{ROOT / 'assets'};assets",

        # MediaPipe native libraries and data.
        "--collect-all",
        "mediapipe",

        # Panda3D engine and graphics plugins.
        "--collect-all",
        "panda3d",

        "--collect-all",
        "direct",

        # OpenCV libraries.
        "--collect-all",
        "cv2",

        "--collect-data",
        "numpy",

        # Explicit dynamic imports.
        "--hidden-import",
        "mediapipe.python._framework_bindings",

        "--hidden-import",
        "mediapipe.tasks.python.vision",

        "--hidden-import",
        "mediapipe.tasks.python.vision.pose_landmarker",

        "--hidden-import",
        "panda3d.core",

        "--hidden-import",
        "direct.showbase.ShowBase",

        "--hidden-import",
        "direct.gui.DirectGui",

        "--hidden-import",
        "direct.gui.OnscreenText",

        "--hidden-import",
        "direct.gui.OnscreenImage",

        "--hidden-import",
        "direct.task.Task",

        "--hidden-import",
        "direct.interval.IntervalGlobal",

        # Avoid packaging unrelated development tools.
        "--exclude-module",
        "pytest",

        "--exclude-module",
        "IPython",

        "--exclude-module",
        "notebook",

        # Entry point.
        str(ROOT / "main.py")

    ]

    print("=" * 60)
    print("TARGET CRUSHER 3D - WINDOWS BUILD")
    print("=" * 60)

    print(
        "Build type:",
        "Single EXE" if args.onefile
        else "Portable Folder"
    )

    print(
        "Console:",
        "Enabled" if args.debug
        else "Hidden"
    )

    print("Icon:", ICON_PATH)
    print("Model:", MODEL_PATH)

    subprocess.run(
        command,
        check=True
    )

    if args.onefile:

        executable = (
            ROOT
            / "dist"
            / f"{GAME_NAME}.exe"
        )

    else:

        executable = (
            ROOT
            / "dist"
            / GAME_NAME
            / f"{GAME_NAME}.exe"
        )

    if not executable.is_file():

        raise RuntimeError(
            "Build finished but EXE was not found."
        )

    size_mb = (
        executable.stat().st_size
        / (1024 * 1024)
    )

    print("\n" + "=" * 60)

    print("BUILD SUCCESSFUL")

    print("=" * 60)

    print("Executable:", executable)

    print(
        f"Executable size: {size_mb:.2f} MB"
    )

    print("=" * 60)


if __name__ == "__main__":

    build()
