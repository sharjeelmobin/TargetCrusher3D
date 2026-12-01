from direct.gui.DirectGui import (
    DirectFrame,
    DirectButton,
    DirectLabel
)

from panda3d.core import (
    TextNode,
    TransparencyAttrib
)


CYAN = (0.02, 0.85, 1.0, 1)
ORANGE = (1.0, 0.42, 0.06, 1)
WHITE = (0.90, 0.95, 1.0, 1)
MUTED = (0.48, 0.63, 0.76, 1)

DARK = (0.025, 0.045, 0.08, 1)
PANEL = (0.045, 0.085, 0.14, 1)


class ArcadeMenu:

    def __init__(self, app):

        self.app = app

        self.root = app.aspect2d.attachNewNode(
            "arcade_menu_root"
        )

        self.root.setBin("fixed", 200)

        self.root.setDepthTest(False)
        self.root.setDepthWrite(False)

        self.widgets = []

        self.difficulty = "medium"

        self.control_mode = "keyboard"

    # ==============================================
    # REMOVE CURRENT SCREEN
    # ==============================================

    def clear(self):

        for widget in reversed(self.widgets):

            widget.destroy()

        self.widgets.clear()

    def hide(self):

        self.root.hide()

    def show(self):

        self.root.show()

    # ==============================================
    # UI HELPERS
    # ==============================================

    def label(
        self,
        text,
        x,
        z,
        scale=0.045,
        color=WHITE,
        align=TextNode.ALeft
    ):

        label = DirectLabel(
            parent=self.root,
            text=text,
            text_scale=scale,
            text_fg=color,
            text_align=align,
            frameColor=(0, 0, 0, 0),
            pos=(x, 0, z)
        )

        self.widgets.append(label)

        return label

    def panel(self, bounds, color):

        frame = DirectFrame(
            parent=self.root,
            frameSize=bounds,
            frameColor=color
        )

        frame.setTransparency(
            TransparencyAttrib.MAlpha
        )

        self.widgets.append(frame)

        return frame

    def button(
        self,
        text,
        x,
        z,
        command,
        primary=False,
        width=0.90
    ):

        normal = (
            CYAN if primary else PANEL
        )

        text_color = (
            DARK if primary else WHITE
        )

        button = DirectButton(
            parent=self.root,
            text=text,
            text_fg=text_color,
            text_scale=0.041,
            text_align=TextNode.ACenter,
            text_pos=(0, -0.014),

            frameSize=(
                -width / 2,
                width / 2,
                -0.067,
                0.067
            ),

            frameColor=(
                normal,
                (0.10, 0.40, 0.52, 1),
                (0.08, 0.65, 0.78, 1),
                (0.15, 0.18, 0.22, 1)
            ),

            relief=1,

            pos=(x, 0, z),

            command=command,

            pressEffect=True
        )

        self.widgets.append(button)

        return button

    # ==============================================
    # MAIN MENU
    # ==============================================

    def show_main(self):

        self.clear()
        self.show()

        aspect = self.app.getAspectRatio()

        left = -aspect + 0.15

        button_x = left + 0.53

        self.panel(
            (-aspect, aspect, -1, 1),
            (0.015, 0.025, 0.045, 0.40)
        )

        self.panel(
            (-aspect, 0.05, -1, 1),
            (0.015, 0.025, 0.045, 0.91)
        )

        self.label(
            "MOTION CONTROLLED ARCADE",
            left,
            0.80,
            0.032,
            CYAN
        )

        self.label(
            "TARGET",
            left,
            0.62,
            0.115
        )

        self.label(
            "CRUSHER 3D",
            left,
            0.47,
            0.100,
            CYAN
        )

        self.label(
            "YOUR MOVEMENT. YOUR POWER.",
            left,
            0.35,
            0.032,
            MUTED
        )

        self.button(
            "PLAY ARCADE",
            button_x,
            0.13,
            self.show_difficulty,
            primary=True,
            width=1.06
        )

        self.button(
            "TARGET PRACTICE",
            button_x,
            -0.06,
            lambda: self.app.begin_session(
                self.difficulty,
                True,
                self.control_mode
            ),
            width=1.06
        )

        self.button(
            "SETTINGS",
            button_x,
            -0.25,
            self.show_settings,
            width=1.06
        )

        self.button(
            "EXIT GAME",
            button_x,
            -0.44,
            self.app.userExit,
            width=1.06
        )

        self.label(
            f"BEST SCORE: "
            f"{self.app.scoring.high_score:05d}",
            left,
            -0.68,
            0.035,
            CYAN
        )

        self.label(
            "BUILD 0.6.0 / LOW SPEC MODE",
            left,
            -0.88,
            0.025,
            MUTED
        )

    # ==============================================
    # DIFFICULTY SELECTION
    # ==============================================

    def show_difficulty(self):

        self.clear()
        self.show()

        aspect = self.app.getAspectRatio()

        self.panel(
            (-aspect, aspect, -1, 1),
            (0.015, 0.025, 0.045, 0.88)
        )

        self.label(
            "SELECT DIFFICULTY",
            0,
            0.76,
            0.080,
            CYAN,
            TextNode.ACenter
        )

        options = [

            ("easy", "EASY",
             "Forgiving aim assistance"),

            ("medium", "MEDIUM",
             "Balanced arcade experience"),

            ("hard", "HARD",
             "Precision and speed")

        ]

        for i, (key, title, description) in enumerate(
            options
        ):

            z = 0.45 - i * 0.25

            self.button(
                title,
                0,
                z,
                lambda value=key:
                    self.select_difficulty(value),
                primary=self.difficulty == key,
                width=1.0
            )

            self.label(
                description,
                0,
                z - 0.10,
                0.030,
                MUTED,
                TextNode.ACenter
            )

        self.label(
            f"CONTROL: {self.control_mode.upper()}",
            0,
            -0.34,
            0.035,
            WHITE,
            TextNode.ACenter
        )

        self.button(
            "CHANGE CONTROL MODE",
            0,
            -0.48,
            self.toggle_control,
            width=1.0
        )

        self.button(
            "START GAME",
            -0.48,
            -0.73,
            lambda: self.app.begin_session(
                self.difficulty,
                False,
                self.control_mode
            ),
            primary=True,
            width=0.85
        )

        self.button(
            "BACK",
            0.48,
            -0.73,
            self.show_main,
            width=0.85
        )

    def select_difficulty(self, value):

        self.difficulty = value

        self.show_difficulty()

    def toggle_control(self):

        self.control_mode = (

            "webcam"

            if self.control_mode == "keyboard"

            else "keyboard"

        )

        self.show_difficulty()

    # ==============================================
    # SETTINGS
    # ==============================================

    def show_settings(self):

        self.clear()
        self.show()

        aspect = self.app.getAspectRatio()

        self.panel(
            (-aspect, aspect, -1, 1),
            (0.015, 0.025, 0.045, 0.90)
        )

        self.label(
            "SETTINGS",
            0,
            0.75,
            0.085,
            CYAN,
            TextNode.ACenter
        )

        self.button(
            f"CONTROL: {self.control_mode.upper()}",
            0,
            0.43,
            self.settings_control,
            width=1.20
        )

        preview = (
            "ON" if self.app.preview_enabled
            else "OFF"
        )

        self.button(
            f"WEBCAM PREVIEW: {preview}",
            0,
            0.22,
            self.settings_preview,
            width=1.20
        )

        aim = (
            "ON" if self.app.aim_assist_enabled
            else "OFF"
        )

        self.button(
            f"AIM ASSIST: {aim}",
            0,
            0.01,
            self.settings_aim,
            width=1.20
        )

        self.label(
            "GRAPHICS PROFILE: LOW SPEC",
            0,
            -0.25,
            0.040,
            MUTED,
            TextNode.ACenter
        )

        self.label(
            "30 FPS RENDER / 15 FPS POSE TARGET",
            0,
            -0.33,
            0.030,
            MUTED,
            TextNode.ACenter
        )

        self.button(
            "BACK TO MENU",
            0,
            -0.65,
            self.show_main,
            primary=True,
            width=1.20
        )

    def settings_control(self):

        self.control_mode = (

            "webcam"

            if self.control_mode == "keyboard"

            else "keyboard"

        )

        self.show_settings()

    def settings_preview(self):

        self.app.preview_enabled = (
            not self.app.preview_enabled
        )

        self.show_settings()

    def settings_aim(self):

        self.app.toggle_aim_assist()

        self.show_settings()

    # ==============================================
    # PAUSE MENU
    # ==============================================

    def show_pause(self):

        self.clear()
        self.show()

        aspect = self.app.getAspectRatio()

        self.panel(
            (-aspect, aspect, -1, 1),
            (0.015, 0.025, 0.045, 0.80)
        )

        self.label(
            "GAME PAUSED",
            0,
            0.60,
            0.085,
            CYAN,
            TextNode.ACenter
        )

        self.button(
            "RESUME GAME",
            0,
            0.23,
            self.app.resume_session,
            primary=True,
            width=1.05
        )

        self.button(
            "RESTART GAME",
            0,
            0.02,
            self.app.restart_session,
            width=1.05
        )

        self.button(
            "MAIN MENU",
            0,
            -0.19,
            self.app.return_to_menu,
            width=1.05
        )

        self.button(
            "EXIT GAME",
            0,
            -0.40,
            self.app.userExit,
            width=1.05
        )

    # ==============================================
    # RESULTS SCREEN
    # ==============================================

    def show_results(self, results):

        self.clear()
        self.show()

        aspect = self.app.getAspectRatio()

        self.panel(
            (-aspect, aspect, -1, 1),
            (0.015, 0.025, 0.045, 0.94)
        )

        self.label(
            "SESSION COMPLETE",
            0,
            0.83,
            0.075,
            CYAN,
            TextNode.ACenter
        )

        self.label(
            "PERFORMANCE RANK",
            0,
            0.67,
            0.035,
            MUTED,
            TextNode.ACenter
        )

        self.label(
            results["rank"],
            0,
            0.40,
            0.24,
            ORANGE,
            TextNode.ACenter
        )

        self.label(
            f"{results['score']:05d}",
            0,
            0.20,
            0.11,
            CYAN,
            TextNode.ACenter
        )

        self.label(
            "FINAL SCORE",
            0,
            0.10,
            0.032,
            MUTED,
            TextNode.ACenter
        )

        rows = [

            (
                "ACCURACY",
                f"{results['accuracy']:.1f}%"
            ),

            (
                "TARGETS DESTROYED",
                f"{results['hits']}"
                f" / {results['attempts']}"
            ),

            (
                "BEST COMBO",
                str(results["best_combo"])
            ),

            (
                "DIFFICULTY",
                results["difficulty"].upper()
            )

        ]

        for i, (name, value) in enumerate(rows):

            z = -0.08 - i * 0.11

            self.label(
                name,
                -0.65,
                z,
                0.036,
                MUTED
            )

            self.label(
                value,
                0.65,
                z,
                0.040,
                WHITE,
                TextNode.ARight
            )

        self.button(
            "PLAY AGAIN",
            -0.49,
            -0.70,
            self.app.restart_session,
            primary=True,
            width=0.87
        )

        self.button(
            "MAIN MENU",
            0.49,
            -0.70,
            self.app.return_to_menu,
            width=0.87
        )

    def destroy(self):

        self.clear()

        self.root.removeNode()
