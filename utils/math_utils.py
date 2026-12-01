import math

from panda3d.core import (
    Vec3,
    Quat,
    Mat3
)


# ==================================================
# BASIC MATHEMATICS
# ==================================================

def clamp(value, minimum, maximum):

    return max(
        minimum,
        min(maximum, value)
    )


def smoothing_factor(speed, dt):

    return 1.0 - math.exp(
        -speed * max(dt, 0.0)
    )


# ==================================================
# COORDINATE CONVERSION
# ==================================================

def mediapipe_to_panda(point):

    return Vec3(
        point[0],
        point[2],
        -point[1]
    )


# ==================================================
# VECTOR VALIDATION
# ==================================================

def normalized_vector(vector):

    result = Vec3(vector)

    if not all(
        math.isfinite(value)
        for value in result
    ):

        return None

    if result.lengthSquared() < 1e-10:

        return None

    result.normalize()

    return result


# ==================================================
# VECTOR ANGLE
# ==================================================

def angle_between_vectors(a, b):

    a = normalized_vector(a)
    b = normalized_vector(b)

    if a is None or b is None:

        return None

    dot = clamp(
        a.dot(b),
        -1.0,
        1.0
    )

    return math.degrees(
        math.acos(dot)
    )


def joint_angle(a, b, c):

    first = Vec3(a) - Vec3(b)

    second = Vec3(c) - Vec3(b)

    return angle_between_vectors(
        first,
        second
    )


# ==================================================
# VECTOR INTERPOLATION
# ==================================================

def interpolate_vector(start, target, factor):

    factor = clamp(factor, 0.0, 1.0)

    return (
        Vec3(start)
        + (Vec3(target) - Vec3(start)) * factor
    )


# ==================================================
# SHORTEST ROTATION BETWEEN VECTORS
# ==================================================

def rotation_between_vectors(source, target):

    source = normalized_vector(source)

    target = normalized_vector(target)

    if source is None or target is None:

        return Quat()

    dot = clamp(
        source.dot(target),
        -1.0,
        1.0
    )

    if dot > 0.999999:

        return Quat()

    if dot < -0.999999:

        axis = source.cross(
            Vec3(1, 0, 0)
        )

        if axis.lengthSquared() < 1e-8:

            axis = source.cross(
                Vec3(0, 1, 0)
            )

        axis.normalize()

        rotation = Quat()

        rotation.setFromAxisAngle(
            180.0,
            axis
        )

        return rotation

    axis = source.cross(target)

    axis.normalize()

    angle = math.degrees(
        math.acos(dot)
    )

    rotation = Quat()

    rotation.setFromAxisAngle(
        angle,
        axis
    )

    return rotation


# ==================================================
# CREATE A STABLE ARM ORIENTATION
# ==================================================

def orientation_from_direction(direction, reference):

    direction = normalized_vector(direction)

    if direction is None:

        return Quat()

    # Robot arm geometry points along local -Z.
    z_axis = -direction

    reference = Vec3(reference)

    # Project the reference vector onto the plane
    # perpendicular to the arm direction.
    x_axis = (
        reference
        - z_axis * reference.dot(z_axis)
    )

    x_axis = normalized_vector(x_axis)

    # Fallback when the vectors are parallel.
    if x_axis is None:

        fallback = Vec3(1, 0, 0)

        if abs(fallback.dot(z_axis)) > 0.9:

            fallback = Vec3(0, 1, 0)

        x_axis = normalized_vector(
            fallback
            - z_axis * fallback.dot(z_axis)
        )

    if x_axis is None:

        return rotation_between_vectors(
            Vec3(0, 0, -1),
            direction
        )

    y_axis = normalized_vector(
        z_axis.cross(x_axis)
    )

    if y_axis is None:

        return Quat()

    x_axis = normalized_vector(
        y_axis.cross(z_axis)
    )

    matrix = Mat3()

    matrix.setRow(0, x_axis)
    matrix.setRow(1, y_axis)
    matrix.setRow(2, z_axis)

    rotation = Quat()

    rotation.setFromMatrix(matrix)

    rotation.normalize()

    return rotation


# ==================================================
# QUATERNION INTERPOLATION
# ==================================================

def interpolate_quaternion(start, target, factor):

    factor = clamp(
        factor,
        0.0,
        1.0
    )

    a = [
        start.getR(),
        start.getI(),
        start.getJ(),
        start.getK()
    ]

    b = [
        target.getR(),
        target.getI(),
        target.getJ(),
        target.getK()
    ]

    dot = sum(
        x * y
        for x, y in zip(a, b)
    )

    # Prevent interpolation along the long path.
    if dot < 0:

        b = [-value for value in b]

    values = [
        x + (y - x) * factor
        for x, y in zip(a, b)
    ]

    result = Quat(
        values[0],
        values[1],
        values[2],
        values[3]
    )

    result.normalize()

    return result


# ==================================================
# BODY-RELATIVE COORDINATE SYSTEM
# ==================================================

def create_body_basis(
    left_shoulder,
    right_shoulder,
    left_hip,
    right_hip
):

    shoulder_center = (
        left_shoulder + right_shoulder
    ) * 0.5

    hip_center = (
        left_hip + right_hip
    ) * 0.5

    x_axis = normalized_vector(
        left_shoulder - right_shoulder
    )

    if x_axis is None:

        return None

    up = shoulder_center - hip_center

    # Remove sideways component from up direction.
    up = up - x_axis * up.dot(x_axis)

    z_axis = normalized_vector(up)

    if z_axis is None:

        return None

    y_axis = normalized_vector(
        z_axis.cross(x_axis)
    )

    if y_axis is None:

        return None

    z_axis = normalized_vector(
        x_axis.cross(y_axis)
    )

    if z_axis is None:

        return None

    return (
        x_axis,
        y_axis,
        z_axis
    )


def to_body_coordinates(vector, basis):

    x_axis, y_axis, z_axis = basis

    return Vec3(
        vector.dot(x_axis),
        vector.dot(y_axis),
        vector.dot(z_axis)
    )
