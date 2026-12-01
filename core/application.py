# ==================================================
# TARGET CRUSHER 3D
# VERSION 0.5.1
# MAIN APPLICATION
# ==================================================

# IMPORTANT:
# MediaPipe must be imported before Panda3D.
# This prevents the Windows DLL initialization error.

import cv2
import mediapipe as mp

import math
import random

from core.paths import resource_path

from core.settings import (
    configure_engine,
    GAME_TITLE,
    GAME_VERSION,
    COLOR_BACKGROUND,
    COLOR_CYAN,
    COLOR_WHITE,
    COLOR_ORANGE
)

configure_engine()

from panda3d.core import loadPrcFileData

loadPrcFileData(
    "",
    f'icon-filename "{resource_path("assets", "icons", "game_icon.ico").as_posix()}"'
)

from direct.showbase.ShowBase import ShowBase
from direct.gui.OnscreenText import OnscreenText

from panda3d.core import (
    ClockObject,
    TextNode,
    Vec3
)

from graphics.arena import Arena
from graphics.camera import ArenaCamera
from graphics.lighting import ArenaLighting
from graphics.particles import ParticleEffects

from character.robot import Robot
from character.animation import RobotAnimator
from character.controller import RobotMotionController
from character.combat_animation import CombatAnimator

from vision.pose_detector import PoseDetector
from vision.punch_detector import PunchDetector

from gameplay.targets import TargetManager
from gameplay.collision import CollisionDetector
from gameplay.scoring import ScoringSystem

from ui.webcam_preview import WebcamPreview

from utils.math_utils import (
    normalized_vector,
    clamp
)


# ==================================================
# MAIN APPLICATION CLASS
# ==================================================

class TargetCrusherApp(ShowBase):

    def __init__(self):

        super().__init__()

        self.clock = ClockObject.getGlobalClock()

        self.setBackgroundColor(*COLOR_BACKGROUND)

        self.disableMouse()

        # ==========================================
        # APPLICATION STATE
        # ==========================================

        self.interface_visible = True
        self.hud_elements = []

        self.diagnostic_timer = 0.0

        self.simulation_paused = False
        self.motion_mode = False
        self.character_view = False
        self.preview_enabled = True
        self.shutting_down = False
        self.practice_active = False

        # Camera impact effects.
        self.shake_time = 0.0
        self.shake_strength = 0.0

        # Impact notification.
        self.impact_timer = 0.0

        # ==========================================
        # AIM ASSISTANCE CONFIGURATION
        # ==========================================

        self.aim_assist_enabled = True
        self.aim_assist_angle = 40.0
        self.aim_assist_strength = 0.80
        self.aim_assist_max_distance = 1.65

        # ==========================================
        # GRAPHICS SYSTEMS
        # ==========================================

        self.lighting = ArenaLighting(
            self.render
        )

        self.arena = Arena(
            self.render
        )

        self.arena_camera = ArenaCamera(
            self
        )

        # ==========================================
        # CHARACTER SYSTEMS
        # ==========================================

        self.robot = Robot(
            self.render
        )

        self.robot_animator = RobotAnimator(
            self.robot
        )

        self.motion_controller = RobotMotionController(
            self.robot
        )

        self.combat_animator = CombatAnimator(
            self.robot
        )

        # ==========================================
        # COMPUTER VISION SYSTEMS
        # ==========================================

        self.pose_detector = PoseDetector()

        self.punch_detector = PunchDetector()

        self.webcam_preview = WebcamPreview(
            self
        )

        # ==========================================
        # GAMEPLAY SYSTEMS
        # ==========================================

        self.target_manager = TargetManager(
            self.render,
            self.robot
        )

        self.collision_detector = CollisionDetector(
            self.robot
        )

        self.scoring = ScoringSystem()

        self.effects = ParticleEffects(
            self.render
        )

        # ==========================================
        # INITIALIZE APPLICATION
        # ==========================================

        self.create_interface()

        self.setup_controls()

        self.toggle_character_view()

        self.print_system_information()

        self.taskMgr.add(
            self.update,
            "main_game_update"
        )

    # ==============================================
    # INTERFACE HELPERS
    # ==============================================

    def add_text(self, **kwargs):

        element = OnscreenText(**kwargs)

        self.hud_elements.append(element)

        return element

    @staticmethod
    def set_text(element, text):

        if element.getText() != text:

            element.setText(text)

    # ==============================================
    # CREATE USER INTERFACE
    # ==============================================

    def create_interface(self):

        # ------------------------------------------
        # GAME BRANDING
        # ------------------------------------------

        self.add_text(
            parent=self.a2dTopLeft,
            text=GAME_TITLE,
            pos=(0.08, -0.10),
            scale=0.059,
            fg=COLOR_CYAN,
            align=TextNode.ALeft,
            shadow=(0, 0, 0, 0.8)
        )

        self.add_text(
            parent=self.a2dTopLeft,
            text="MOTION CONTROLLED ARCADE",
            pos=(0.08, -0.16),
            scale=0.027,
            fg=COLOR_WHITE,
            align=TextNode.ALeft
        )

        self.add_text(
            parent=self.a2dTopLeft,
            text=f"BUILD // {GAME_VERSION}",
            pos=(0.08, -0.21),
            scale=0.022,
            fg=(0.45, 0.60, 0.70, 1),
            align=TextNode.ALeft
        )

        # ------------------------------------------
        # CURRENT SCORE
        # ------------------------------------------

        self.add_text(
            parent=self.a2dTopLeft,
            text="CURRENT SCORE",
            pos=(0.08, -0.34),
            scale=0.029,
            fg=COLOR_WHITE,
            align=TextNode.ALeft
        )

        self.score_text = self.add_text(
            parent=self.a2dTopLeft,
            text="00000",
            pos=(0.08, -0.45),
            scale=0.095,
            fg=COLOR_CYAN,
            align=TextNode.ALeft,
            shadow=(0, 0, 0, 0.8),
            mayChange=True
        )

        self.high_score_text = self.add_text(
            parent=self.a2dTopLeft,
            text=f"BEST: {self.scoring.high_score:05d}",
            pos=(0.08, -0.52),
            scale=0.031,
            fg=COLOR_WHITE,
            align=TextNode.ALeft,
            mayChange=True
        )

        # ------------------------------------------
        # COMBO SYSTEM
        # ------------------------------------------

        self.combo_text = self.add_text(
            parent=self.a2dTopLeft,
            text="COMBO: 0",
            pos=(0.08, -0.64),
            scale=0.043,
            fg=COLOR_ORANGE,
            align=TextNode.ALeft,
            mayChange=True
        )

        self.multiplier_text = self.add_text(
            parent=self.a2dTopLeft,
            text="MULTIPLIER: 1.0x",
            pos=(0.08, -0.70),
            scale=0.026,
            fg=COLOR_WHITE,
            align=TextNode.ALeft,
            mayChange=True
        )

        # ------------------------------------------
        # ACCURACY
        # ------------------------------------------

        self.accuracy_text = self.add_text(
            parent=self.a2dTopLeft,
            text="ACCURACY: 0%",
            pos=(0.08, -0.79),
            scale=0.030,
            fg=(0.20, 1.0, 0.65, 1),
            align=TextNode.ALeft,
            mayChange=True
        )

        self.hit_count_text = self.add_text(
            parent=self.a2dTopLeft,
            text="HITS: 0 / 0",
            pos=(0.08, -0.85),
            scale=0.025,
            fg=COLOR_WHITE,
            align=TextNode.ALeft,
            mayChange=True
        )

        # ------------------------------------------
        # ARENA STATUS
        # ------------------------------------------

        self.add_text(
            text="TRAINING ARENA // 01",
            pos=(0, 0.87),
            scale=0.042,
            fg=COLOR_WHITE
        )

        self.status_text = self.add_text(
            text="PRESS G TO START PRACTICE",
            pos=(0, 0.79),
            scale=0.035,
            fg=COLOR_ORANGE,
            mayChange=True
        )

        self.impact_text = self.add_text(
            text="",
            pos=(0, 0.65),
            scale=0.067,
            fg=COLOR_CYAN,
            shadow=(0, 0, 0, 0.8),
            mayChange=True
        )

        # ------------------------------------------
        # CHARACTER INFORMATION
        # ------------------------------------------

        self.add_text(
            parent=self.a2dTopRight,
            text="UNIT // TC-01",
            pos=(-0.08, -0.14),
            scale=0.038,
            fg=COLOR_CYAN,
            align=TextNode.ARight
        )

        self.mode_text = self.add_text(
            parent=self.a2dTopRight,
            text="KEYBOARD MODE",
            pos=(-0.08, -0.20),
            scale=0.028,
            fg=COLOR_WHITE,
            align=TextNode.ARight,
            mayChange=True
        )

        self.animation_text = self.add_text(
            parent=self.a2dTopRight,
            text="IDLE / GUARD",
            pos=(-0.08, -0.27),
            scale=0.029,
            fg=(0.20, 1.0, 0.65, 1),
            align=TextNode.ARight,
            mayChange=True
        )

        self.angle_text = self.add_text(
            parent=self.a2dTopRight,
            text="L: -- deg | R: -- deg",
            pos=(-0.08, -0.34),
            scale=0.024,
            fg=COLOR_WHITE,
            align=TextNode.ARight,
            mayChange=True
        )

        # ------------------------------------------
        # COMBAT INFORMATION
        # ------------------------------------------

        self.combat_text = self.add_text(
            parent=self.a2dTopRight,
            text="COMBAT READY",
            pos=(-0.08, -0.41),
            scale=0.030,
            fg=COLOR_ORANGE,
            align=TextNode.ARight,
            mayChange=True
        )

        self.punch_count_text = self.add_text(
            parent=self.a2dTopRight,
            text="PUNCHES: 0",
            pos=(-0.08, -0.47),
            scale=0.026,
            fg=COLOR_WHITE,
            align=TextNode.ARight,
            mayChange=True
        )

        self.velocity_text = self.add_text(
            parent=self.a2dTopRight,
            text="L: -- | R: --",
            pos=(-0.08, -0.53),
            scale=0.023,
            fg=COLOR_WHITE,
            align=TextNode.ARight,
            mayChange=True
        )

        # ------------------------------------------
        # AIM ASSISTANCE STATUS
        # ------------------------------------------

        self.aim_assist_text = self.add_text(
            parent=self.a2dTopRight,
            text="AIM ASSIST: ON",
            pos=(-0.08, -0.59),
            scale=0.023,
            fg=COLOR_CYAN,
            align=TextNode.ARight,
            mayChange=True
        )

        # ------------------------------------------
        # PERFORMANCE INFORMATION
        # ------------------------------------------

        self.performance_text = self.add_text(
            parent=self.a2dBottomLeft,
            text="RENDER FPS: --",
            pos=(0.08, 0.23),
            scale=0.030,
            fg=COLOR_CYAN,
            align=TextNode.ALeft,
            mayChange=True
        )

        self.pose_fps_text = self.add_text(
            parent=self.a2dBottomLeft,
            text="POSE FPS: --",
            pos=(0.08, 0.17),
            scale=0.028,
            fg=COLOR_WHITE,
            align=TextNode.ALeft,
            mayChange=True
        )

        self.add_text(
            parent=self.a2dBottomLeft,
            text="LOW SPEC GRAPHICS MODE",
            pos=(0.08, 0.11),
            scale=0.024,
            fg=(0.45, 0.60, 0.70, 1),
            align=TextNode.ALeft
        )

        # ------------------------------------------
        # GAME CONTROLS
        # ------------------------------------------

        self.add_text(
            text="G: Start/Stop Practice | N: Restart",
            pos=(0, -0.72),
            scale=0.034,
            fg=COLOR_ORANGE
        )

        self.add_text(
            text="M: Control Mode | P: Webcam | J: Aim Assist",
            pos=(0, -0.78),
            scale=0.028,
            fg=COLOR_CYAN
        )

        self.keyboard_help = self.add_text(
            text="A: Left | D: Right | F: Double Punch",
            pos=(0, -0.84),
            scale=0.028,
            fg=COLOR_WHITE,
            mayChange=True
        )

        self.add_text(
            text="ARROWS: Camera | WHEEL: Zoom | C: View",
            pos=(0, -0.89),
            scale=0.025,
            fg=COLOR_WHITE
        )

        self.add_text(
            text="SPACE: Pause | R: Reset | H: HUD | ESC: Exit",
            pos=(0, -0.95),
            scale=0.022,
            fg=(0.55, 0.70, 0.80, 1)
        )

    # ==============================================
    # KEYBOARD CONTROLS
    # ==============================================

    def setup_controls(self):

        self.accept("escape", self.userExit)

        self.accept("space", self.toggle_simulation)

        self.accept("h", self.toggle_interface)

        self.accept("m", self.toggle_motion_mode)

        self.accept("p", self.toggle_webcam_preview)

        self.accept("c", self.toggle_character_view)

        self.accept("g", self.toggle_practice)

        self.accept("n", self.start_practice)

        self.accept("j", self.toggle_aim_assist)

        controls = {

            "a": "left",
            "d": "right",
            "f": "double",
            "w": "raised",
            "v": "victory",
            "x": "hit",
            "t": "reset"

        }

        for key, action in controls.items():

            self.accept(
                key,
                self.keyboard_action,
                [action]
            )

    # ==============================================
    # TOGGLE AIM ASSISTANCE
    # ==============================================

    def toggle_aim_assist(self):

        self.aim_assist_enabled = (
            not self.aim_assist_enabled
        )

        if self.aim_assist_enabled:

            self.aim_assist_text.setText(
                "AIM ASSIST: ON"
            )

            self.aim_assist_text.setFg(
                COLOR_CYAN
            )

            print("[GAME] Aim assistance enabled.")

        else:

            self.aim_assist_text.setText(
                "AIM ASSIST: OFF"
            )

            self.aim_assist_text.setFg(
                COLOR_ORANGE
            )

            print("[GAME] Aim assistance disabled.")

    # ==============================================
    # REGISTER A GAMEPLAY STRIKE
    # ==============================================

    def register_strike(self, side):

        if not self.practice_active:

            return

        self.scoring.register_punch(side)

        self.collision_detector.begin_strike(side)

        print(
            f"[STRIKE] {side.upper()}"
            f" | Attempts: {self.scoring.attempts}"
        )

    # ==============================================
    # KEYBOARD ANIMATIONS
    # ==============================================

    def keyboard_action(self, action):

        if (
            self.motion_mode
            or self.simulation_paused
        ):

            return

        if action == "left":

            if self.robot_animator.punch_left():

                self.register_strike("left")

        elif action == "right":

            if self.robot_animator.punch_right():

                self.register_strike("right")

        elif action == "double":

            if self.robot_animator.punch_double():

                self.register_strike("left")

                self.register_strike("right")

        elif action == "raised":

            self.robot_animator.toggle_hands_raised()

        elif action == "victory":

            self.cancel_strikes()

            self.robot_animator.play_victory()

        elif action == "hit":

            self.cancel_strikes()

            self.robot_animator.play_hit_reaction()

        elif action == "reset":

            self.cancel_strikes()

            self.robot_animator.reset()

    # ==============================================
    # CANCEL ACTIVE STRIKES
    # ==============================================

    def cancel_strikes(self):

        for side in ("left", "right"):

            self.scoring.end_punch(side)

        self.collision_detector.reset()

    # ==============================================
    # START TARGET PRACTICE
    # ==============================================

    def start_practice(self):

        if self.simulation_paused:

            return

        self.combat_animator.reset()

        self.combat_animator.punch_count = 0

        self.punch_detector.reset()

        self.robot_animator.reset()

        if not self.motion_mode:

            self.robot.set_default_pose()

            self.robot_animator.initialize_pose()

        self.scoring.reset()

        self.effects.clear()

        self.collision_detector.reset()

        self.target_manager.start()

        self.practice_active = True

        self.shake_time = 0.0
        self.shake_strength = 0.0
        self.impact_timer = 0.0

        self.impact_text.setText("")

        self.punch_count_text.setText(
            "PUNCHES: 0"
        )

        self.status_text.setText(
            "TARGET PRACTICE ACTIVE"
        )

        # Angled gameplay camera.
        self.character_view = True

        self.arena_camera.target_distance = 9.0

        self.arena_camera.target_elevation = 15

        self.arena_camera.target_angle = 32

        self.arena_camera.target.setZ(2.35)

        self.update_score_interface()

        print("[GAME] Target practice started.")

    # ==============================================
    # STOP TARGET PRACTICE
    # ==============================================

    def stop_practice(self):

        self.cancel_strikes()

        self.practice_active = False

        self.target_manager.clear()

        self.effects.clear()

        self.scoring.save_high_score()

        self.shake_time = 0.0

        self.impact_timer = 0.0

        self.impact_text.setText("")

        self.status_text.setText(
            "PRESS G TO START PRACTICE"
        )

        print("[GAME] Target practice stopped.")

        print(
            "[GAME] Final score:",
            self.scoring.score
        )

        print(
            "[GAME] Total attempts:",
            self.scoring.attempts
        )

        print(
            "[GAME] Successful hits:",
            self.scoring.hits
        )

        print(
            "[GAME] Best combo:",
            self.scoring.best_combo
        )

        print(
            "[GAME] Accuracy:",
            f"{self.scoring.get_accuracy():.1f}%"
        )

    def toggle_practice(self):

        if self.simulation_paused:

            return

        if self.practice_active:

            self.stop_practice()

        else:

            self.start_practice()

    # ==============================================
    # SWITCH CONTROL MODE
    # ==============================================

    def toggle_motion_mode(self):

        if self.simulation_paused:

            return

        # ------------------------------------------
        # ENABLE WEBCAM CONTROL
        # ------------------------------------------

        if not self.motion_mode:

            started = self.pose_detector.start()

            if not started:

                self.status_text.setText(
                    "WAITING FOR CAMERA RELEASE"
                )

                return

            self.cancel_strikes()

            self.combat_animator.reset()

            self.punch_detector.reset()

            self.combat_animator.punch_count = 0

            self.motion_mode = True

            self.robot_animator.reset()

            self.robot_animator.enabled = False

            self.motion_controller.set_enabled(
                True
            )

            self.mode_text.setText(
                "LIVE MOTION CONTROL"
            )

            self.keyboard_help.setText(
                "Raise your guard and punch the targets"
            )

            self.combat_text.setText(
                "WAITING FOR TRACKING"
            )

            self.sync_preview_visibility()

            print("[GAME] Motion control enabled.")

        # ------------------------------------------
        # RETURN TO KEYBOARD CONTROL
        # ------------------------------------------

        else:

            self.cancel_strikes()

            self.combat_animator.reset()

            self.punch_detector.reset()

            self.motion_mode = False

            self.motion_controller.set_enabled(
                False
            )

            self.pose_detector.stop_event.set()

            self.robot_animator.reset()

            self.robot_animator.initialize_pose()

            self.robot_animator.enabled = True

            self.mode_text.setText(
                "KEYBOARD MODE"
            )

            self.keyboard_help.setText(
                "A: Left | D: Right | F: Double Punch"
            )

            self.combat_text.setText(
                "KEYBOARD MODE"
            )

            self.angle_text.setText(
                "L: -- deg | R: -- deg"
            )

            self.pose_fps_text.setText(
                "POSE FPS: --"
            )

            self.velocity_text.setText(
                "L: -- | R: --"
            )

            self.sync_preview_visibility()

            print("[GAME] Keyboard mode enabled.")

        self.refresh_game_status()

    # ==============================================
    # REFRESH GAME STATUS
    # ==============================================

    def refresh_game_status(self):

        if self.simulation_paused:

            status = "SIMULATION PAUSED"

        elif self.practice_active:

            status = "TARGET PRACTICE ACTIVE"

        else:

            status = "PRESS G TO START PRACTICE"

        self.set_text(
            self.status_text,
            status
        )

    # ==============================================
    # WEBCAM PREVIEW VISIBILITY
    # ==============================================

    def sync_preview_visibility(self):

        visible = (

            self.motion_mode

            and self.preview_enabled

            and self.interface_visible

        )

        if visible:

            self.webcam_preview.show()

        else:

            self.webcam_preview.hide()

    def toggle_webcam_preview(self):

        self.preview_enabled = (
            not self.preview_enabled
        )

        self.sync_preview_visibility()

    # ==============================================
    # CAMERA VIEW
    # ==============================================

    def toggle_character_view(self):

        self.character_view = (
            not self.character_view
        )

        if self.character_view:

            self.arena_camera.target_distance = 8.5

            self.arena_camera.target_elevation = 14

            self.arena_camera.target_angle = 25

            self.arena_camera.target.setZ(2.4)

        else:

            self.arena_camera.target_distance = 17

            self.arena_camera.target_elevation = 27

            self.arena_camera.target_angle = 0

            self.arena_camera.target.setZ(1.1)

    # ==============================================
    # PAUSE AND RESUME
    # ==============================================

    def toggle_simulation(self):

        self.simulation_paused = (
            not self.simulation_paused
        )

        self.punch_detector.reset()

        self.combat_animator.reset()

        self.cancel_strikes()

        self.robot_animator.reset()

        self.arena.animation_enabled = (
            not self.simulation_paused
        )

        self.robot_animator.enabled = (

            not self.simulation_paused

            and not self.motion_mode

        )

        self.refresh_game_status()

        if self.simulation_paused:

            self.combat_text.setText(
                "COMBAT PAUSED"
            )

        elif self.motion_mode:

            self.combat_text.setText(
                "COMBAT READY"
            )

        else:

            self.combat_text.setText(
                "KEYBOARD MODE"
            )

    # ==============================================
    # TOGGLE HUD
    # ==============================================

    def toggle_interface(self):

        self.interface_visible = (
            not self.interface_visible
        )

        for element in self.hud_elements:

            if self.interface_visible:

                element.show()

            else:

                element.hide()

        self.sync_preview_visibility()

    # ==============================================
    # INTELLIGENT TARGET AIM ASSISTANCE
    # ==============================================

    def assist_punch_direction(self, event):

        if not self.practice_active:

            return event

        if not self.aim_assist_enabled:

            return event

        side = event["side"]

        original_direction = normalized_vector(
            event["direction"]
        )

        if original_direction is None:

            return event

        shoulder = self.robot.get_joint(
            f"{side}_shoulder"
        )

        shoulder_position = shoulder.getPos(
            self.robot.root
        )

        best_target = None

        best_direction = None

        best_alignment = -1.0

        minimum_alignment = math.cos(
            math.radians(
                self.aim_assist_angle
            )
        )

        # Search for a suitable target.
        for target in self.target_manager.targets:

            # Prefer the target corresponding to
            # the player's punching arm.
            if target.side != side:

                continue

            # Do not select targets that have not
            # completed their entrance animation.
            if target.age < 0.18:

                continue

            target_position = target.node.getPos(
                self.robot.root
            )

            target_vector = (
                target_position
                - shoulder_position
            )

            distance = target_vector.length()

            # Ignore targets outside the expected
            # striking range.
            if distance > self.aim_assist_max_distance:

                continue

            target_direction = normalized_vector(
                target_vector
            )

            if target_direction is None:

                continue

            alignment = clamp(

                original_direction.dot(
                    target_direction
                ),

                -1.0,

                1.0

            )

            # Only correct punches that are aimed
            # reasonably close to the target.
            if alignment < minimum_alignment:

                continue

            if alignment > best_alignment:

                best_alignment = alignment

                best_target = target

                best_direction = target_direction

        if best_target is None:

            return event

        # Blend the human punch direction with
        # the direction toward the selected target.
        assisted_direction = normalized_vector(

            original_direction
            * (1.0 - self.aim_assist_strength)

            + best_direction
            * self.aim_assist_strength

        )

        if assisted_direction is None:

            return event

        assisted_event = dict(event)

        assisted_event["direction"] = (
            assisted_direction
        )

        correction_angle = math.degrees(

            math.acos(

                clamp(
                    best_alignment,
                    -1.0,
                    1.0
                )

            )

        )

        print(

            f"[AIM ASSIST] {side.upper()}"

            f" | Target: {best_target.target_id}"

            f" | Initial error: {correction_angle:.1f} deg"

        )

        return assisted_event

    # ==============================================
    # WEBCAM MOTION AND COMBAT UPDATE
    # ==============================================

    def update_motion_combat(
        self,
        snapshot,
        dt
    ):

        # Remove procedural enhancements from
        # the previous rendering frame.
        self.combat_animator.restore_base_pose()

        # Apply live human motion tracking.
        self.motion_controller.update(
            snapshot,
            dt
        )

        # Detect intentional human punches.
        events = self.punch_detector.update(
            snapshot
        )

        for event in events:

            side = event["side"]

            valid = (
                self.motion_controller.arm_tracking.get(
                    side,
                    False
                )
            )

            active = (
                self.combat_animator.arms[
                    side
                ]["active"]
            )

            if not valid or active:

                continue

            # Apply direction-based aim assistance.
            assisted_event = (
                self.assist_punch_direction(
                    event
                )
            )

            # Begin enhanced combat animation.
            self.combat_animator.trigger(
                assisted_event
            )

            # Register the strike only if the combat
            # animation was successfully activated.
            if self.combat_animator.arms[side]["active"]:

                self.register_strike(side)

        tracking_active = any(
            self.motion_controller.arm_tracking.values()
        )

        if tracking_active:

            # Cancel enhanced movement for arms
            # that have lost valid tracking.
            for side in ("left", "right"):

                if not self.motion_controller.arm_tracking.get(
                    side,
                    False
                ):

                    self.combat_animator.arms[
                        side
                    ]["active"] = False

            # Apply enhanced body and arm animation.
            self.combat_animator.update(dt)

            status = self.combat_animator.status

        else:

            self.combat_animator.reset()

            self.punch_detector.reset()

            status = "WAITING FOR TRACKING"

        self.set_text(
            self.combat_text,
            status
        )

        # During gameplay, show the number of
        # registered scoring attempts.
        if self.practice_active:

            punch_count = self.scoring.attempts

        else:

            punch_count = (
                self.combat_animator.punch_count
            )

        self.set_text(
            self.punch_count_text,
            f"PUNCHES: {punch_count}"
        )

        return self.motion_controller.status

    # ==============================================
    # ACTIVE STRIKE COLLISION WINDOW
    # ==============================================

    def is_striking(self, side):

        # ------------------------------------------
        # WEBCAM STRIKE WINDOW
        # ------------------------------------------

        if self.motion_mode:

            state = self.combat_animator.arms[
                side
            ]

            if not state["active"]:

                return False

            if not self.motion_controller.arm_tracking.get(
                side,
                False
            ):

                return False

            progress = (

                state["time"]

                / self.combat_animator.duration

            )

            # Extended collision window compensates
            # for webcam and pose estimation latency.
            return progress <= 0.72

        # ------------------------------------------
        # KEYBOARD STRIKE WINDOW
        # ------------------------------------------

        else:

            state = self.robot_animator.state

            active = state in (

                f"{side}_punch",

                "double_punch"

            )

            progress = (

                self.robot_animator.state_time

                / self.robot_animator.punch_duration

            )

            return active and progress <= 0.60

    # ==============================================
    # PROCESS SUCCESSFUL TARGET HIT
    # ==============================================

    def handle_target_hit(self, hit):

        target = hit["target"]

        side = hit["side"]

        if target not in self.target_manager.targets:

            return

        awarded = self.scoring.register_hit(

            side,

            hit["points"]

        )

        if awarded <= 0:

            return

        # Create explosion, fragments, shockwave
        # and floating score notification.
        self.effects.explode(

            hit["position"],

            hit["color"],

            awarded,

            self.scoring.combo

        )

        self.target_manager.remove_target(
            target
        )

        # ------------------------------------------
        # SCREEN IMPACT MESSAGE
        # ------------------------------------------

        if self.scoring.combo >= 3:

            message = (
                f"{self.scoring.combo} HIT COMBO!"
            )

        elif target.kind == "special":

            message = "SPECIAL HIT!"

        elif target.kind == "power":

            message = "POWER HIT!"

        else:

            message = "DIRECT HIT!"

        self.impact_text.setText(message)

        self.impact_text.setFg(
            hit["color"]
        )

        self.impact_timer = 0.55

        # ------------------------------------------
        # CAMERA IMPACT
        # ------------------------------------------

        self.shake_time = 0.13

        self.shake_strength = 0.065

        if target.kind == "special":

            self.shake_strength = 0.10

        elif target.kind == "power":

            self.shake_strength = 0.085

        # ------------------------------------------
        # TERMINAL DIAGNOSTICS
        # ------------------------------------------

        mode = (
            "WEBCAM"
            if self.motion_mode
            else "KEYBOARD"
        )

        print(

            f"[HIT] {side.upper()}"

            f" | {target.kind.upper()}"

            f" | +{awarded}"

            f" | SCORE: {self.scoring.score}"

            f" | COMBO: {self.scoring.combo}"

            f" | MODE: {mode}"

        )

    # ==============================================
    # UPDATE COLLISION DETECTION
    # ==============================================

    def update_collisions(self):

        for side in ("left", "right"):

            striking = self.is_striking(side)

            hit = self.collision_detector.check_arm(

                side,

                self.target_manager,

                striking

            )

            if hit is not None:

                self.handle_target_hit(hit)

            # Close the scoring attempt when
            # the active strike window ends.
            if not striking:

                was_pending = self.scoring.pending[side]

                was_successful = self.scoring.successful[side]

                self.scoring.end_punch(side)

                if was_pending and not was_successful:

                    mode = (

                        "WEBCAM"

                        if self.motion_mode

                        else "KEYBOARD"

                    )

                    print(
                        f"[MISS] {side.upper()}"
                        f" | MODE: {mode}"
                    )

    # ==============================================
    # CAMERA SHAKE EFFECT
    # ==============================================

    def update_camera_shake(self, dt):

        if self.shake_time <= 0:

            return

        self.shake_time = max(

            0.0,

            self.shake_time - dt

        )

        strength = (

            self.shake_strength

            * (self.shake_time / 0.13)

        )

        offset = Vec3(

            random.uniform(
                -strength,
                strength
            ),

            0,

            random.uniform(
                -strength,
                strength
            )

        )

        world_offset = self.camera.getQuat(
            self.render
        ).xform(offset)

        self.camera.setPos(

            self.render,

            self.camera.getPos(
                self.render
            ) + world_offset

        )

    # ==============================================
    # UPDATE SCORE INTERFACE
    # ==============================================

    def update_score_interface(self):

        self.set_text(

            self.score_text,

            f"{self.scoring.score:05d}"

        )

        self.set_text(

            self.high_score_text,

            f"BEST: {self.scoring.high_score:05d}"

        )

        self.set_text(

            self.combo_text,

            f"COMBO: {self.scoring.combo}"

        )

        self.set_text(

            self.multiplier_text,

            f"MULTIPLIER: "
            f"{self.scoring.get_multiplier():.1f}x"

        )

        self.set_text(

            self.accuracy_text,

            f"ACCURACY: "
            f"{self.scoring.get_accuracy():.0f}%"

        )

        self.set_text(

            self.hit_count_text,

            f"HITS: {self.scoring.hits}"
            f" / {self.scoring.attempts}"

        )

        # Dynamic combo colors.
        if self.scoring.combo >= 6:

            self.combo_text.setFg(
                (0.65, 0.25, 1.0, 1)
            )

        elif self.scoring.combo >= 3:

            self.combo_text.setFg(
                COLOR_CYAN
            )

        else:

            self.combo_text.setFg(
                COLOR_ORANGE
            )

    # ==============================================
    # PERFORMANCE DIAGNOSTICS
    # ==============================================

    def update_diagnostics(self, snapshot):

        fps = self.clock.getAverageFrameRate()

        self.set_text(

            self.performance_text,

            f"RENDER FPS: {fps:.1f}"

        )

        if self.motion_mode:

            self.set_text(

                self.pose_fps_text,

                f"POSE FPS: {snapshot.fps:.1f}"

            )

            self.set_text(

                self.angle_text,

                self.motion_controller.get_angle_text()

            )

            self.set_text(

                self.velocity_text,

                self.punch_detector.get_debug_text()

            )

        else:

            self.set_text(
                self.pose_fps_text,
                "POSE FPS: --"
            )

            self.set_text(
                self.angle_text,
                "L: -- deg | R: -- deg"
            )

            self.set_text(
                self.velocity_text,
                "L: -- | R: --"
            )

    # ==============================================
    # SYSTEM INFORMATION
    # ==============================================

    def print_system_information(self):

        graphics = self.win.getGsg()

        print("\n" + "=" * 60)

        print("TARGET CRUSHER 3D")

        print("=" * 60)

        print(
            "Development Stage: Webcam Combat Accuracy"
        )

        print(f"Version: {GAME_VERSION}")

        print(
            "Graphics Vendor:",
            graphics.getDriverVendor()
        )

        print(
            "Graphics Renderer:",
            graphics.getDriverRenderer()
        )

        print(
            "Resolution:",
            self.win.getXSize(),
            "x",
            self.win.getYSize()
        )

        print("Graphics Profile: Low Spec")

        print("Arena: Initialized")

        print("Lighting: Initialized")

        print("Robot: Initialized")

        print("Motion Controller: Initialized")

        print("Punch Detector: Initialized")

        print("Combat Animator: Initialized")

        print("Target Manager: Initialized")

        print("Collision Detector: Initialized")

        print("Scoring System: Initialized")

        print("Particle Effects: Initialized")

        print("Aim Assistance: Enabled")

        print(
            "Aim Assistance Angle:",
            self.aim_assist_angle
        )

        print(
            "Aim Assistance Strength:",
            f"{self.aim_assist_strength * 100:.0f}%"
        )

        print(
            "High Score:",
            self.scoring.high_score
        )

        print("=" * 60)

        print("KEYBOARD CONTROLS")

        print("-" * 60)

        print("G: Start / Stop Target Practice")

        print("N: Restart Practice")

        print("M: Enable / Disable Motion Control")

        print("J: Enable / Disable Aim Assistance")

        print("A: Left Punch")

        print("D: Right Punch")

        print("F: Double Punch")

        print("W: Hands Raised")

        print("V: Victory Animation")

        print("X: Hit Reaction")

        print("T: Reset Character")

        print("P: Webcam Preview")

        print("C: Camera View")

        print("R: Reset Camera")

        print("SPACE: Pause / Resume")

        print("H: Toggle HUD")

        print("ESC: Exit")

        print("=" * 60 + "\n")

    # ==============================================
    # MAIN GAME UPDATE LOOP
    # ==============================================

    def update(self, task):

        dt = max(

            0.0,

            min(
                self.clock.getDt(),
                0.1
            )

        )

        snapshot = (
            self.pose_detector.get_snapshot()
        )

        # ------------------------------------------
        # ENVIRONMENT AND CAMERA
        # ------------------------------------------

        self.arena.update(dt)

        self.arena_camera.update(dt)

        if not self.simulation_paused:

            # --------------------------------------
            # TARGETS AND SCORING
            # --------------------------------------

            if self.practice_active:

                self.target_manager.update(dt)

                self.scoring.update(dt)

            # --------------------------------------
            # CHARACTER ANIMATION
            # --------------------------------------

            if self.motion_mode:

                status = self.update_motion_combat(

                    snapshot,

                    dt

                )

            else:

                self.robot_animator.update(dt)

                status = (
                    self.robot_animator.get_status()
                )

                self.set_text(

                    self.combat_text,

                    "KEYBOARD MODE"

                )

                self.set_text(

                    self.punch_count_text,

                    f"PUNCHES: {self.scoring.attempts}"

                )

            # --------------------------------------
            # COLLISION DETECTION
            # --------------------------------------

            if self.practice_active:

                self.update_collisions()

            # --------------------------------------
            # VISUAL EFFECTS
            # --------------------------------------

            self.effects.update(dt)

            self.update_camera_shake(dt)

            # --------------------------------------
            # IMPACT NOTIFICATION
            # --------------------------------------

            if self.impact_timer > 0:

                self.impact_timer = max(

                    0.0,

                    self.impact_timer - dt

                )

                if self.impact_timer == 0:

                    self.impact_text.setText("")

            # --------------------------------------
            # SCORE DISPLAY
            # --------------------------------------

            self.update_score_interface()

        else:

            status = "PAUSED"

        # ------------------------------------------
        # CHARACTER STATUS
        # ------------------------------------------

        self.set_text(

            self.animation_text,

            status

        )

        # ------------------------------------------
        # UPDATE LIVE WEBCAM PREVIEW
        # ------------------------------------------

        if self.motion_mode:

            self.webcam_preview.update(
                snapshot
            )

        # ------------------------------------------
        # PERFORMANCE INFORMATION
        # ------------------------------------------

        self.diagnostic_timer += dt

        if self.diagnostic_timer >= 0.5:

            self.update_diagnostics(
                snapshot
            )

            self.diagnostic_timer = 0.0

        return task.cont

    # ==============================================
    # CLEAN APPLICATION SHUTDOWN
    # ==============================================

    def userExit(self):

        if getattr(
            self,
            "shutting_down",
            False
        ):

            return

        self.shutting_down = True

        print("[GAME] Shutting down...")

        # Save gameplay progress.
        if hasattr(self, "scoring"):

            self.scoring.save_high_score()

        # Stop webcam worker.
        if hasattr(self, "pose_detector"):

            self.pose_detector.stop()

        # Remove enhanced combat effects.
        if hasattr(self, "combat_animator"):

            self.combat_animator.destroy()

        # Remove interactive targets.
        if hasattr(self, "target_manager"):

            self.target_manager.destroy()

        # Remove particles and notifications.
        if hasattr(self, "effects"):

            self.effects.destroy()

        # Remove webcam interface.
        if hasattr(self, "webcam_preview"):

            self.webcam_preview.destroy()

        print("[GAME] Cleanup completed.")

        super().userExit()
