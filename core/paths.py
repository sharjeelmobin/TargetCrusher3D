import os
import sys

from pathlib import Path


IS_FROZEN = getattr(
    sys,
    "frozen",
    False
)


# ==================================================
# READ-ONLY APPLICATION RESOURCES
# ==================================================

if IS_FROZEN:

    RESOURCE_ROOT = Path(
        getattr(
            sys,
            "_MEIPASS",
            Path(sys.executable).parent
        )
    )

else:

    RESOURCE_ROOT = (
        Path(__file__).resolve().parents[1]
    )


# ==================================================
# WRITABLE APPLICATION DATA
# ==================================================

if IS_FROZEN:

    local_app_data = os.environ.get(
        "LOCALAPPDATA"
    )

    if local_app_data:

        DATA_DIR = (
            Path(local_app_data)
            / "TargetCrusher3D"
        )

    else:

        DATA_DIR = (
            Path.home()
            / "TargetCrusher3D"
        )

else:

    DATA_DIR = RESOURCE_ROOT / "data"


DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# RESOURCE PATH HELPERS
# ==================================================

def resource_path(*parts):

    return RESOURCE_ROOT.joinpath(
        *parts
    )


def data_path(*parts):

    path = DATA_DIR.joinpath(
        *parts
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    return path
