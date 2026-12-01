from direct.gui.OnscreenText import OnscreenText

from panda3d.core import (
    Texture,
    TextNode,
    CardMaker
)


class WebcamPreview:

    def __init__(self, app):

        self.app = app

        self.visible = False
        self.last_sequence = -1

        self.width = 320
        self.height = 240

        # Main preview container.
        self.root = app.a2dBottomRight.attachNewNode(
            "webcam_preview_root"
        )

        self.root.setPos(-0.43, 0, 0.43)

        self.root.setDepthTest(False)
        self.root.setDepthWrite(False)
        self.root.setLightOff()

        # Create webcam texture.
        self.texture = Texture("webcam_texture")

        self.texture.setup2dTexture(
            self.width,
            self.height,
            Texture.TUnsignedByte,
            Texture.FRgb8
        )

        self.texture.setMinfilter(Texture.FTLinear)
        self.texture.setMagfilter(Texture.FTLinear)

        self.clear_texture()

        # Cyan outer border.
        self.border = self.create_card(
            "webcam_border",
            (-0.385, 0.385, -0.290, 0.290),
            (0.02, 0.65, 0.82, 1),
            100
        )

        # Dark inner background.
        self.background = self.create_card(
            "webcam_background",
            (-0.378, 0.378, -0.283, 0.283),
            (0.01, 0.02, 0.04, 1),
            101
        )

        # Actual webcam image card.
        image_card = CardMaker("webcam_image_card")

        image_card.setFrame(
            -0.37,
            0.37,
            -0.2775,
            0.2775
        )

        self.image = self.root.attachNewNode(
            image_card.generate()
        )

        self.image.setTexture(self.texture, 1)

        self.image.setBin("fixed", 102)
        self.image.setDepthTest(False)
        self.image.setDepthWrite(False)
        self.image.setLightOff()
        self.image.setColor(1, 1, 1, 1)

        # Preview heading.
        self.title = OnscreenText(
            parent=self.root,
            text="LIVE MOTION CAPTURE",
            pos=(-0.38, 0.325),
            scale=0.029,
            fg=(0.02, 0.85, 1, 1),
            align=TextNode.ALeft
        )

        self.title.setBin("fixed", 103)

        # Tracking status.
        self.status = OnscreenText(
            parent=self.root,
            text="CAMERA OFFLINE",
            pos=(-0.38, -0.325),
            scale=0.024,
            fg=(0.8, 0.9, 1, 1),
            align=TextNode.ALeft,
            mayChange=True
        )

        self.status.setBin("fixed", 103)

        self.root.hide()

    # ==============================================
    # CREATE SCREEN-SPACE CARD
    # ==============================================

    def create_card(self, name, frame, color, order):

        maker = CardMaker(name)

        maker.setFrame(*frame)

        node = self.root.attachNewNode(
            maker.generate()
        )

        node.setColor(*color)

        node.setBin("fixed", order)

        node.setDepthTest(False)
        node.setDepthWrite(False)
        node.setLightOff()

        return node

    # ==============================================
    # CLEAR TEXTURE
    # ==============================================

    def clear_texture(self):

        blank = bytes(
            self.width * self.height * 3
        )

        self.texture.setRamImageAs(
            blank,
            "RGB"
        )

    # ==============================================
    # SHOW AND HIDE
    # ==============================================

    def show(self):

        self.visible = True

        self.last_sequence = -1

        self.root.show()

    def hide(self):

        self.visible = False

        self.root.hide()

    # ==============================================
    # UPDATE CAMERA FRAME
    # ==============================================

    def update(self, snapshot):

        if not self.visible:

            return

        if snapshot.sequence == self.last_sequence:

            return

        self.last_sequence = snapshot.sequence

        expected_size = (
            self.width * self.height * 3
        )

        if (
            snapshot.preview
            and len(snapshot.preview) == expected_size
        ):

            self.texture.setRamImageAs(
                snapshot.preview,
                "RGB"
            )

        else:

            self.clear_texture()

        status = snapshot.status

        if len(status) > 40:

            status = status[:37] + "..."

        self.status.setText(status)

        if snapshot.tracking:

            self.status.setFg(
                (0.2, 1.0, 0.6, 1)
            )

        else:

            self.status.setFg(
                (1.0, 0.55, 0.15, 1)
            )

    # ==============================================
    # CLEANUP
    # ==============================================

    def destroy(self):

        self.root.removeNode()
