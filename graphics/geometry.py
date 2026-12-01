import math

from panda3d.core import (
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    NodePath,
    LineSegs,
    Vec3
)


# ==================================================
# GENERIC MESH BUILDER
# ==================================================

class MeshBuilder:

    def __init__(self, name):

        self.name = name

        self.vertex_data = GeomVertexData(
            name,
            GeomVertexFormat.getV3n3c4(),
            Geom.UHStatic
        )

        self.vertices = GeomVertexWriter(
            self.vertex_data,
            "vertex"
        )

        self.normals = GeomVertexWriter(
            self.vertex_data,
            "normal"
        )

        self.colors = GeomVertexWriter(
            self.vertex_data,
            "color"
        )

        self.triangles = GeomTriangles(
            Geom.UHStatic
        )

        self.vertex_count = 0


    def add_vertex(self, position, normal, color):

        self.vertices.addData3(*position)

        self.normals.addData3(*normal)

        self.colors.addData4(*color)

        index = self.vertex_count

        self.vertex_count += 1

        return index


    def add_triangle(self, a, b, c, normal, color):

        i1 = self.add_vertex(a, normal, color)
        i2 = self.add_vertex(b, normal, color)
        i3 = self.add_vertex(c, normal, color)

        self.triangles.addVertices(i1, i2, i3)


    def add_quad(self, a, b, c, d, normal, color):

        i1 = self.add_vertex(a, normal, color)
        i2 = self.add_vertex(b, normal, color)
        i3 = self.add_vertex(c, normal, color)
        i4 = self.add_vertex(d, normal, color)

        self.triangles.addVertices(i1, i2, i3)

        self.triangles.addVertices(i1, i3, i4)


    def build(self):

        geometry = Geom(self.vertex_data)

        geometry.addPrimitive(self.triangles)

        node = GeomNode(self.name)

        node.addGeom(geometry)

        return NodePath(node)


# ==================================================
# CREATE BOX
# ==================================================

def create_box(
    name,
    width=1.0,
    depth=1.0,
    height=1.0,
    color=(1, 1, 1, 1)
):

    mesh = MeshBuilder(name)

    x = width / 2
    y = depth / 2
    z = height / 2

    faces = [

        (
            [(x, -y, -z), (x, y, -z),
             (x, y, z), (x, -y, z)],
            (1, 0, 0)
        ),

        (
            [(-x, y, -z), (-x, -y, -z),
             (-x, -y, z), (-x, y, z)],
            (-1, 0, 0)
        ),

        (
            [(x, y, -z), (-x, y, -z),
             (-x, y, z), (x, y, z)],
            (0, 1, 0)
        ),

        (
            [(-x, -y, -z), (x, -y, -z),
             (x, -y, z), (-x, -y, z)],
            (0, -1, 0)
        ),

        (
            [(-x, -y, z), (x, -y, z),
             (x, y, z), (-x, y, z)],
            (0, 0, 1)
        ),

        (
            [(-x, y, -z), (x, y, -z),
             (x, -y, -z), (-x, -y, -z)],
            (0, 0, -1)
        )

    ]

    for points, normal in faces:

        mesh.add_quad(
            points[0],
            points[1],
            points[2],
            points[3],
            normal,
            color
        )

    return mesh.build()


# ==================================================
# CREATE CYLINDER
# ==================================================

def create_cylinder(
    name,
    radius=1.0,
    height=1.0,
    segments=32,
    color=(1, 1, 1, 1),
    top_color=None
):

    mesh = MeshBuilder(name)

    if top_color is None:
        top_color = color

    bottom_z = -height / 2
    top_z = height / 2

    for i in range(segments):

        angle1 = (
            2 * math.pi * i / segments
        )

        angle2 = (
            2 * math.pi * (i + 1) / segments
        )

        x1 = radius * math.cos(angle1)
        y1 = radius * math.sin(angle1)

        x2 = radius * math.cos(angle2)
        y2 = radius * math.sin(angle2)

        a = (x1, y1, bottom_z)
        b = (x2, y2, bottom_z)

        c = (x2, y2, top_z)
        d = (x1, y1, top_z)

        middle_angle = (
            angle1 + angle2
        ) / 2

        normal = (
            math.cos(middle_angle),
            math.sin(middle_angle),
            0
        )

        # Cylinder side.
        mesh.add_quad(
            a, b, c, d,
            normal,
            color
        )

        # Top surface.
        mesh.add_triangle(
            (0, 0, top_z),
            d,
            c,
            (0, 0, 1),
            top_color
        )

        # Bottom surface.
        mesh.add_triangle(
            (0, 0, bottom_z),
            b,
            a,
            (0, 0, -1),
            color
        )

    return mesh.build()


# ==================================================
# CREATE CIRCULAR RING
# ==================================================

def create_ring(
    name,
    inner_radius,
    outer_radius,
    segments=64,
    color=(1, 1, 1, 1),
    start_angle=0,
    end_angle=360
):

    mesh = MeshBuilder(name)

    start = math.radians(start_angle)
    end = math.radians(end_angle)

    for i in range(segments):

        angle1 = start + (
            (end - start) * i / segments
        )

        angle2 = start + (
            (end - start) * (i + 1) / segments
        )

        a = (
            inner_radius * math.cos(angle1),
            inner_radius * math.sin(angle1),
            0
        )

        b = (
            outer_radius * math.cos(angle1),
            outer_radius * math.sin(angle1),
            0
        )

        c = (
            outer_radius * math.cos(angle2),
            outer_radius * math.sin(angle2),
            0
        )

        d = (
            inner_radius * math.cos(angle2),
            inner_radius * math.sin(angle2),
            0
        )

        mesh.add_quad(
            a, b, c, d,
            (0, 0, 1),
            color
        )

    ring = mesh.build()

    ring.setLightOff()

    ring.setTwoSided(True)

    return ring


# ==================================================
# CREATE FLOOR GRID
# ==================================================

def create_grid(
    name,
    size=20,
    spacing=1,
    color=(0.1, 0.2, 0.3, 1)
):

    lines = LineSegs(name)

    lines.setThickness(1.0)

    lines.setColor(*color)

    half_size = size / 2

    count = int(size / spacing)

    for i in range(count + 1):

        position = (
            -half_size + i * spacing
        )

        # Vertical line.
        lines.moveTo(
            position,
            -half_size,
            0
        )

        lines.drawTo(
            position,
            half_size,
            0
        )

        # Horizontal line.
        lines.moveTo(
            -half_size,
            position,
            0
        )

        lines.drawTo(
            half_size,
            position,
            0
        )

    grid = NodePath(lines.create())

    grid.setLightOff()

    return grid


# ==================================================
# CREATE OCTAHEDRON
# ==================================================

def create_octahedron(
    name,
    radius=1.0,
    color=(1, 1, 1, 1)
):

    mesh = MeshBuilder(name)

    top = (0, 0, radius)

    bottom = (0, 0, -radius)

    points = [

        (radius, 0, 0),

        (0, radius, 0),

        (-radius, 0, 0),

        (0, -radius, 0)

    ]

    def add_face(a, b, c):

        v1 = Vec3(*b) - Vec3(*a)

        v2 = Vec3(*c) - Vec3(*a)

        normal = v1.cross(v2)

        normal.normalize()

        mesh.add_triangle(
            a, b, c,
            (normal.x, normal.y, normal.z),
            color
        )

    for i in range(4):

        current = points[i]

        following = points[(i + 1) % 4]

        add_face(
            top,
            current,
            following
        )

        add_face(
            bottom,
            following,
            current
        )

    return mesh.build()


# ==================================================
# CREATE SINGLE LINE
# ==================================================

def create_line(
    name,
    start,
    end,
    color=(1, 1, 1, 1),
    thickness=1.0
):

    lines = LineSegs(name)

    lines.setThickness(thickness)

    lines.setColor(*color)

    lines.moveTo(*start)

    lines.drawTo(*end)

    node = NodePath(lines.create())

    node.setLightOff()

    return node
