import math
import random

from panda3d.core import (
    Vec3,
    TextNode,
    TransparencyAttrib
)

from graphics.geometry import (
    create_box,
    create_ring,
    create_octahedron
)


class ParticleEffects:

    def __init__(self, render):

        self.render = render

        self.root = render.attachNewNode(
            "particle_effects"
        )

        self.particles = []

        self.shockwaves = []

        self.notifications = []

        self.flashes = []

        self.max_particles = 64

        self.gravity = 2.8

    # ==============================================
    # CONFIGURE VISUAL EFFECT NODE
    # ==============================================

    def configure_node(self, node):

        node.setLightOff()

        node.setTransparency(
            TransparencyAttrib.MAlpha
        )

        node.setDepthWrite(False)

        node.setTwoSided(True)

    # ==============================================
    # CREATE TARGET DESTRUCTION EFFECT
    # ==============================================

    def explode(
        self,
        position,
        color,
        points,
        combo
    ):

        self.create_particles(
            position,
            color,
            14
        )

        self.create_shockwave(
            position,
            color
        )

        self.create_flash(
            position,
            color
        )

        self.create_score_text(
            position,
            points,
            combo,
            color
        )

    # ==============================================
    # GEOMETRIC PARTICLE BURST
    # ==============================================

    def create_particles(
        self,
        position,
        color,
        count
    ):

        for i in range(count):

            if len(self.particles) >= self.max_particles:

                oldest = self.particles.pop(0)

                oldest["node"].removeNode()

            size = random.uniform(
                0.025,
                0.075
            )

            node = create_box(

                "impact_particle",

                width=size,

                depth=size,

                height=size,

                color=color

            )

            node.reparentTo(self.root)

            node.setPos(position)

            self.configure_node(node)

            direction = Vec3(

                random.uniform(-1, 1),

                random.uniform(-1, 1),

                random.uniform(-0.5, 1)

            )

            if direction.lengthSquared() < 1e-8:

                direction = Vec3(0, 0, 1)

            direction.normalize()

            velocity = direction * random.uniform(
                1.2,
                3.5
            )

            lifetime = random.uniform(
                0.30,
                0.60
            )

            self.particles.append({

                "node": node,

                "velocity": velocity,

                "rotation": random.uniform(
                    -300,
                    300
                ),

                "age": 0.0,

                "lifetime": lifetime

            })

    # ==============================================
    # EXPANDING SHOCKWAVE
    # ==============================================

    def create_shockwave(
        self,
        position,
        color
    ):

        ring = create_ring(

            "impact_shockwave",

            inner_radius=0.88,

            outer_radius=1.0,

            segments=32,

            color=color

        )

        ring.reparentTo(self.root)

        ring.setPos(position)

        ring.setP(90)

        ring.setScale(0.12)

        self.configure_node(ring)

        self.shockwaves.append({

            "node": ring,

            "age": 0.0,

            "lifetime": 0.35

        })

    # ==============================================
    # SHORT IMPACT FLASH
    # ==============================================

    def create_flash(
        self,
        position,
        color
    ):

        flash = create_octahedron(

            "impact_flash",

            radius=0.23,

            color=(1.0, 1.0, 1.0, 1)

        )

        flash.reparentTo(self.root)

        flash.setPos(position)

        self.configure_node(flash)

        self.flashes.append({

            "node": flash,

            "age": 0.0,

            "lifetime": 0.12

        })

    # ==============================================
    # FLOATING SCORE NOTIFICATION
    # ==============================================

    def create_score_text(
        self,
        position,
        points,
        combo,
        color
    ):

        label = TextNode(
            "floating_score"
        )

        label.setAlign(
            TextNode.ACenter
        )

        if combo >= 3:

            label.setText(
                f"+{points}\nCOMBO x{combo}"
            )

        else:

            label.setText(
                f"+{points}"
            )

        label.setTextColor(*color)

        label.setShadow(
            0.04,
            0.04
        )

        label.setShadowColor(
            0,
            0,
            0,
            0.8
        )

        node = self.root.attachNewNode(label)

        node.setPos(
            position + Vec3(0, -0.15, 0.15)
        )

        node.setScale(0.20)

        node.setBillboardPointEye()

        node.setBin("fixed", 10)

        node.setDepthTest(False)

        self.configure_node(node)

        self.notifications.append({

            "node": node,

            "age": 0.0,

            "lifetime": 0.85

        })

    # ==============================================
    # UPDATE PARTICLES
    # ==============================================

    def update_particles(self, dt):

        for particle in self.particles[:]:

            particle["age"] += dt

            progress = (
                particle["age"]
                / particle["lifetime"]
            )

            node = particle["node"]

            if progress >= 1.0:

                node.removeNode()

                self.particles.remove(particle)

                continue

            # Euler integration with gravity.
            particle["velocity"].z -= (
                self.gravity * dt
            )

            node.setPos(

                node.getPos()

                + particle["velocity"] * dt

            )

            node.setH(

                node.getH()

                + particle["rotation"] * dt

            )

            node.setP(

                node.getP()

                + particle["rotation"] * dt * 0.7

            )

            node.setScale(
                max(0.01, 1.0 - progress)
            )

            node.setColorScale(
                1, 1, 1, 1.0 - progress
            )

    # ==============================================
    # UPDATE SHOCKWAVES
    # ==============================================

    def update_shockwaves(self, dt):

        for effect in self.shockwaves[:]:

            effect["age"] += dt

            progress = (
                effect["age"]
                / effect["lifetime"]
            )

            node = effect["node"]

            if progress >= 1.0:

                node.removeNode()

                self.shockwaves.remove(effect)

                continue

            node.setScale(
                0.12 + progress * 0.90
            )

            node.setColorScale(
                1, 1, 1, 1.0 - progress
            )

    # ==============================================
    # UPDATE IMPACT FLASHES
    # ==============================================

    def update_flashes(self, dt):

        for flash in self.flashes[:]:

            flash["age"] += dt

            progress = (
                flash["age"]
                / flash["lifetime"]
            )

            node = flash["node"]

            if progress >= 1.0:

                node.removeNode()

                self.flashes.remove(flash)

                continue

            node.setScale(
                0.5 + progress * 1.8
            )

            node.setColorScale(
                1, 1, 1, 1.0 - progress
            )

    # ==============================================
    # UPDATE FLOATING SCORE TEXT
    # ==============================================

    def update_notifications(self, dt):

        for item in self.notifications[:]:

            item["age"] += dt

            progress = (
                item["age"]
                / item["lifetime"]
            )

            node = item["node"]

            if progress >= 1.0:

                node.removeNode()

                self.notifications.remove(item)

                continue

            node.setZ(
                node.getZ() + dt * 0.85
            )

            alpha = min(
                1.0,
                (1.0 - progress) * 3
            )

            node.setColorScale(
                1, 1, 1, alpha
            )

    # ==============================================
    # MAIN EFFECT UPDATE
    # ==============================================

    def update(self, dt):

        self.update_particles(dt)

        self.update_shockwaves(dt)

        self.update_flashes(dt)

        self.update_notifications(dt)

    # ==============================================
    # CLEAR ALL EFFECTS
    # ==============================================

    def clear(self):

        groups = [

            self.particles,

            self.shockwaves,

            self.notifications,

            self.flashes

        ]

        for group in groups:

            for item in group:

                item["node"].removeNode()

            group.clear()

    def destroy(self):

        self.clear()

        self.root.removeNode()
