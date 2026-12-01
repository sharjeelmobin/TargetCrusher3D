from panda3d.core import Vec3


def clamp(value, minimum, maximum):

    return max(
        minimum,
        min(maximum, value)
    )


# ==================================================
# POINT TO LINE SEGMENT DISTANCE
# ==================================================

def closest_point_on_segment(
    point,
    start,
    end
):

    segment = end - start

    length_squared = segment.lengthSquared()

    if length_squared < 1e-10:

        return Vec3(start), 0.0

    t = (
        (point - start).dot(segment)
        / length_squared
    )

    t = clamp(t, 0.0, 1.0)

    closest = start + segment * t

    return closest, t


# ==================================================
# SWEPT SPHERE COLLISION
# ==================================================

def swept_sphere_collision(
    start,
    end,
    center,
    fist_radius,
    target_radius
):

    closest, t = closest_point_on_segment(
        center,
        start,
        end
    )

    distance_squared = (
        center - closest
    ).lengthSquared()

    combined_radius = (
        fist_radius + target_radius
    )

    collided = (
        distance_squared
        <= combined_radius * combined_radius
    )

    return collided, closest, t


# ==================================================
# COLLISION MANAGER
# ==================================================

class CollisionDetector:

    def __init__(self, robot):

        self.robot = robot

        self.fist_radius = 0.22

        self.previous_positions = {}

        self.active_strikes = {
            "left": False,
            "right": False
        }

        self.used_strikes = {
            "left": False,
            "right": False
        }

        self.reset()

    # ==============================================
    # RESET COLLISION STATE
    # ==============================================

    def reset(self):

        for side in ("left", "right"):

            self.previous_positions[side] = Vec3(
                self.robot.get_fist_position(side)
            )

            self.active_strikes[side] = False

            self.used_strikes[side] = False

    # ==============================================
    # BEGIN ONE PUNCH
    # ==============================================

    def begin_strike(self, side):

        self.active_strikes[side] = True

        self.used_strikes[side] = False

        self.previous_positions[side] = Vec3(
            self.robot.get_fist_position(side)
        )

    # ==============================================
    # CHECK A SINGLE FIST
    # ==============================================

    def check_arm(
        self,
        side,
        target_manager,
        striking
    ):

        current = Vec3(
            self.robot.get_fist_position(side)
        )

        previous = self.previous_positions.get(
            side,
            current
        )

        self.previous_positions[side] = Vec3(
            current
        )

        if not striking:

            self.active_strikes[side] = False

            return None

        if not self.active_strikes[side]:

            return None

        if self.used_strikes[side]:

            return None

        # Ignore large discontinuities caused by
        # resetting or changing character modes.
        if (current - previous).length() > 1.0:

            return None

        hits = []

        for target in target_manager.targets:

            # Allow cross-body hits, but do not
            # collide with incomplete spawn animations.
            if target.age < 0.18:

                continue

            center = target_manager.get_position(
                target
            )

            collided, point, t = (
                swept_sphere_collision(

                    previous,

                    current,

                    center,

                    self.fist_radius,

                    target.radius

                )
            )

            if collided:

                hits.append(
                    (t, target, point)
                )

        if not hits:

            return None

        # Select the first target along the fist path.
        hits.sort(
            key=lambda item: item[0]
        )

        _, target, point = hits[0]

        self.used_strikes[side] = True

        return {

            "side": side,

            "target": target,

            "position": Vec3(
                target_manager.get_position(target)
            ),

            "impact_point": Vec3(point),

            "points": target.points,

            "color": target.color

        }
