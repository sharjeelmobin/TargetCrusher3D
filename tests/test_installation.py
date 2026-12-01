import sys
import platform
import struct
from pathlib import Path
from importlib.metadata import version

import cv2
import mediapipe as mp
import numpy as np
import psutil

from panda3d.core import PandaSystem


MODEL_PATH = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "models"
    / "pose_landmarker_lite.task"
)


print("=" * 60)
print("       TARGET CRUSHER 3D - SYSTEM CHECK")
print("=" * 60)

print("\nSYSTEM INFORMATION")
print("-" * 60)

print(f"Python Version : {sys.version.split()[0]}")
print(f"Architecture   : {struct.calcsize('P') * 8}-bit")
print(f"Operating OS   : {platform.system()}")
print(f"OS Version     : {platform.release()}")
print(f"Processor      : {platform.processor()}")
print(f"Physical Cores : {psutil.cpu_count(logical=False)}")
print(f"Logical Cores  : {psutil.cpu_count(logical=True)}")
print(f"Total RAM      : {psutil.virtual_memory().total / (1024 ** 3):.2f} GB")
print(f"Available RAM  : {psutil.virtual_memory().available / (1024 ** 3):.2f} GB")

print("\nLIBRARY VERIFICATION")
print("-" * 60)

print(f"Panda3D        : {PandaSystem.getVersionString()}")
print(f"OpenCV         : {cv2.__version__}")
print(f"MediaPipe      : {mp.__version__}")
print(f"NumPy          : {np.__version__}")
print(f"Panda3D GLTF   : {version('panda3d-gltf')}")
print(f"Pillow         : {version('Pillow')}")
print(f"Psutil         : {psutil.__version__}")

print("\nMODEL VERIFICATION")
print("-" * 60)

if MODEL_PATH.is_file() and MODEL_PATH.stat().st_size > 0:
    model_size = MODEL_PATH.stat().st_size / (1024 ** 2)

    print("Pose Model     : FOUND")
    print(f"Model Size     : {model_size:.2f} MB")
    print(f"Model Path     : {MODEL_PATH}")

else:
    print("Pose Model     : MISSING OR EMPTY")
    print(f"Expected Path  : {MODEL_PATH}")
    sys.exit(1)

print("\n" + "=" * 60)
print("SUCCESS: SYSTEM VERIFICATION COMPLETED")
print("All required libraries are installed.")
print("Pose model file is available.")
print("=" * 60)
