from panda3d.core import (
    AmbientLight,
    DirectionalLight,
    Vec4
)


class ArenaLighting:

    def __init__(self, render):

        self.render = render

        self.root = render.attachNewNode(
            "arena_lighting"
        )

        self.create_ambient_light()

        self.create_key_light()

        self.create_fill_light()


    # ==============================================
    # AMBIENT LIGHT
    # ==============================================

    def create_ambient_light(self):

        ambient = AmbientLight(
            "ambient_light"
        )

        ambient.setColor(
            Vec4(
                0.42,
                0.46,
                0.58,
                1
            )
        )

        node = self.root.attachNewNode(
            ambient
        )

        self.render.setLight(node)


    # ==============================================
    # MAIN DIRECTIONAL LIGHT
    # ==============================================

    def create_key_light(self):

        light = DirectionalLight(
            "key_light"
        )

        light.setColor(
            Vec4(
                0.80,
                0.90,
                1.00,
                1
            )
        )

        node = self.root.attachNewNode(
            light
        )

        node.setHpr(
            -35,
            -55,
            0
        )

        self.render.setLight(node)


    # ==============================================
    # SECONDARY DIRECTIONAL LIGHT
    # ==============================================

    def create_fill_light(self):

        light = DirectionalLight(
            "fill_light"
        )

        light.setColor(
            Vec4(
                0.25,
                0.32,
                0.50,
                1
            )
        )

        node = self.root.attachNewNode(
            light
        )

        node.setHpr(
            145,
            -25,
            0
        )

        self.render.setLight(node)


    def destroy(self):

        for light in self.root.getChildren():

            self.render.clearLight(light)

        self.root.removeNode()
