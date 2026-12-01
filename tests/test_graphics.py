from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText

from panda3d.core import (
    loadPrcFileData,
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    AmbientLight,
    DirectionalLight,
    Vec4,
    TextNode
)


# --------------------------------------------------
# ENGINE CONFIGURATION
# --------------------------------------------------

loadPrcFileData("", """
    window-title Target Crusher 3D - Graphics Test
    win-size 1280 720
    sync-video true
    show-frame-rate-meter true
    framebuffer-multisample false
    multisamples 0
""")


# --------------------------------------------------
# PROCEDURAL CUBE GEOMETRY
# --------------------------------------------------

def create_cube():

    vertex_data = GeomVertexData(
        "cube",
        GeomVertexFormat.getV3n3c4(),
        Geom.UHStatic
    )

    vertices = GeomVertexWriter(
        vertex_data,
        "vertex"
    )

    normals = GeomVertexWriter(
        vertex_data,
        "normal"
    )

    colors = GeomVertexWriter(
        vertex_data,
        "color"
    )

    triangles = GeomTriangles(
        Geom.UHStatic
    )

    # Cube faces, normals and colors.
    faces = [

        (
            [
                (1, -1, -1),
                (1, 1, -1),
                (1, 1, 1),
                (1, -1, 1)
            ],
            (1, 0, 0),
            (0.05, 0.75, 1.0, 1)
        ),

        (
            [
                (-1, 1, -1),
                (-1, -1, -1),
                (-1, -1, 1),
                (-1, 1, 1)
            ],
            (-1, 0, 0),
            (0.15, 0.4, 0.9, 1)
        ),

        (
            [
                (1, 1, -1),
                (-1, 1, -1),
                (-1, 1, 1),
                (1, 1, 1)
            ],
            (0, 1, 0),
            (0.6, 0.2, 1.0, 1)
        ),

        (
            [
                (-1, -1, -1),
                (1, -1, -1),
                (1, -1, 1),
                (-1, -1, 1)
            ],
            (0, -1, 0),
            (0.0, 0.9, 0.65, 1)
        ),

        (
            [
                (-1, -1, 1),
                (1, -1, 1),
                (1, 1, 1),
                (-1, 1, 1)
            ],
            (0, 0, 1),
            (0.95, 0.5, 0.1, 1)
        ),

        (
            [
                (-1, 1, -1),
                (1, 1, -1),
                (1, -1, -1),
                (-1, -1, -1)
            ],
            (0, 0, -1),
            (0.2, 0.3, 0.6, 1)
        )

    ]

    # Generate vertices and triangles.
    for index, (points, normal, color) in enumerate(faces):

        for point in points:

            vertices.addData3(*point)
            normals.addData3(*normal)
            colors.addData4(*color)

        offset = index * 4

        triangles.addVertices(
            offset,
            offset + 1,
            offset + 2
        )

        triangles.addVertices(
            offset,
            offset + 2,
            offset + 3
        )

    geometry = Geom(vertex_data)

    geometry.addPrimitive(triangles)

    node = GeomNode("procedural_cube")

    node.addGeom(geometry)

    return node


# --------------------------------------------------
# MAIN GRAPHICS TEST CLASS
# --------------------------------------------------

class GraphicsTest(ShowBase):

    def __init__(self):

        super().__init__()

        self.disableMouse()

        # Background color.
        self.setBackgroundColor(
            0.025,
            0.035,
            0.07,
            1
        )

        # Camera configuration.
        self.camera.setPos(6, -10, 5)

        self.camera.lookAt(0, 0, 0)

        self.camLens.setFov(60)

        # Create cube.
        self.cube = self.render.attachNewNode(
            create_cube()
        )

        # Animation state.
        self.rotating = True

        self.rotation_speed = 45.0

        # Initialize scene.
        self.create_lighting()

        self.create_interface()

        self.print_graphics_information()

        # Keyboard controls.
        self.accept("escape", self.userExit)

        self.accept("space", self.toggle_rotation)

        self.accept("arrow_up", self.increase_speed)

        self.accept("arrow_down", self.decrease_speed)

        self.accept("r", self.reset_cube)

        # Animation loop.
        self.taskMgr.add(
            self.animate,
            "cube_animation"
        )


    # --------------------------------------------------
    # LIGHTING
    # --------------------------------------------------

    def create_lighting(self):

        ambient = AmbientLight("ambient")

        ambient.setColor(
            Vec4(0.5, 0.5, 0.5, 1)
        )

        ambient_node = self.render.attachNewNode(
            ambient
        )

        self.render.setLight(ambient_node)

        directional = DirectionalLight(
            "directional"
        )

        directional.setColor(
            Vec4(0.9, 0.9, 0.9, 1)
        )

        directional_node = self.render.attachNewNode(
            directional
        )

        directional_node.setHpr(
            -35,
            -45,
            0
        )

        self.render.setLight(
            directional_node
        )


    # --------------------------------------------------
    # USER INTERFACE
    # --------------------------------------------------

    def create_interface(self):

        OnscreenText(
            text="TARGET CRUSHER 3D",
            pos=(0, 0.85),
            scale=0.075,
            fg=(0.2, 0.9, 1, 1),
            align=TextNode.ACenter
        )

        OnscreenText(
            text="3D GRAPHICS ENGINE TEST",
            pos=(0, 0.73),
            scale=0.045,
            fg=(0.8, 0.85, 0.95, 1)
        )

        self.status_text = OnscreenText(
            text="ROTATING | Speed: 45",
            pos=(0, -0.57),
            scale=0.05,
            fg=(0.2, 1, 0.6, 1),
            mayChange=True
        )

        OnscreenText(
            text="Procedural Geometry | Real-Time Rotation",
            pos=(0, -0.69),
            scale=0.04,
            fg=(0.8, 0.85, 0.95, 1)
        )

        OnscreenText(
            text="SPACE: Pause/Resume | UP/DOWN: Speed",
            pos=(0, -0.80),
            scale=0.04,
            fg=(0.65, 0.7, 0.8, 1)
        )

        OnscreenText(
            text="R: Reset | ESC: Exit",
            pos=(0, -0.89),
            scale=0.04,
            fg=(0.65, 0.7, 0.8, 1)
        )


    # --------------------------------------------------
    # GRAPHICS INFORMATION
    # --------------------------------------------------

    def print_graphics_information(self):

        graphics = self.win.getGsg()

        print("=" * 55)

        print("TARGET CRUSHER 3D - GRAPHICS TEST")

        print("=" * 55)

        print(
            "GPU Vendor:",
            graphics.getDriverVendor()
        )

        print(
            "GPU Renderer:",
            graphics.getDriverRenderer()
        )

        print(
            "Driver Version:",
            graphics.getDriverVersion()
        )

        print(
            "Window Resolution:",
            self.win.getXSize(),
            "x",
            self.win.getYSize()
        )

        print("=" * 55)


    # --------------------------------------------------
    # CONTROLS
    # --------------------------------------------------

    def update_status(self):

        state = (
            "ROTATING"
            if self.rotating
            else "PAUSED"
        )

        self.status_text.setText(
            f"{state} | Speed: {self.rotation_speed:.0f}"
        )


    def toggle_rotation(self):

        self.rotating = not self.rotating

        self.update_status()


    def increase_speed(self):

        self.rotation_speed = min(
            self.rotation_speed + 15,
            180
        )

        self.update_status()


    def decrease_speed(self):

        self.rotation_speed = max(
            self.rotation_speed - 15,
            15
        )

        self.update_status()


    def reset_cube(self):

        self.cube.setHpr(0, 0, 0)

        self.rotation_speed = 45.0

        self.rotating = True

        self.update_status()


    # --------------------------------------------------
    # ANIMATION
    # --------------------------------------------------

    def animate(self, task):

        if self.rotating:

            delta_time = globalClock.getDt()

            heading = self.cube.getH()

            pitch = self.cube.getP()

            self.cube.setH(
                heading
                + self.rotation_speed * delta_time
            )

            self.cube.setP(
                pitch
                + self.rotation_speed
                * 0.55
                * delta_time
            )

        return task.cont


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    app = GraphicsTest()

    app.run()
