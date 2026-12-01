import math
import random

from dataclasses import dataclass
from panda3d.core import Vec3

from graphics.geometry import (
    create_cylinder,
    create_ring,
    create_octahedron
)


TARGET_TYPES = {

    "standard": {
        "color": (0.02, 0.85, 1.0, 1),
        "points": 10,
        "radius": 0.25,
        "lifetime": 8.0
    },

    "power": {
        "color": (1.0, 0.42, 0.06, 1),
        "points": 20,
        "radius": 0.22,
        "lifetime": 7.0
    },

    "special": {
        "color": (0.65, 0.25, 1.0, 1),
        "points": 25,
        "radius": 0.19,
        "lifetime": 6.0
    }

}


@dataclass
class Target:

    target_id: int
    side: str
    kind: str
    node: object
    rotor: object
    position: Vec3
    radius: float
    points: int
    color: tuple
    lifetime: float
    phase: float
    age: float = 0.0


class TargetManager:

    def __init__(self, render, robot):

        self.render = render
        self.robot = robot

        self.root = render.attachNewNode(
            "interactive_targets"
        )

        self.targets = []

        self.next_id = 1

        self.enabled = False

        self.spawn_delay = 0.65

        self.spawn_timers = {
            "left": 0.0,
            "right": 0.0
        }

        self.elapsed_time = 0.0

    # ==============================================
    # SELECT TARGET TYPE
    # ==============================================

    def choose_type(self):

        return random.choices(

            ["standard", "power", "special"],

            weights=[65, 25, 10],

            k=1

        )[0]

    # ==============================================
    # GENERATE A TARGET POSITION
    # ==============================================

    def get_spawn_position(self, side):

        direction = 1 if side == "left" else -1

        x = direction * random.uniform(
            0.48,
            0.82
        )

        y = random.uniform(
            -1.15,
            -0.95
        )

        z = random.uniform(
            2.94,
            3.18
        )

        return Vec3(x, y, z)

    # ==============================================
    # TARGET GEOMETRY
    # ==============================================

    def create_visual(self, target_id, config):

        radius = config["radius"]

        color = config["color"]

        root = self.root.attachNewNode(
            f"target_{target_id}"
        )

        # Dark mechanical backing.
        backing = create_cylinder(
            f"target_body_{target_id}",
            radius=radius * 0.92,
            height=0.075,
            segments=24,
            color=(0.06, 0.10, 0.16, 1)
        )

        backing.reparentTo(root)
        backing.setP(90)

        # Bright outer ring.
        outer = create_ring(
            f"target_outer_{target_id}",
            inner_radius=radius * 0.81,
            outer_radius=radius,
            segments=32,
            color=color
        )

        outer.reparentTo(root)

        outer.setP(90)

        outer.setY(-0.05)

        # Inner target ring.
        inner = create_ring(
            f"target_inner_{target_id}",
            inner_radius=radius * 0.44,
            outer_radius=radius * 0.53,
            segments=24,
            color=color
        )

        inner.reparentTo(root)

        inner.setP(90)

        inner.setY(-0.06)

        # Central energy crystal.
        crystal = create_octahedron(
            f"target_core_{target_id}",
            radius=radius * 0.30,
            color=color
        )

        crystal.reparentTo(root)

        crystal.setY(-0.07)

        crystal.setLightOff()

        # Rotating segmented outer ring.
        rotor = root.attachNewNode(
            f"target_rotor_{target_id}"
        )

        rotor.setP(90)

        rotor.setY(-0.08)

        rotor_spin = rotor.attachNewNode(
            "rotating_segments"
        )

        for i in range(4):

            arc = create_ring(
                f"target_arc_{target_id}_{i}",
                inner_radius=radius * 1.10,
                outer_radius=radius * 1.19,
                segments=8,
                color=color,
                start_angle=i * 90 + 8,
                end_angle=i * 90 + 60
            )

            arc.reparentTo(rotor_spin)

        rotor_spin.flattenStrong()

        root.setTwoSided(True)

        return root, rotor_spin

    # ==============================================
    # SPAWN TARGET
    # ==============================================

    def spawn(self, side, kind=None):

        if kind is None:

            kind = self.choose_type()

        config = TARGET_TYPES[kind]

        target_id = self.next_id

        self.next_id += 1

        position = self.get_spawn_position(side)

        node, rotor = self.create_visual(
            target_id,
            config
        )

        node.setPos(position)

        node.setScale(0.01)

        target = Target(

            target_id=target_id,

            side=side,

            kind=kind,

            node=node,

            rotor=rotor,

            position=position,

            radius=config["radius"],

            points=config["points"],

            color=config["color"],

            lifetime=config["lifetime"],

            phase=random.uniform(
                0,
                math.pi * 2
            )

        )

        self.targets.append(target)

        return target

    # ==============================================
    # REMOVE TARGET
    # ==============================================

    def remove_target(self, target):

        if target in self.targets:

            target.node.removeNode()

            self.targets.remove(target)

            self.spawn_timers[target.side] = (
                self.spawn_delay
            )

    # ==============================================
    # GET TARGET CENTER IN WORLD SPACE
    # ==============================================

    def get_position(self, target):

        return target.node.getPos(
            self.render
        )

    # ==============================================
    # START TARGET SYSTEM
    # ==============================================

    def start(self):

        self.clear()

        self.enabled = True

        self.spawn("left", "standard")

        self.spawn("right", "standard")

    # ==============================================
    # CLEAR ALL TARGETS
    # ==============================================

    def clear(self):

        for target in self.targets:

            target.node.removeNode()

        self.targets.clear()

        self.enabled = False

        self.spawn_timers = {
            "left": 0.0,
            "right": 0.0
        }

    # ==============================================
    # UPDATE TARGET ANIMATIONS
    # ==============================================

    def update(self, dt):

        if not self.enabled:

            return

        self.elapsed_time += dt

        for side in ("left", "right"):

            self.spawn_timers[side] = max(
                0.0,
                self.spawn_timers[side] - dt
            )

        for target in self.targets[:]:

            target.age += dt

            if target.age >= target.lifetime:

                self.remove_target(target)

                continue

            # Smooth floating motion.
            bob = math.sin(
                self.elapsed_time * 2.4
                + target.phase
            ) * 0.065

            sway = math.sin(
                self.elapsed_time * 1.3
                + target.phase
            ) * 0.045

            target.node.setPos(
                target.position.x + sway,
                target.position.y,
                target.position.z + bob
            )

            # Smooth entrance animation.
            progress = min(
                target.age / 0.22,
                1.0
            )

            scale = progress * progress * (
                3.0 - 2.0 * progress
            )

            target.node.setScale(
                max(0.01, scale)
            )

            target.rotor.setH(
                target.rotor.getH()
                + dt * 95
            )

            # Warning pulse before expiration.
            remaining = (
                target.lifetime - target.age
            )

            if remaining < 1.5:

                pulse = (
                    0.60
                    + 0.40
                    * abs(
                        math.sin(
                            target.age * 12
                        )
                    )
                )

                target.node.setColorScale(
                    pulse,
                    pulse,
                    pulse,
                    1
                )

            else:

                target.node.setColorScale(
                    1, 1, 1, 1
                )

        # Maintain one target on each side.
        for side in ("left", "right"):

            exists = any(
                target.side == side
                for target in self.targets
            )

            if (
                not exists
                and self.spawn_timers[side] <= 0
            ):

                self.spawn(side)

    def destroy(self):

        self.clear()

        self.root.removeNode()
